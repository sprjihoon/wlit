from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.picking_list import PickingList
from app.models.scan_log import ScanLog
from app.models.das_zone import DasZone
from app.models.order import Batch
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

router = APIRouter()


class ScanRequest(BaseModel):
    worker_name: str
    location: str
    sku_barcode: str
    batch_id: int


class ScanResponse(BaseModel):
    success: bool
    message: str
    das_zone: Optional[str] = None
    current_count: Optional[int] = None
    total_count: Optional[int] = None
    is_product_completed: bool = False
    is_all_completed: bool = False


class ErrorResponse(BaseModel):
    detail: str


@router.post("/", response_model=ScanResponse)
async def scan_product(
    request: ScanRequest,
    db: Session = Depends(get_db)
):
    """
    상품 스캔 처리
    규칙:
    - 스캔 1회 = 수량 1
    - 다른 로케이션에서 스캔 시 오류
    - 이 회차에 없는 SKU 스캔 시 오류
    - 이미 수량이 0인 SKU 스캔 시 오류
    """
    # 해당 회차의 피킹리스트에서 로케이션과 SKU가 일치하는 항목 찾기
    picking_list = db.query(PickingList).join(
        DasZone
    ).filter(
        DasZone.batch_id == request.batch_id,
        PickingList.location == request.location,
        PickingList.sku_barcode == request.sku_barcode
    ).first()

    if not picking_list:
        # 이 회차에 없는 SKU이거나 로케이션이 다른 경우
        # 정확한 오류 메시지 제공
        batch = db.query(Batch).filter(Batch.id == request.batch_id).first()
        if not batch:
            raise HTTPException(status_code=404, detail="회차를 찾을 수 없습니다.")
        
        # 같은 SKU가 다른 로케이션에 있는지 확인
        other_location = db.query(PickingList).join(
            DasZone
        ).filter(
            DasZone.batch_id == request.batch_id,
            PickingList.sku_barcode == request.sku_barcode
        ).first()
        
        if other_location:
            raise HTTPException(
                status_code=400,
                detail=f"잘못된 로케이션입니다. 이 상품은 '{other_location.location}'에서 스캔해야 합니다."
            )
        
        # SKU가 이 회차에 없는지 확인
        raise HTTPException(
            status_code=400,
            detail="이 회차에 없는 상품입니다."
        )

    # 이미 수량이 0인 경우
    if picking_list.remaining_quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="이 상품의 피킹이 이미 완료되었습니다."
        )

    # 스캔 처리 (수량 1 감소)
    picking_list.remaining_quantity -= 1
    das_zone = picking_list.das_zone
    das_zone.remaining_quantity -= 1

    # 스캔 로그 기록
    scan_log = ScanLog(
        picking_list_id=picking_list.id,
        worker_name=request.worker_name,
        sku_barcode=request.sku_barcode,
        location=request.location,
        das_zone_name=picking_list.das_zone_name,
        scanned_at=datetime.utcnow()
    )
    db.add(scan_log)

    # 응답 메시지 생성
    scanned_count = picking_list.quantity - picking_list.remaining_quantity
    total_count = picking_list.quantity
    is_product_completed = picking_list.remaining_quantity == 0

    # 모든 다스존 완료 여부 확인
    batch = db.query(Batch).filter(Batch.id == request.batch_id).first()
    all_picking_lists = db.query(PickingList).join(
        DasZone
    ).filter(
        DasZone.batch_id == request.batch_id
    ).all()
    
    is_all_completed = all(pl.remaining_quantity == 0 for pl in all_picking_lists)

    db.commit()

    # 다스존 안내 메시지
    message = f"{picking_list.das_zone_name} ({scanned_count}/{total_count})"
    if is_product_completed:
        message = "이 상품 피킹 완료"
    if is_all_completed:
        message = "모든 다스존 피킹 완료"

    return ScanResponse(
        success=True,
        message=message,
        das_zone=picking_list.das_zone_name,
        current_count=scanned_count,
        total_count=total_count,
        is_product_completed=is_product_completed,
        is_all_completed=is_all_completed
    )
