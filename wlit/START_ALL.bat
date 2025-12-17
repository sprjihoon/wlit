@echo off
chcp 65001 >nul
echo ========================================
echo WMS Lite 전체 시스템 시작
echo ========================================
echo.

REM 백엔드 서버 시작
echo [1/3] 백엔드 서버 시작 중...
start "WMS Lite Backend" cmd /k "cd /d %~dp0backend && run.bat"

REM 잠시 대기
timeout /t 5 /nobreak >nul 2>&1

REM 관리자 웹 시작
echo [2/3] 관리자 웹 시작 중...
start "WMS Lite Admin Web" cmd /k "cd /d %~dp0admin-web && run.bat"

REM 잠시 대기
timeout /t 3 /nobreak >nul 2>&1

echo [3/3] 안드로이드 앱 실행 안내
echo.
echo ========================================
echo 시스템 시작 완료!
echo ========================================
echo.
echo 백엔드 서버: http://localhost:8000
echo 관리자 웹: http://localhost:3000
echo API 문서: http://localhost:8000/docs
echo.
echo 안드로이드 앱 실행:
echo 1. Android Studio 실행
echo 2. android-app 폴더 열기
echo 3. Run 버튼 클릭
echo.
echo 서버 IP 주소: 192.168.1.11
echo 안드로이드 앱에서 사용할 API 주소: http://192.168.1.11:8000/api/
echo.
pause

