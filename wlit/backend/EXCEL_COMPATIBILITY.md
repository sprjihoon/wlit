# 엑셀 파일 호환성 가이드

auto_mach 프로젝트(https://github.com/sprjihoon/auto_mach)의 엑셀 파일 구조와 호환되도록 개선되었습니다.

## 지원하는 엑셀 형식

### 기본 형식 (우리 프로젝트)
```
주문번호 | SKU바코드 | 상품명 | 로케이션 | 수량
ORD-001  | SKU-001   | 상품A  | A-01-01  | 2
```

### auto_mach 호환 형식
다음 컬럼명도 자동으로 인식합니다:

| 우리 컬럼 | 호환 가능한 컬럼명 |
|---------|-----------------|
| 주문번호 | order, tracking_no, tracking |
| SKU바코드 | barcode, sku, 바코드 |
| 상품명 | product_name, product, 상품 |
| 로케이션 | location, loc, 위치 |
| 수량 | qty, quantity, 개수 |

## 주요 개선 사항

### 1. 유연한 헤더 인식
- 헤더 행을 자동으로 감지합니다
- 다양한 컬럼명을 자동으로 매칭합니다
- 헤더가 없어도 첫 번째 행부터 데이터로 처리합니다

### 2. 안전한 데이터 변환
- 숫자 타입 자동 변환 (예: "2.0" → 2)
- 빈 셀 자동 건너뛰기
- 오류가 있는 행은 건너뛰고 계속 처리

### 3. 상세한 오류 메시지
- 각 행별로 구체적인 오류 메시지 제공
- 최대 10개의 오류를 경고로 표시

## 사용 예시

### 예시 1: 기본 형식
```
주문번호    SKU바코드    상품명    로케이션    수량
ORD-001     SKU-001      상품A     A-01-01     2
ORD-002     SKU-002      상품B     B-02-03     1
```

### 예시 2: auto_mach 스타일
```
tracking_no    barcode         product_name    location    qty
ORD-001        SKU-001         상품A           A-01-01     2
ORD-002        SKU-002         상품B           B-02-03     1
```

### 예시 3: 영어 헤더
```
order          barcode         product         location    quantity
ORD-001        SKU-001         상품A           A-01-01     2
ORD-002        SKU-002         상품B           B-02-03     1
```

## 주의사항

1. **컬럼 순서**: 컬럼 순서는 중요하지 않습니다. 헤더 이름으로 자동 인식합니다.
2. **데이터 타입**: 수량은 정수로 변환됩니다 (소수점 제거).
3. **빈 행**: 빈 행은 자동으로 건너뛰어집니다.
4. **필수 필드**: 주문번호, SKU바코드, 로케이션, 수량은 필수입니다.

## 참고

- 원본 프로젝트: https://github.com/sprjihoon/auto_mach
- 엑셀 파서: `backend/app/services/excel_parser.py`

