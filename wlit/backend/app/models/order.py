from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String, index=True)  # 주문번호 (같은 주문번호가 여러 번 나올 수 있음 - 각각 다른 다스존에 할당)
    sku_barcode = Column(String, index=True)  # SKU 바코드
    product_name = Column(String)  # 상품명
    option_name = Column(String, nullable=True)  # 옵션명
    location = Column(String, index=True)  # 로케이션 주소
    quantity = Column(Integer)  # 수량
    batch_id = Column(Integer, ForeignKey("batches.id"), index=True)  # 회차 ID
    created_at = Column(DateTime, default=datetime.utcnow)

    # 관계
    batch = relationship("Batch", back_populates="orders")
    picking_lists = relationship("PickingList", back_populates="order")


class Batch(Base):
    __tablename__ = "batches"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)  # 회차명 (예: "2024-01-15 회차")
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Integer, default=1)  # 1: 활성, 0: 완료

    # 관계
    orders = relationship("Order", back_populates="batch")
    das_zones = relationship("DasZone", back_populates="batch")

