"""
데이터베이스 마이그레이션 스크립트
orders와 picking_lists 테이블에 option_name 컬럼 추가
"""
import sqlite3
from pathlib import Path

# 데이터베이스 파일 경로
db_path = Path("wms_lite.db")

if not db_path.exists():
    print("데이터베이스 파일이 없습니다. 서버를 실행하면 자동으로 생성됩니다.")
    exit(0)

# 백업 생성
backup_path = Path("wms_lite.db.backup3")
if db_path.exists():
    import shutil
    shutil.copy2(db_path, backup_path)
    print(f"백업 생성: {backup_path}")

# SQLite 연결
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # orders 테이블에 option_name 컬럼 추가
    cursor.execute("PRAGMA table_info(orders)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'option_name' not in columns:
        print("orders 테이블에 option_name 컬럼 추가 중...")
        cursor.execute("ALTER TABLE orders ADD COLUMN option_name VARCHAR")
    
    # picking_lists 테이블에 option_name 컬럼 추가
    cursor.execute("PRAGMA table_info(picking_lists)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'option_name' not in columns:
        print("picking_lists 테이블에 option_name 컬럼 추가 중...")
        cursor.execute("ALTER TABLE picking_lists ADD COLUMN option_name VARCHAR")
        
        # 기존 데이터가 있으면 orders에서 option_name 가져오기
        cursor.execute("""
            UPDATE picking_lists 
            SET option_name = (
                SELECT option_name 
                FROM orders 
                WHERE orders.id = picking_lists.order_id
            )
            WHERE order_id IS NOT NULL
        """)
    
    conn.commit()
    print("마이그레이션 완료!")
    print("orders와 picking_lists 테이블에 option_name 컬럼이 추가되었습니다.")
    
except Exception as e:
    conn.rollback()
    print(f"\n오류 발생: {e}")
    if backup_path.exists():
        print(f"백업 파일에서 복원하려면: {backup_path}를 wms_lite.db로 복사하세요")
    raise
finally:
    conn.close()

