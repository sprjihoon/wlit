# 안드로이드 앱 실행 가이드

## 실행 전 확인 사항

### 1. 백엔드 서버 실행 확인
- 백엔드 서버가 실행 중인지 확인하세요 (`backend/run.bat`)
- 서버 주소: `http://localhost:8000` (로컬) 또는 `http://YOUR_IP:8000` (네트워크)

### 2. API 서버 주소 설정
`app/src/main/java/com/wmslite/app/api/ApiService.kt` 파일에서 서버 주소를 확인/수정하세요:

```kotlin
// 실제 디바이스 사용 시: PC의 IP 주소
private const val BASE_URL = "http://192.168.1.11:8000/api/"

// 에뮬레이터 사용 시: 로컬호스트
// private const val BASE_URL = "http://10.0.2.2:8000/api/"
```

**PC의 IP 주소 확인 방법:**
- Windows: `ipconfig` 명령어 실행 → IPv4 주소 확인
- Mac/Linux: `ifconfig` 또는 `ip addr` 명령어 실행

### 3. 네트워크 연결 확인
- **실제 디바이스**: PC와 안드로이드 디바이스가 같은 Wi-Fi 네트워크에 연결되어 있어야 합니다
- **에뮬레이터**: 네트워크 설정 불필요 (10.0.2.2 사용)

## Android Studio에서 실행

### 방법 1: 실제 디바이스 (권장)
1. Android Studio에서 프로젝트 열기 (`android-app` 폴더)
2. USB로 안드로이드 태블릿 연결
3. 디바이스에서 USB 디버깅 활성화
4. 상단 툴바에서 디바이스 선택
5. 실행 버튼(▶) 클릭

### 방법 2: 에뮬레이터
1. Android Studio에서 프로젝트 열기
2. AVD Manager에서 태블릿 에뮬레이터 생성 (Android 7.0 이상)
3. 에뮬레이터 실행
4. 실행 버튼(▶) 클릭

## 실행 후 확인

1. **앱 실행 확인**
   - 앱이 정상적으로 실행되는지 확인
   - 회차 정보가 로드되는지 확인

2. **서버 연결 확인**
   - "회차 로드 실패" 또는 "서버에 연결할 수 없습니다" 오류가 발생하면:
     - 백엔드 서버가 실행 중인지 확인
     - `ApiService.kt`의 `BASE_URL`이 올바른지 확인
     - PC와 디바이스가 같은 네트워크에 있는지 확인

3. **바코드 스캔 테스트**
   - 피킹리스트에서 로케이션 선택
   - "바코드 스캔" 버튼 클릭
   - 카메라 권한 요청 시 허용
   - 바코드 스캔 테스트

## 문제 해결

### 서버 연결 오류
```
서버에 연결할 수 없습니다. 서버 주소를 확인하세요.
```
**해결 방법:**
1. 백엔드 서버 실행 확인: `backend/run.bat`
2. PC의 IP 주소 확인: `ipconfig` (Windows)
3. `ApiService.kt`의 `BASE_URL` 수정
4. PC 방화벽에서 포트 8000 허용 확인

### 카메라 권한 오류
**해결 방법:**
- AndroidManifest.xml에 카메라 권한이 이미 설정되어 있습니다
- 앱 설정에서 카메라 권한을 수동으로 허용할 수 있습니다

### 빌드 오류
**해결 방법:**
1. Android Studio에서 "Sync Project with Gradle Files" 실행
2. "Invalidate Caches / Restart" 실행
3. Gradle 버전 확인 (8.1.2 이상)

## 빠른 실행 체크리스트

- [ ] 백엔드 서버 실행 (`backend/run.bat`)
- [ ] PC의 IP 주소 확인
- [ ] `ApiService.kt`의 `BASE_URL` 설정 확인
- [ ] 안드로이드 디바이스/에뮬레이터 연결
- [ ] Android Studio에서 실행 버튼 클릭

## 추가 정보

- 앱은 가로 모드(landscape)로 고정되어 있습니다
- 최소 Android 7.0 (API 24) 이상 필요
- 인터넷 권한과 카메라 권한이 필요합니다

