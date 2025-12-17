from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from app.database import get_db
from app.models.picking_list import PickingList
from app.models.order import Batch
from app.models.das_zone import DasZone
from typing import Optional

router = APIRouter()


@router.get("/list/{batch_id}")
async def get_picking_list(
    batch_id: int,
    sort_by: Optional[str] = Query("location", description="정렬 기준: location, sku_barcode, product_name, quantity, das_zone"),
    order: Optional[str] = Query("asc", description="정렬 순서: asc, desc"),
    db: Session = Depends(get_db)
):
    """
    피킹리스트 조회 (상세 리스트)
    반환 형식: 로케이션 | SKU바코드 | 상품명 | 수량 | 다스존
    정렬 가능: sort_by (location, sku_barcode, product_name, quantity, das_zone), order (asc, desc)
    """
    # 정렬 기준 매핑
    sort_mapping = {
        "location": PickingList.location,
        "sku_barcode": PickingList.sku_barcode,
        "product_name": PickingList.product_name,
        "quantity": PickingList.quantity,
        "das_zone": PickingList.das_zone_name,
    }
    
    # 정렬 방향
    sort_column = sort_mapping.get(sort_by, PickingList.location)
    sort_order = desc if order.lower() == "desc" else asc
    
    picking_lists = db.query(PickingList).join(
        DasZone
    ).filter(
        DasZone.batch_id == batch_id
    ).order_by(
        sort_order(sort_column),
        PickingList.das_zone_name  # 보조 정렬
    ).all()

    return [{
        "id": pl.id,
        "location": pl.location,
        "sku_barcode": pl.sku_barcode,
        "product_name": pl.product_name,
        "option_name": pl.option_name,
        "quantity": pl.quantity,
        "remaining_quantity": pl.remaining_quantity,
        "das_zone": pl.das_zone_name
    } for pl in picking_lists]


@router.get("/summary/{batch_id}")
async def get_picking_summary(
    batch_id: int,
    sort_by: Optional[str] = Query("location", description="정렬 기준: location, sku_barcode, product_name, total_quantity"),
    order: Optional[str] = Query("asc", description="정렬 순서: asc, desc"),
    db: Session = Depends(get_db)
):
    """
    SKU별 집계 피킹리스트 (전체 피킹)
    같은 SKU의 총 수량을 집계하여 보여줍니다.
    반환 형식: 로케이션 | SKU바코드 | 상품명 | 총 수량 | 남은 수량
    """
    # SKU별 집계
    summary_query = db.query(
        PickingList.location,
        PickingList.sku_barcode,
        PickingList.product_name,
        PickingList.option_name,
        func.sum(PickingList.quantity).label('total_quantity'),
        func.sum(PickingList.remaining_quantity).label('total_remaining_quantity')
    ).join(
        DasZone
    ).filter(
        DasZone.batch_id == batch_id
    ).group_by(
        PickingList.location,
        PickingList.sku_barcode,
        PickingList.product_name,
        PickingList.option_name
    )
    
    # 정렬
    sort_mapping = {
        "location": PickingList.location,
        "sku_barcode": PickingList.sku_barcode,
        "product_name": PickingList.product_name,
        "total_quantity": func.sum(PickingList.quantity),
    }
    
    sort_column = sort_mapping.get(sort_by, PickingList.location)
    if order.lower() == "desc":
        summary_query = summary_query.order_by(desc(sort_column))
    else:
        summary_query = summary_query.order_by(asc(sort_column))
    
    results = summary_query.all()
    
    return [{
        "location": row.location,
        "sku_barcode": row.sku_barcode,
        "product_name": row.product_name,
        "option_name": row.option_name,
        "total_quantity": int(row.total_quantity),
        "total_remaining_quantity": int(row.total_remaining_quantity)
    } for row in results]


@router.get("/progress/{batch_id}")
async def get_picking_progress(
    batch_id: int,
    db: Session = Depends(get_db)
):
    """피킹 진행률 확인"""
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="회차를 찾을 수 없습니다.")

    picking_lists = db.query(PickingList).join(
        DasZone
    ).filter(
        DasZone.batch_id == batch_id
    ).all()

    total_items = len(picking_lists)
    completed_items = sum(1 for pl in picking_lists if pl.remaining_quantity == 0)
    
    total_quantity = sum(pl.quantity for pl in picking_lists)
    scanned_quantity = sum(pl.quantity - pl.remaining_quantity for pl in picking_lists)

    # 다스존 완료 여부 확인
    das_zones = db.query(DasZone).filter(DasZone.batch_id == batch_id).all()
    
    completed_das_zones = sum(
        1 for dz in das_zones 
        if all(pl.remaining_quantity == 0 for pl in dz.picking_lists)
    )

    progress_percentage = (scanned_quantity / total_quantity * 100) if total_quantity > 0 else 0

    return {
        "batch_id": batch_id,
        "batch_name": batch.name,
        "total_items": total_items,
        "completed_items": completed_items,
        "total_quantity": total_quantity,
        "scanned_quantity": scanned_quantity,
        "remaining_quantity": total_quantity - scanned_quantity,
        "progress_percentage": round(progress_percentage, 2),
        "total_das_zones": len(das_zones),
        "completed_das_zones": completed_das_zones,
        "is_all_completed": all(pl.remaining_quantity == 0 for pl in picking_lists)
    }

