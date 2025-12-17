"""
테스트용 엑셀 파일 생성 스크립트
실행: python test_order_template.py
"""
import openpyxl
from openpyxl import Workbook

# 새 워크북 생성
wb = Workbook()
ws = wb.active

# 헤더 작성
headers = ["주문번호", "SKU바코드", "상품명", "로케이션", "수량"]
ws.append(headers)

# 샘플 데이터
sample_data = [
    ["ORD-001", "SKU-001", "상품A", "A-01-01", 2],
    ["ORD-002", "SKU-002", "상품B", "B-02-03", 1],
    ["ORD-003", "SKU-001", "상품A", "A-01-01", 3],
    ["ORD-004", "SKU-003", "상품C", "C-03-05", 1],
    ["ORD-005", "SKU-004", "상품D", "D-04-02", 2],
]

for row in sample_data:
    ws.append(row)

# 파일 저장
filename = "test_orders.xlsx"
wb.save(filename)
print(f"테스트 엑셀 파일이 생성되었습니다: {filename}")
print(f"파일 위치: {__file__.replace('test_order_template.py', filename)}")

