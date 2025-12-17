# 안드로이드 앱 실행 가이드

## 사전 요구사항

1. **Android Studio** 설치
   - [Android Studio 다운로드](https://developer.android.com/studio)
   - 최소 버전: Android Studio Hedgehog 이상

2. **JDK** 설치
   - JDK 8 이상 필요
   - Android Studio에 포함되어 있음

3. **안드로이드 기기 또는 에뮬레이터**
   - 실제 기기: USB 디버깅 활성화
   - 에뮬레이터: Android Studio에서 생성

## 실행 방법

### 방법 1: Android Studio에서 실행 (권장)

1. **Android Studio 실행**
   ```
   File > Open > android-app 폴더 선택
   ```

2. **프로젝트 동기화**
   - Gradle 동기화 자동 실행
   - 완료될 때까지 대기

3. **서버 주소 설정**
   - `app/src/main/java/com/wmslite/app/api/ApiService.kt` 파일 열기
   - `BASE_URL`을 실제 서버 주소로 변경:
   ```kotlin
   private const val BASE_URL = "http://YOUR_SERVER_IP:8000/api/"
   ```
   - 예: `http://192.168.0.100:8000/api/` (로컬 네트워크)
   - 예: `http://10.0.2.2:8000/api/` (에뮬레이터에서 로컬호스트)

4. **기기 선택**
   - 상단 툴바에서 기기 선택
   - 실제 기기 또는 에뮬레이터 선택

5. **앱 실행**
   - Run 버튼 클릭 (▶️) 또는 `Shift + F10`
   - 또는 `Run > Run 'app'`

### 방법 2: 명령줄에서 실행

1. **Gradle Wrapper 생성** (처음 한 번만)
   ```bash
   cd android-app
   gradle wrapper
   ```

2. **앱 빌드**
   ```bash
   gradlew.bat assembleDebug
   ```

3. **기기에 설치**
   ```bash
   gradlew.bat installDebug
   ```

4. **앱 실행**
   ```bash
   adb shell am start -n com.wmslite.app/.MainActivity
   ```

## 서버 주소 설정

### 로컬 네트워크 (실제 기기)
```kotlin
private const val BASE_URL = "http://192.168.0.100:8000/api/"
```
- PC의 로컬 IP 주소 확인: `ipconfig` (Windows)
- 백엔드 서버가 실행 중이어야 함

### 에뮬레이터에서 로컬호스트
```kotlin
private const val BASE_URL = "http://10.0.2.2:8000/api/"
```
- `10.0.2.2`는 에뮬레이터의 호스트 머신을 가리킴

### 원격 서버
```kotlin
private const val BASE_URL = "http://your-server.com/api/"
```

## 네트워크 권한 확인

`AndroidManifest.xml`에 다음 권한이 있는지 확인:
```xml
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.CAMERA" />
```

HTTP 통신을 위해 `usesCleartextTraffic="true"` 설정 확인

## 문제 해결

### 1. 네트워크 연결 오류
- 서버가 실행 중인지 확인
- 방화벽 설정 확인
- 같은 네트워크에 연결되어 있는지 확인

### 2. 빌드 오류
- Gradle 동기화: `File > Sync Project with Gradle Files`
- 캐시 정리: `File > Invalidate Caches / Restart`

### 3. 바코드 스캔이 작동하지 않음
- 카메라 권한 확인
- 실제 기기에서 테스트 (에뮬레이터는 카메라 없음)

### 4. 앱이 크래시됨
- Logcat에서 오류 확인: `View > Tool Windows > Logcat`
- 서버 연결 확인
- API 응답 형식 확인

## 테스트

1. **회차 로드 확인**
   - 앱 실행 시 자동으로 활성 회차 로드
   - 피킹리스트 표시 확인

2. **로케이션 선택**
   - 피킹리스트 항목 클릭
   - 현재 로케이션 업데이트 확인

3. **바코드 스캔**
   - "바코드 스캔" 버튼 클릭
   - 바코드 스캔 (또는 테스트용 바코드)
   - 다스존 안내 메시지 확인

4. **완료 확인**
   - 모든 항목 스캔 후 완료 메시지 확인

## 다음 단계

- 실제 바코드 스캐너 테스트
- 여러 작업자 동시 작업 테스트
- 네트워크 오류 처리 테스트

