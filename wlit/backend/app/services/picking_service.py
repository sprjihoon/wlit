from sqlalchemy.orm import Session
from app.models.order import Order, Batch
from app.models.picking_list import PickingList
from app.models.das_zone import DasZone
from app.models.settings import Settings


class PickingService:
    def __init__(self, db: Session):
        self.db = db

    def get_das_zone_count(self) -> int:
        """다스존 개수 조회 (기본값: 30)"""
        setting = self.db.query(Settings).filter(Settings.key == "das_zone_count").first()
        if setting:
            return int(setting.value)
        return 30  # 기본값

    def generate_picking_list(self, batch_id: int):
        """
        피킹리스트 자동 생성 (성능 최적화)
        규칙:
        - 1줄 = 1 다스존
        - 같은 SKU라도 다스존이 다르면 반드시 다른 줄
        - 1 다스존 = 1 주문번호 그룹
        """
        import logging
        logger = logging.getLogger(__name__)
        
        batch = self.db.query(Batch).filter(Batch.id == batch_id).first()
        if not batch:
            raise ValueError("회차를 찾을 수 없습니다.")

        # 기존 피킹리스트 및 다스존 삭제 (빠른 삭제) - 성능 최적화
        logger.info(f"기존 데이터 삭제 중... (회차 ID: {batch_id})")
        # bulk delete 사용 (더 빠름)
        self.db.query(PickingList).filter(
            PickingList.das_zone_id.in_(
                self.db.query(DasZone.id).filter(DasZone.batch_id == batch_id)
            )
        ).delete(synchronize_session=False)
        self.db.query(DasZone).filter(DasZone.batch_id == batch_id).delete(synchronize_session=False)
        self.db.flush()

        # 주문 목록 조회 (배치 쿼리로 최적화)
        logger.info("주문 데이터 조회 중...")
        orders = self.db.query(Order).filter(Order.batch_id == batch_id).all()
        
        if not orders:
            logger.info("주문 데이터가 없습니다.")
            return

        logger.info(f"총 {len(orders)}개 주문 처리 시작")

        # 다스존 개수 조회
        das_zone_count = self.get_das_zone_count()

        # 주문번호별로 그룹화 (같은 주문번호는 같은 다스존에 할당)
        logger.info("주문번호별 그룹화 중...")
        order_groups = {}
        for order in orders:
            order_number = order.order_number
            if order_number not in order_groups:
                order_groups[order_number] = []
            order_groups[order_number].append(order)

        logger.info(f"총 {len(order_groups)}개 주문번호 그룹 발견")

        # 다스존 생성 (DAS-01 ~ DAS-N) - 배치 생성
        logger.info(f"다스존 생성 중... (총 {das_zone_count}개)")
        das_zones_data = []
        for i in range(1, das_zone_count + 1):
            das_zone_name = f"DAS-{i:02d}"
            das_zones_data.append({
                "batch_id": batch_id,
                "name": das_zone_name,
                "order_number": None,
                "order_id": None,
                "total_quantity": 0,
                "remaining_quantity": 0
            })
        
        # bulk_insert_mappings로 한 번에 삽입
        self.db.bulk_insert_mappings(DasZone, das_zones_data)
        self.db.flush()
        
        # 생성된 다스존 조회
        das_zones = self.db.query(DasZone).filter(
            DasZone.batch_id == batch_id
        ).order_by(DasZone.name).all()

        # 주문번호별로 다스존에 할당 및 피킹리스트 데이터 준비
        logger.info("피킹리스트 데이터 생성 중...")
        picking_lists_data = []
        das_zones_to_update = []
        
        das_zone_idx = 0
        for order_number, order_list in order_groups.items():
            if das_zone_idx >= len(das_zones):
                logger.warning(f"다스존이 부족합니다. (필요: {len(order_groups)}, 사용 가능: {len(das_zones)})")
                break

            das_zone = das_zones[das_zone_idx]
            
            # 같은 주문번호의 모든 주문의 수량 합산
            total_qty = sum(order.quantity for order in order_list)
            
            # 다스존 업데이트 정보 저장
            das_zones_to_update.append({
                "id": das_zone.id,
                "order_number": order_number,
                "order_id": order_list[0].id,
                "total_quantity": total_qty,
                "remaining_quantity": total_qty
            })

            # 피킹리스트 데이터 준비 (배치 삽입용)
            for order in order_list:
                picking_lists_data.append({
                    "order_id": order.id,
                    "das_zone_id": das_zone.id,
                    "location": order.location,
                    "sku_barcode": order.sku_barcode,
                    "product_name": order.product_name,
                    "option_name": order.option_name,
                    "quantity": order.quantity,
                    "remaining_quantity": order.quantity,
                    "das_zone_name": das_zone.name
                })

            das_zone_idx += 1

        # 다스존 업데이트 (성능 최적화 - bulk update)
        logger.info(f"{len(das_zones_to_update)}개 다스존 업데이트 중...")
        # ID 리스트로 한 번에 조회 (N+1 쿼리 방지)
        das_zone_ids = [dz["id"] for dz in das_zones_to_update]
        das_zones_dict = {dz.id: dz for dz in self.db.query(DasZone).filter(DasZone.id.in_(das_zone_ids)).all()}
        
        for dz_update in das_zones_to_update:
            das_zone = das_zones_dict.get(dz_update["id"])
            if das_zone:
                das_zone.order_number = dz_update["order_number"]
                das_zone.order_id = dz_update["order_id"]
                das_zone.total_quantity = dz_update["total_quantity"]
                das_zone.remaining_quantity = dz_update["remaining_quantity"]
        
        self.db.flush()

        # 피킹리스트 배치 삽입 (한 번에 처리)
        logger.info(f"{len(picking_lists_data)}개 피킹리스트 항목 삽입 중...")
        if picking_lists_data:
            # 배치 크기로 나누어 삽입 (메모리 효율성) - 대용량 최적화
            BATCH_SIZE = 10000  # 5000 -> 10000으로 증가
            for i in range(0, len(picking_lists_data), BATCH_SIZE):
                batch_data = picking_lists_data[i:i + BATCH_SIZE]
                self.db.bulk_insert_mappings(PickingList, batch_data)
                # flush만 하고 commit은 마지막에 한 번만
                if i + BATCH_SIZE < len(picking_lists_data):
                    self.db.flush()  # 중간 flush만 (메모리 해제)
                logger.info(f"피킹리스트 삽입 진행: {min(i + BATCH_SIZE, len(picking_lists_data))}/{len(picking_lists_data)}")

        self.db.commit()
        logger.info(f"피킹리스트 생성 완료: {len(picking_lists_data)}개 항목")

