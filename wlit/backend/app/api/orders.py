from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.order import Order, Batch
from app.models.settings import Settings
from app.services.picking_service import PickingService
from app.services.excel_parser import ExcelParser
from datetime import datetime
import openpyxl
from io import BytesIO
from typing import List, Dict
import os
import logging
import uuid
import json
import asyncio
from threading import Lock

logger = logging.getLogger(__name__)

router = APIRouter()

# 작업 상태 저장소 (메모리 기반, 프로덕션에서는 Redis 권장)
job_status: Dict[str, Dict] = {}
job_status_lock = Lock()


def update_job_status(job_id: str, status: str, progress: int = 0, message: str = "", **kwargs):
    """작업 상태 업데이트"""
    with job_status_lock:
        if job_id not in job_status:
            job_status[job_id] = {
                "status": "pending",
                "progress": 0,
                "message": "",
                "created_at": datetime.now().isoformat()
            }
        job_status[job_id].update({
            "status": status,
            "progress": progress,
            "message": message,
            "updated_at": datetime.now().isoformat(),
            **kwargs
        })


async def read_file_background(
    job_id: str,
    file: UploadFile,
    batch_id: int
):
    """백그라운드에서 파일 읽기 및 처리 (비동기)"""
    import time
    from app.database import SessionLocal
    
    start_time = time.time()
    db = SessionLocal()
    
    try:
        logger.info(f"[작업 {job_id}] 백그라운드 작업 시작")
        update_job_status(job_id, "processing", 5, "파일 읽기 중...")
        
        # 파일 읽기
        file_size = 0
        contents = b""
        chunk_size = 2 * 1024 * 1024  # 2MB씩
        chunk_count = 0
        max_size = 50 * 1024 * 1024  # 50MB
        
        logger.info(f"[작업 {job_id}] 파일 읽기 시작...")
        while True:
            chunk = await file.read(chunk_size)
            if not chunk:
                break
            
            if file_size + len(chunk) > max_size:
                logger.error(f"[작업 {job_id}] 파일 크기 초과: {(file_size + len(chunk)) / (1024*1024):.2f}MB")
                update_job_status(job_id, "error", 0, "파일 크기가 너무 큽니다. 최대 50MB까지 지원합니다.")
                return
            
            contents += chunk
            file_size += len(chunk)
            chunk_count += 1
            
            # 진행 상황 업데이트 (파일 읽기: 5-20%)
            if chunk_count % 3 == 0:
                read_progress = min(20, 5 + int((file_size / max_size) * 15))
                update_job_status(job_id, "processing", read_progress, f"파일 읽기 중... {file_size / (1024*1024):.2f}MB")
        
        logger.info(f"[작업 {job_id}] 파일 읽기 완료: {file_size / (1024*1024):.2f}MB (총 {chunk_count} 청크)")
        
        if file_size == 0:
            update_job_status(job_id, "error", 0, "파일이 비어있습니다.")
            return
        
        # 파일 읽기 완료 후 처리 시작
        process_orders_background(job_id, contents, file.filename, batch_id, db)
        
    except Exception as e:
        logger.error(f"[작업 {job_id}] 백그라운드 작업 실패: {str(e)}", exc_info=True)
        update_job_status(job_id, "error", 0, f"처리 중 오류 발생: {str(e)}")
    finally:
        db.close()


def process_orders_background(
    job_id: str,
    contents: bytes,
    filename: str,
    batch_id: int,
    db: Session = None
):
    """백그라운드에서 주문 처리"""
    import time
    from app.database import SessionLocal
    
    if db is None:
        db = SessionLocal()
    
    start_time = time.time()
    
    try:
        update_job_status(job_id, "processing", 20, "엑셀 파일 파싱 중...")
        
        # ExcelParser 사용
        logger.info(f"[작업 {job_id}] 엑셀 파일 로드 시작 (크기: {len(contents) / (1024*1024):.2f}MB)")
        parser = ExcelParser(contents, filename=filename)
        parser.load()
        logger.info(f"[작업 {job_id}] 엑셀 파일 로드 완료 (총 {parser.sheet.max_row}행)")
        
        if parser.sheet.max_row < 2:
            update_job_status(job_id, "error", 0, "엑셀 파일에 데이터가 없습니다.")
            return
        
        # 헤더 행 확인 및 컬럼 인덱스 찾기
        header_row = parser.get_header_row()
        
        column_indices = {
            "order_number": parser.find_column_index(header_row, [
                "주문번호", "order", "tracking_no", "tracking", "송장번호"
            ]) or 0,
            "sku": parser.find_column_index(header_row, [
                "SKU바코드", "barcode", "sku", "바코드", "상품바코드"
            ]) or 1,
            "product_name": parser.find_column_index(header_row, [
                "상품명", "product_name", "product", "상품", "제품명"
            ]) or 2,
            "option_name": parser.find_column_index(header_row, [
                "옵션명", "option_name", "option", "옵션"
            ]),
            "location": parser.find_column_index(header_row, [
                "로케이션", "location", "loc", "위치"
            ]) or (4 if column_indices.get("option_name") is not None else 3),
            "quantity": parser.find_column_index(header_row, [
                "수량", "qty", "quantity", "개수"
            ]) or (5 if column_indices.get("option_name") is not None else 4),
        }
        
        if column_indices.get("option_name") is None:
            column_indices["location"] = parser.find_column_index(header_row, [
                "로케이션", "location", "loc", "위치", "option_name", "옵션명"
            ]) or 3
            column_indices["quantity"] = parser.find_column_index(header_row, [
                "수량", "qty", "quantity", "개수"
            ]) or 4
        
        has_header = False
        if header_row and len(header_row) > 0:
            first_cell = str(header_row[0]).strip().lower()
            header_keywords = ["주문", "order", "tracking", "barcode", "바코드", "sku", "상품", "product", "로케이션", "location", "수량", "qty", "quantity"]
            if any(keyword in first_cell for keyword in header_keywords):
                has_header = True
            elif first_cell and not first_cell.replace('.', '').replace('-', '').isdigit():
                has_header = True
        
        start_row = 2 if has_header else 1
        total_rows = parser.sheet.max_row - start_row + 1
        
        update_job_status(job_id, "processing", 10, f"데이터 처리 중... (총 {total_rows}행)")
        
        orders_data = []
        errors = []
        processed_count = 0
        BATCH_SIZE = 10000  # 배치 크기 증가 (5000 -> 10000) - 대용량 파일 처리 최적화
        
        # 데이터 행 처리
        for row_idx, row in enumerate(parser.sheet.iter_rows(min_row=start_row, values_only=True), start=start_row):
            # 진행률 업데이트 (20% ~ 90%) - 성능 최적화를 위해 덜 자주 업데이트
            if row_idx % 200 == 0 or row_idx == start_row:  # 50 -> 200으로 변경 (성능 향상)
                progress = min(90, 20 + int((row_idx - start_row) / total_rows * 70))
                update_job_status(job_id, "processing", progress, f"행 {row_idx}/{total_rows} 처리 중... ({processed_count}개 저장됨)")
                # 로그는 덜 자주 출력 (성능 향상)
                if row_idx % 1000 == 0:
                    logger.info(f"[작업 {job_id}] 진행률: {progress}% - 행 {row_idx}/{total_rows} ({processed_count}개 저장됨)")
            
            if not row or all(cell is None or (isinstance(cell, str) and cell.strip() == "") for cell in row):
                continue
            
            if not row[column_indices["order_number"]] or parser.safe_str(row[column_indices["order_number"]]) == "":
                if row_idx < parser.sheet.max_row:
                    next_row = list(parser.sheet.iter_rows(min_row=row_idx+1, max_row=row_idx+1, values_only=True))
                    if not next_row or not next_row[0] or not parser.safe_str(next_row[0][column_indices["order_number"]]):
                        break
                else:
                    break
            
            try:
                row_data = parser.parse_row(row, column_indices)
                if not row_data:
                    continue
                
                is_valid, error_msg = parser.validate_data(row_data)
                if not is_valid:
                    errors.append(f"행 {row_idx}: {error_msg}")
                    continue

                order_dict = {
                    "order_number": row_data["order_number"],
                    "sku_barcode": row_data["sku_barcode"],
                    "product_name": row_data["product_name"],
                    "option_name": row_data.get("option_name"),
                    "location": row_data["location"],
                    "quantity": row_data["quantity"],
                    "batch_id": batch_id
                }
                orders_data.append(order_dict)
                processed_count += 1
                
                if len(orders_data) >= BATCH_SIZE:
                    db.bulk_insert_mappings(Order, orders_data)
                    db.flush()  # commit 대신 flush 사용 (더 빠름, 마지막에 한 번만 commit)
                    orders_data = []
                    
            except Exception as e:
                errors.append(f"행 {row_idx}: 처리 중 오류 발생 - {str(e)}")
                continue

        # 남은 데이터 저장
        if orders_data:
            db.bulk_insert_mappings(Order, orders_data)
            db.flush()  # 마지막 flush
        
        # 모든 데이터 삽입 완료 후 한 번만 commit (성능 최적화)
        db.commit()
        logger.info(f"[작업 {job_id}] 주문 데이터 저장 완료: {processed_count}개 (총 {len(orders_data) if orders_data else 0}개 남은 데이터 포함)")
        
        if processed_count == 0:
            update_job_status(job_id, "error", 0, "주문 데이터가 없습니다.")
            return
        
        update_job_status(job_id, "processing", 95, "피킹리스트 생성 중...")
        logger.info(f"[작업 {job_id}] 피킹리스트 생성 시작 (회차 ID: {batch_id})")
        
        # 피킹리스트 자동 생성
        try:
            picking_service = PickingService(db)
            picking_service.generate_picking_list(batch_id)
            logger.info(f"[작업 {job_id}] 피킹리스트 생성 완료")
        except Exception as e:
            logger.error(f"[작업 {job_id}] 피킹리스트 생성 실패: {str(e)}", exc_info=True)
        
        processing_time = time.time() - start_time
        
        update_job_status(
            job_id, 
            "completed", 
            100, 
            f"업로드 완료: {processed_count}개 주문 처리됨",
            batch_id=batch_id,
            orders_count=processed_count,
            processing_time=round(processing_time, 2),
            errors=errors[:10] if errors else []
        )
        
    except Exception as e:
        logger.error(f"백그라운드 작업 실패: {str(e)}", exc_info=True)
        update_job_status(job_id, "error", 0, f"처리 중 오류 발생: {str(e)}")
    finally:
        db.close()


@router.post("/upload")
async def upload_orders(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    주문 엑셀 업로드 (비동기 처리)
    엑셀 형식: 주문번호 | SKU바코드 | 상품명 | 로케이션 | 수량
    
    대용량 파일 지원: 최대 50MB
    백그라운드에서 처리되며, 진행 상황은 SSE로 확인 가능
    """
    try:
        logger.info(f"파일 업로드 시작: {file.filename}")
        if not file.filename:
            logger.error("파일명이 없습니다")
            raise HTTPException(status_code=400, detail="파일명이 없습니다.")
        
        # 파일 확장자 확인 (더 유연하게)
        file_ext = os.path.splitext(file.filename)[1].lower()
        logger.info(f"파일 확장자: {file_ext}")
        # .xls, .xlsx 모두 허용 (확장자만 확인, 실제 파일 형식은 ExcelParser에서 검증)
        if file_ext not in ['.xlsx', '.xls', '.html']:
            logger.warning(f"알 수 없는 파일 확장자: {file_ext}, 계속 진행합니다.")
            # 확장자가 없거나 알 수 없는 경우에도 계속 진행 (ExcelParser에서 실제 형식 확인)

        # 작업 ID 생성 (파일 읽기 전에 생성하여 즉시 응답 가능)
        job_id = str(uuid.uuid4())
        
        # 새 회차 생성
        batch = Batch(
            name=f"{datetime.now().strftime('%Y-%m-%d %H:%M')} 회차",
            is_active=1
        )
        db.add(batch)
        db.flush()
        
        # 작업 상태 초기화
        update_job_status(job_id, "pending", 0, "파일 읽기 준비 중...", batch_id=batch.id)
        
        # 파일 읽기 및 처리를 백그라운드로 이동 (즉시 응답 반환)
        # 주의: UploadFile은 스트림이므로 백그라운드에서 읽기 전에 파일 포인터를 리셋해야 함
        logger.info(f"백그라운드 작업 시작: job_id={job_id}, batch_id={batch.id}, 파일명={file.filename}")
        
        # 파일 스트림을 백그라운드로 전달 (비동기 함수를 백그라운드 태스크로 실행)
        background_tasks.add_task(
            read_file_background,
            job_id,
            file,
            batch.id
        )
        
        logger.info(f"백그라운드 작업 등록 완료: job_id={job_id}")
        
        return {
            "message": "파일 업로드가 시작되었습니다. 진행 상황을 확인하세요.",
            "job_id": job_id,
            "batch_id": batch.id,
            "status": "pending"
        }
    except HTTPException as e:
        logger.error(f"HTTPException 발생: {e.status_code} - {e.detail}")
        raise
    except ValueError as e:
        logger.error(f"ValueError: {str(e)}", exc_info=True)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"예상치 못한 오류 발생: {type(e).__name__}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"파일 업로드 중 오류 발생: {str(e)}")


@router.get("/upload/status/{job_id}")
async def get_upload_status(job_id: str):
    """업로드 작업 상태 조회"""
    with job_status_lock:
        if job_id not in job_status:
            raise HTTPException(status_code=404, detail="작업을 찾을 수 없습니다.")
        return job_status[job_id]


@router.get("/upload/progress/{job_id}")
async def stream_upload_progress(job_id: str):
    """SSE를 통한 업로드 진행 상황 스트리밍"""
    async def event_generator():
        last_status = None
        while True:
            with job_status_lock:
                if job_id not in job_status:
                    yield f"data: {json.dumps({'error': '작업을 찾을 수 없습니다.'})}\n\n"
                    break
                
                current_status = job_status[job_id].copy()
            
            # 상태가 변경되었거나 처음인 경우에만 전송
            if current_status != last_status:
                yield f"data: {json.dumps(current_status)}\n\n"
                last_status = current_status
                
                # 완료 또는 오류 상태면 종료
                if current_status.get("status") in ["completed", "error"]:
                    break
            
            await asyncio.sleep(0.5)  # 0.5초마다 체크
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.get("/batches")
async def get_batches(db: Session = Depends(get_db)):
    """회차 목록 조회"""
    batches = db.query(Batch).order_by(Batch.created_at.desc()).all()
    return [{
        "id": b.id,
        "name": b.name,
        "created_at": b.created_at.isoformat(),
        "is_active": b.is_active
    } for b in batches]

