@echo off
cd /d "%~dp0"
echo WMS Lite Backend Server 시작 중...
echo 현재 디렉토리: %CD%
echo.

REM 가상환경 확인 및 생성
if not exist venv (
    echo 가상환경 생성 중...
    python -m venv venv
)

REM 가상환경 활성화
call venv\Scripts\activate.bat

REM 의존성 설치
echo 의존성 설치 중...
pip install -r requirements.txt

echo.
echo 서버 시작 중...
echo API 문서: http://localhost:8000/docs
echo.
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --timeout-keep-alive 300 --timeout-graceful-shutdown 300

pause

