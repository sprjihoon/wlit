from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class DasZone(Base):
    __tablename__ = "das_zones"

    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(Integer, ForeignKey("batches.id"), index=True)
    name = Column(String, index=True)  # 다스존 이름 (예: DAS-01)
    order_number = Column(String, index=True, nullable=True)  # 할당된 주문번호 (같은 주문번호는 같은 다스존)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)  # 할당된 주문 ID (대표 주문)
    total_quantity = Column(Integer, default=0)  # 총 수량
    remaining_quantity = Column(Integer, default=0)  # 남은 수량

    # 관계
    batch = relationship("Batch", back_populates="das_zones")
    picking_lists = relationship("PickingList", back_populates="das_zone")

