# 안드로이드 앱 실행 가이드

## 현재 서버 설정

- **서버 IP**: `192.168.1.11:8000`
- **API 주소**: `http://192.168.1.11:8000/api/`

## 실행 방법

### 1. Android Studio에서 실행 (권장)

1. **Android Studio 실행**
   ```
   File > Open > android-app 폴더 선택
   ```

2. **Gradle 동기화**
   - 자동으로 시작되거나
   - `File > Sync Project with Gradle Files` 클릭

3. **기기 선택**
   - 상단 툴바에서 기기 선택
   - 실제 안드로이드 태블릿 연결 (USB 디버깅 활성화)
   - 또는 에뮬레이터 실행

4. **앱 실행**
   - Run 버튼 클릭 (▶️) 또는 `Shift + F10`
   - 또는 `Run > Run 'app'`

### 2. 명령줄에서 실행 (Gradle Wrapper 필요)

Gradle Wrapper가 없으면 먼저 생성:
```bash
cd android-app
gradle wrapper
```

그 다음 실행:
```bash
gradlew.bat assembleDebug
gradlew.bat installDebug
```

## 사전 확인 사항

### ✅ 백엔드 서버 실행 확인
```bash
# 백엔드가 실행 중인지 확인
curl http://192.168.1.11:8000/api/orders/batches
```

### ✅ 네트워크 연결 확인
- 안드로이드 기기와 PC가 같은 Wi-Fi 네트워크에 연결되어 있어야 합니다
- 방화벽에서 포트 8000이 열려있는지 확인

### ✅ 서버 주소 변경 (필요시)

`app/src/main/java/com/wmslite/app/api/ApiService.kt` 파일에서:
- **로컬 네트워크**: `http://192.168.1.11:8000/api/` (현재 설정)
- **에뮬레이터**: `http://10.0.2.2:8000/api/` (로컬호스트)
- **다른 서버**: `http://YOUR_SERVER_IP:8000/api/`

## 앱 사용 방법

1. **앱 실행**
   - 앱이 자동으로 활성 회차를 로드합니다
   - 피킹리스트가 표시됩니다

2. **작업자 이름 설정**
   - 상단의 작업자 이름 입력란에 이름 입력
   - "저장" 버튼 클릭

3. **로케이션 선택**
   - 피킹리스트에서 작업할 항목 클릭
   - 현재 로케이션이 업데이트됩니다

4. **바코드 스캔**
   - "바코드 스캔" 버튼 클릭
   - 카메라로 상품 바코드 스캔
   - 다스존 안내 메시지 확인 (예: DAS-03 (1/2))

5. **완료 확인**
   - 모든 항목 스캔 완료 시 "모든 다스존 피킹 완료" 메시지 표시

## 문제 해결

### 앱이 서버에 연결되지 않는 경우
1. 백엔드 서버가 실행 중인지 확인
2. PC IP 주소 확인: `ipconfig` (Windows)
3. 같은 네트워크에 연결되어 있는지 확인
4. 방화벽 설정 확인

### 빌드 오류가 발생하는 경우
1. Gradle 동기화: `File > Sync Project with Gradle Files`
2. 캐시 정리: `File > Invalidate Caches / Restart`
3. `Build > Clean Project` 후 `Build > Rebuild Project`

### 바코드 스캔이 작동하지 않는 경우
1. 카메라 권한 확인
2. 실제 기기에서 테스트 (에뮬레이터는 카메라 없음)
3. ZXing 라이브러리가 제대로 설치되었는지 확인

## 빠른 테스트

1. 백엔드 서버 실행 확인
2. Android Studio에서 앱 실행
3. 피킹리스트 로드 확인
4. 로케이션 선택 테스트
5. 바코드 스캔 테스트 (또는 테스트용 바코드)

