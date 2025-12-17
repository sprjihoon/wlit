"""
데이터베이스 마이그레이션 스크립트
das_zones 테이블에 order_number 컬럼 추가
"""
import sqlite3
from pathlib import Path

# 데이터베이스 파일 경로
db_path = Path("wms_lite.db")

if not db_path.exists():
    print("데이터베이스 파일이 없습니다. 서버를 실행하면 자동으로 생성됩니다.")
    exit(0)

# 백업 생성
backup_path = Path("wms_lite.db.backup2")
if db_path.exists():
    import shutil
    shutil.copy2(db_path, backup_path)
    print(f"백업 생성: {backup_path}")

# SQLite 연결
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # order_number 컬럼이 있는지 확인
    cursor.execute("PRAGMA table_info(das_zones)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'order_number' in columns:
        print("order_number 컬럼이 이미 존재합니다.")
    else:
        print("order_number 컬럼 추가 중...")
        cursor.execute("ALTER TABLE das_zones ADD COLUMN order_number VARCHAR")
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_das_zones_order_number ON das_zones (order_number)")
        
        # 기존 데이터가 있으면 order_id로부터 order_number 가져오기
        cursor.execute("""
            UPDATE das_zones 
            SET order_number = (
                SELECT order_number 
                FROM orders 
                WHERE orders.id = das_zones.order_id
            )
            WHERE order_id IS NOT NULL
        """)
        
        conn.commit()
        print("마이그레이션 완료!")
        print("das_zones 테이블에 order_number 컬럼이 추가되었습니다.")
    
except Exception as e:
    conn.rollback()
    print(f"\n오류 발생: {e}")
    if backup_path.exists():
        print(f"백업 파일에서 복원하려면: {backup_path}를 wms_lite.db로 복사하세요")
    raise
finally:
    conn.close()

