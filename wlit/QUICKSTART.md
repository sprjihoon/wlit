# 빠른 시작 가이드

## 사전 요구사항

- Python 3.8 이상
- Node.js 16 이상
- Android Studio (안드로이드 앱 개발용)

## 1. 백엔드 서버 실행

### Windows
```bash
cd backend
run.bat
```

### Linux/Mac
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

서버가 시작되면:
- API 문서: http://localhost:8000/docs
- API 서버: http://localhost:8000

## 2. 관리자 웹 실행

### Windows
```bash
cd admin-web
run.bat
```

### Linux/Mac
```bash
cd admin-web
npm install
npm run dev
```

브라우저에서 http://localhost:3000 접속

## 3. 안드로이드 앱 설정

1. Android Studio에서 `android-app` 폴더를 엽니다
2. `app/src/main/java/com/wmslite/app/api/ApiService.kt` 파일을 엽니다
3. `BASE_URL`을 실제 서버 주소로 변경합니다:
   ```kotlin
   private const val BASE_URL = "http://YOUR_SERVER_IP:8000/api/"
   ```
   예: `http://192.168.0.100:8000/api/`
4. 태블릿 디바이스를 연결하고 앱을 실행합니다

## 4. 사용 방법

### 관리자
1. 관리자 웹에 접속합니다
2. 엑셀 파일을 준비합니다 (형식은 `backend/EXCEL_FORMAT.md` 참조)
3. "업로드" 버튼을 클릭하여 주문을 등록합니다
4. 피킹리스트와 진행률을 확인합니다

### 작업자
1. 안드로이드 앱을 실행합니다
2. 피킹리스트에서 작업할 로케이션을 선택합니다
3. 해당 로케이션으로 이동합니다
4. "바코드 스캔" 버튼을 누르고 상품 바코드를 스캔합니다
5. 시스템이 다스존을 안내합니다 (예: DAS-03 (1/2))
6. 수량만큼 스캔을 반복합니다

## 문제 해결

### 백엔드 서버가 시작되지 않는 경우
- Python이 설치되어 있는지 확인: `python --version`
- 포트 8000이 사용 중인지 확인
- 가상환경이 제대로 활성화되었는지 확인

### 관리자 웹이 실행되지 않는 경우
- Node.js가 설치되어 있는지 확인: `node --version`
- 포트 3000이 사용 중인지 확인
- `npm install`이 완료되었는지 확인

### 안드로이드 앱이 서버에 연결되지 않는 경우
- 서버 주소가 올바른지 확인
- 서버가 실행 중인지 확인
- 태블릿과 서버가 같은 네트워크에 있는지 확인
- 방화벽 설정 확인

## 네트워크 설정

### 로컬 개발 환경
- 백엔드: `http://localhost:8000`
- 관리자 웹: `http://localhost:3000`
- 안드로이드 앱: `http://YOUR_PC_IP:8000` (같은 네트워크)

### PC의 IP 주소 확인 방법
- Windows: `ipconfig` 명령어 실행
- Linux/Mac: `ifconfig` 또는 `ip addr` 명령어 실행

