"""
데이터베이스 마이그레이션 스크립트
order_number의 unique 제약 제거
"""
import sqlite3
import os
from pathlib import Path

# 데이터베이스 파일 경로
db_path = Path("wms_lite.db")

if not db_path.exists():
    print("데이터베이스 파일이 없습니다. 서버를 실행하면 자동으로 생성됩니다.")
    exit(0)

# 백업 생성
backup_path = Path("wms_lite.db.backup")
if db_path.exists():
    import shutil
    shutil.copy2(db_path, backup_path)
    print(f"백업 생성: {backup_path}")

# SQLite 연결
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # 기존 테이블 구조 확인
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='orders'")
    result = cursor.fetchone()
    if result:
        print("현재 orders 테이블 구조:")
        print(result[0])
    
    # unique 제약이 있는지 확인
    cursor.execute("PRAGMA index_list('orders')")
    indexes = cursor.fetchall()
    print(f"\n현재 인덱스: {indexes}")
    
    # orders 테이블의 데이터 백업
    cursor.execute("SELECT * FROM orders")
    orders_data = cursor.fetchall()
    print(f"\n백업할 주문 데이터: {len(orders_data)}개")
    
    # 기존 테이블 삭제
    print("\n기존 테이블 삭제 중...")
    cursor.execute("DROP TABLE IF EXISTS orders")
    
    # 새 테이블 생성 (unique 제약 없이)
    print("새 테이블 생성 중...")
    cursor.execute("""
        CREATE TABLE orders (
            id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            order_number VARCHAR NOT NULL,
            sku_barcode VARCHAR,
            product_name VARCHAR,
            location VARCHAR,
            quantity INTEGER NOT NULL,
            batch_id INTEGER NOT NULL,
            created_at DATETIME,
            FOREIGN KEY(batch_id) REFERENCES batches (id)
        )
    """)
    
    # 인덱스 생성 (unique 없이)
    cursor.execute("CREATE INDEX ix_orders_order_number ON orders (order_number)")
    cursor.execute("CREATE INDEX ix_orders_sku_barcode ON orders (sku_barcode)")
    cursor.execute("CREATE INDEX ix_orders_location ON orders (location)")
    cursor.execute("CREATE INDEX ix_orders_batch_id ON orders (batch_id)")
    
    # 데이터 복원
    if orders_data:
        print(f"\n데이터 복원 중... ({len(orders_data)}개)")
        # 컬럼 순서 확인
        cursor.execute("PRAGMA table_info(orders)")
        columns = [col[1] for col in cursor.fetchall()]
        
        # 데이터 삽입
        for row in orders_data:
            # id를 제외한 데이터만 삽입 (id는 자동 생성)
            placeholders = ','.join(['?' for _ in range(len(row)-1)])
            cursor.execute(f"""
                INSERT INTO orders (order_number, sku_barcode, product_name, location, quantity, batch_id, created_at)
                VALUES ({placeholders})
            """, row[1:])  # id 제외
    
    conn.commit()
    print("\n마이그레이션 완료!")
    print("order_number의 unique 제약이 제거되었습니다.")
    
except Exception as e:
    conn.rollback()
    print(f"\n오류 발생: {e}")
    if backup_path.exists():
        print(f"백업 파일에서 복원하려면: {backup_path}를 wms_lite.db로 복사하세요")
    raise
finally:
    conn.close()

