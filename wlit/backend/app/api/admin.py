from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.settings import Settings
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class DasZoneCountRequest(BaseModel):
    count: int


@router.get("/settings/das-zone-count")
async def get_das_zone_count(db: Session = Depends(get_db)):
    """다스존 개수 조회"""
    try:
        setting = db.query(Settings).filter(Settings.key == "das_zone_count").first()
        if setting:
            count = int(setting.value)
            logger.info(f"다스존 개수 조회 성공: {count}")
            return {"count": count}
        logger.info("다스존 개수 설정이 없어 기본값(30) 반환")
        return {"count": 30}  # 기본값
    except Exception as e:
        logger.error(f"다스존 개수 조회 오류: {str(e)}", exc_info=True)
        # 오류 발생 시에도 기본값 반환하여 서비스 중단 방지
        return {"count": 30}


@router.post("/settings/das-zone-count")
async def set_das_zone_count(
    request: DasZoneCountRequest,
    db: Session = Depends(get_db)
):
    """다스존 개수 설정"""
    if request.count < 1:
        raise HTTPException(status_code=400, detail="다스존 개수는 1 이상이어야 합니다.")
    if request.count > 1000:
        raise HTTPException(status_code=400, detail="다스존 개수는 1000 이하여야 합니다.")

    setting = db.query(Settings).filter(Settings.key == "das_zone_count").first()
    if setting:
        setting.value = str(request.count)
    else:
        setting = Settings(key="das_zone_count", value=str(request.count))
        db.add(setting)
    
    db.commit()
    return {"message": "다스존 개수가 설정되었습니다.", "count": request.count}

