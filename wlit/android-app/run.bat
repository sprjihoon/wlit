@echo off
echo ========================================
echo WMS Lite 안드로이드 앱 실행
echo ========================================
echo.
echo 안드로이드 앱을 실행하는 방법:
echo.
echo 1. Android Studio에서 실행:
echo    - Android Studio를 엽니다
echo    - File > Open > android-app 폴더 선택
echo    - Run 버튼 클릭 (또는 Shift+F10)
echo.
echo 2. 명령줄에서 실행 (Gradle wrapper 필요):
echo    - gradlew.bat installDebug (디바이스에 설치)
echo    - gradlew.bat run (실행)
echo.
echo 3. 서버 주소 설정:
echo    - ApiService.kt 파일에서 BASE_URL을 실제 서버 주소로 변경하세요
echo    - 현재 설정: http://192.168.0.100:8000/api/
echo.
echo ========================================
echo.
echo Android Studio가 설치되어 있나요? (Y/N)
set /p answer=
if /i "%answer%"=="Y" (
    echo Android Studio를 실행하여 android-app 폴더를 여세요.
) else (
    echo Android Studio를 설치하거나, Gradle wrapper를 사용하여 빌드하세요.
)
pause

