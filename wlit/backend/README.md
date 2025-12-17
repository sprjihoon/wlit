# WMS Lite Backend API

물류센터 현장용 WMS Lite 시스템의 REST API 서버입니다.

## 설치 및 실행

```bash
# 가상환경 생성 (권장)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 서버 실행
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API 엔드포인트

### 주문 관리
- `POST /api/orders/upload` - 주문 엑셀 업로드
- `GET /api/orders/batches` - 회차 목록 조회

### 피킹리스트
- `GET /api/picking/list/{batch_id}` - 피킹리스트 조회
- `GET /api/picking/progress/{batch_id}` - 피킹 진행률 확인

### 스캔 처리
- `POST /api/scan/` - 상품 스캔 처리

### 관리자 설정
- `GET /api/admin/settings/das-zone-count` - 다스존 개수 조회
- `POST /api/admin/settings/das-zone-count` - 다스존 개수 설정

## API 문서

서버 실행 후 다음 URL에서 API 문서를 확인할 수 있습니다:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

