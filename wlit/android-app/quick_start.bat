@echo off
chcp 65001 >nul
echo ========================================
echo WMS Lite 안드로이드 앱 실행 가이드
echo ========================================
echo.
echo 현재 서버 설정: http://192.168.1.11:8000/api/
echo.
echo 실행 방법:
echo.
echo 1. Android Studio에서 실행 (권장)
echo    - Android Studio 실행
echo    - File ^> Open ^> android-app 폴더 선택
echo    - Run 버튼 클릭 (Shift+F10)
echo.
echo 2. 명령줄에서 실행
echo    - Gradle Wrapper가 필요합니다
echo    - gradlew.bat assembleDebug
echo    - gradlew.bat installDebug
echo.
echo ========================================
echo.
echo Android Studio를 실행하시겠습니까? (Y/N)
set /p answer=
if /i "%answer%"=="Y" (
    echo Android Studio 실행 중...
    start "" "C:\Program Files\Android\Android Studio\bin\studio64.exe" "%CD%"
    if errorlevel 1 (
        echo Android Studio를 찾을 수 없습니다.
        echo 수동으로 Android Studio를 실행하여 android-app 폴더를 여세요.
    )
) else (
    echo Android Studio를 수동으로 실행하여 android-app 폴더를 여세요.
)
echo.
pause

