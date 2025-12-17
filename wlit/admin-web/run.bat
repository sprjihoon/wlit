@echo off
cd /d "%~dp0"
echo WMS Lite Admin Web 시작 중...
echo 현재 디렉토리: %CD%
echo.

REM Node modules 확인 및 설치
if not exist node_modules (
    echo 의존성 설치 중...
    call npm install
)

echo.
echo 개발 서버 시작 중...
echo 브라우저에서 http://localhost:3000 접속
echo.
call npm run dev

pause

