from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class ScanLog(Base):
    __tablename__ = "scan_logs"

    id = Column(Integer, primary_key=True, index=True)
    picking_list_id = Column(Integer, ForeignKey("picking_lists.id"), index=True)
    worker_name = Column(String)  # 작업자 이름
    sku_barcode = Column(String)  # SKU 바코드
    location = Column(String)  # 로케이션 주소
    das_zone_name = Column(String)  # 다스존 이름
    scanned_at = Column(DateTime, default=datetime.utcnow)

    # 관계
    picking_list = relationship("PickingList", back_populates="scan_logs")

