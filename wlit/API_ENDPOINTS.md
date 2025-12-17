# API 엔드포인트 목록

## 기본 정보
- 서버 주소: http://localhost:8000
- API 문서: http://localhost:8000/docs

## 사용 가능한 엔드포인트

### 1. 주문 관리

#### 회차 목록 조회
```
GET /api/orders/batches
```
응답 예시:
```json
[
  {
    "id": 1,
    "name": "2024-01-15 10:30 회차",
    "created_at": "2024-01-15T10:30:00",
    "is_active": 1
  }
]
```

#### 주문 엑셀 업로드
```
POST /api/orders/upload
Content-Type: multipart/form-data
Body: file (엑셀 파일)
```

### 2. 피킹리스트

#### 피킹리스트 조회
```
GET /api/picking/list/{batch_id}
```
예시: `GET /api/picking/list/1`

#### 피킹 진행률 확인
```
GET /api/picking/progress/{batch_id}
```
예시: `GET /api/picking/progress/1`

### 3. 스캔 처리

#### 상품 스캔
```
POST /api/scan/
Content-Type: application/json
Body: {
  "worker_name": "작업자1",
  "location": "A-01-01",
  "sku_barcode": "SKU-001",
  "batch_id": 1
}
```

**중요**: 경로 끝에 슬래시(`/`)가 필요합니다: `/api/scan/`

### 4. 관리자 설정

#### 다스존 개수 조회
```
GET /api/admin/settings/das-zone-count
```

#### 다스존 개수 설정
```
POST /api/admin/settings/das-zone-count
Content-Type: application/json
Body: {
  "count": 30
}
```

## 일반적인 오류

### 404 Not Found
- 경로가 잘못되었습니다
- 엔드포인트 끝에 슬래시(`/`)가 필요한지 확인하세요
- 예: `/api/scan/` (O), `/api/scan` (X)

### 400 Bad Request
- 요청 데이터가 올바르지 않습니다
- Content-Type이 올바른지 확인하세요
- 필수 필드가 모두 포함되었는지 확인하세요

## 테스트 방법

### 브라우저에서
1. http://localhost:8000/docs 접속
2. Swagger UI에서 각 API를 테스트할 수 있습니다

### curl 명령어로
```bash
# 회차 목록 조회
curl http://localhost:8000/api/orders/batches

# 스캔 처리 (예시)
curl -X POST http://localhost:8000/api/scan/ \
  -H "Content-Type: application/json" \
  -d '{"worker_name":"test","location":"A-01","sku_barcode":"SKU-001","batch_id":1}'
```

