from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class PickingList(Base):
    __tablename__ = "picking_lists"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), index=True)
    das_zone_id = Column(Integer, ForeignKey("das_zones.id"), index=True)
    location = Column(String, index=True)  # 로케이션 주소
    sku_barcode = Column(String, index=True)  # SKU 바코드
    product_name = Column(String)  # 상품명
    option_name = Column(String, nullable=True)  # 옵션명
    quantity = Column(Integer)  # 수량
    remaining_quantity = Column(Integer)  # 남은 수량 (스캔할 때마다 감소)
    das_zone_name = Column(String)  # 다스존 이름 (예: DAS-01)

    # 관계
    order = relationship("Order", back_populates="picking_lists")
    das_zone = relationship("DasZone", back_populates="picking_lists")
    scan_logs = relationship("ScanLog", back_populates="picking_list")

