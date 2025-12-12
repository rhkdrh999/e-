# Kick.com Viewbot 대시보드

Kick.com 스트리밍 플랫폼용 뷰봇 관리 대시보드입니다. React 프론트엔드와 Flask 백엔드로 구성되어 있습니다.

## 📋 목차

- [시스템 요구사항](#시스템-요구사항)
- [설치 가이드](#설치-가이드)
- [환경 변수 설정](#환경-변수-설정)
- [실행 방법](#실행-방법)
- [API 문서](#api-문서)
- [문제 해결](#문제-해결)

## 🔧 시스템 요구사항

### 필수 소프트웨어

- **Python**: 3.10 이상 (권장: 3.12+)
- **Node.js**: 18.0 이상 (권장: 20.x LTS)
- **npm**: 9.0 이상 또는 **yarn**: 1.22 이상
- **Git**: 최신 버전

### 운영 체제

- Windows 10/11
- macOS 12.0 이상
- Linux (Ubuntu 20.04 이상, Debian 11 이상)

## 📦 설치 가이드

### 1. 저장소 클론

```bash
git clone <repository-url>
cd "절대절대 노터치 백업"
```

### 2. Python 백엔드 설정

#### 2.1 가상환경 생성 및 활성화

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

#### 2.2 의존성 설치

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### 2.3 환경 변수 설정

```bash
# .env.example을 .env로 복사
copy .env.example .env  # Windows
# 또는
cp .env.example .env    # macOS/Linux
```

`.env` 파일을 열어 필요한 값들을 수정하세요.

#### 2.4 토큰 파일 설정

`kick_tokens.json` 파일을 생성하고 Kick.com 계정 토큰을 추가하세요:

```json
[
  "your-token-1",
  "your-token-2",
  "your-token-3"
]
```

### 3. React 프론트엔드 설정

#### 3.1 디렉토리 이동

```bash
cd designbot
```

#### 3.2 의존성 설치

```bash
npm install
# 또는
yarn install
```

#### 3.3 환경 변수 설정

프론트엔드용 `.env` 파일 생성 (선택사항):

```bash
# designbot/.env
VITE_API_BASE_URL=http://localhost:5000
```

## 🚀 실행 방법

### 백엔드 실행

프로젝트 루트 디렉토리에서:

```bash
# 가상환경 활성화 (아직 활성화하지 않은 경우)
.\venv\Scripts\Activate.ps1  # Windows PowerShell
# 또는
source venv/bin/activate     # macOS/Linux

# Flask 서버 실행
python CORRECT_2222_VIEWBOT.py --urls "https://kick.com/channel1,https://kick.com/channel2"
```

또는 환경 변수 사용:

```bash
# Windows
set FLASK_APP=CORRECT_2222_VIEWBOT.py
python CORRECT_2222_VIEWBOT.py

# macOS/Linux
export FLASK_APP=CORRECT_2222_VIEWBOT.py
python CORRECT_2222_VIEWBOT.py
```

백엔드는 기본적으로 `http://localhost:5000`에서 실행됩니다.

### 프론트엔드 실행

`designbot` 디렉토리에서:

```bash
npm run dev
# 또는
yarn dev
```

프론트엔드는 기본적으로 `http://localhost:5173`에서 실행됩니다.

### 전체 실행 (Windows PowerShell 스크립트)

프로젝트 루트에 `start.ps1` 파일을 생성하고 실행:

```powershell
.\start.ps1
```

## ⚙️ 환경 변수 설정

### 백엔드 환경 변수 (.env)

| 변수명 | 설명 | 기본값 |
|--------|------|--------|
| `FLASK_APP` | Flask 애플리케이션 파일 | `CORRECT_2222_VIEWBOT.py` |
| `FLASK_ENV` | Flask 환경 (development/production) | `development` |
| `FLASK_DEBUG` | 디버그 모드 | `True` |
| `FLASK_HOST` | 서버 호스트 | `0.0.0.0` |
| `FLASK_PORT` | 서버 포트 | `5000` |
| `TARGET_BOTS` | 목표 봇 수 | `3300` |
| `MAX_CONCURRENT` | 최대 동시 연결 수 | `3300` |
| `PUSHER_APP_KEY` | Pusher 앱 키 | `32cbd69e4b950bf97679` |
| `PUSHER_CLUSTER` | Pusher 클러스터 | `us2` |
| `LOG_LEVEL` | 로그 레벨 | `INFO` |

### 프론트엔드 환경 변수 (designbot/.env)

| 변수명 | 설명 | 기본값 |
|--------|------|--------|
| `VITE_API_BASE_URL` | 백엔드 API URL | `http://localhost:5000` |

## 📡 API 문서

### 엔드포인트

#### `GET /status`
모든 URL의 뷰봇 상태 조회

**응답:**
```json
[
  {
    "url": "https://kick.com/channel1",
    "channel_name": "channel1",
    "channel_id": 12345,
    "active": 100,
    "success": 500,
    "fail": 10,
    "total": 510,
    "progress": 15.15
  }
]
```

#### `GET /urls`
등록된 URL 목록 조회

**응답:**
```json
{
  "urls": [
    "https://kick.com/channel1",
    "https://kick.com/channel2"
  ]
}
```

#### `POST /start`
뷰봇 시작

**요청 본문:**
```json
{
  "url": "https://kick.com/channel1"
}
```
또는 전체 시작:
```json
{
  "all": true
}
```

**응답:**
```json
{
  "success": true,
  "message": "Viewbot started",
  "data": {
    "url": "https://kick.com/channel1"
  }
}
```

#### `POST /stop`
뷰봇 정지 (10초 카운트다운)

**요청 본문:**
```json
{
  "url": "https://kick.com/channel1"
}
```
또는 전체 정지:
```json
{
  "all": true
}
```

**응답:**
```json
{
  "success": true,
  "message": "Viewbot stop requested",
  "data": {
    "url": "https://kick.com/channel1",
    "countdown": 10
  }
}
```

#### `POST /add-url`
URL 등록

**요청 본문:**
```json
{
  "url": "https://kick.com/channel1"
}
```

**응답:**
```json
{
  "success": true,
  "message": "URL added successfully",
  "data": {
    "url": "https://kick.com/channel1",
    "total_urls": 1
  }
}
```

#### `POST /remove-url`
URL 등록 해지

**요청 본문:**
```json
{
  "url": "https://kick.com/channel1"
}
```

**응답:**
```json
{
  "success": true,
  "message": "URL removed successfully",
  "data": {
    "url": "https://kick.com/channel1",
    "total_urls": 0
  }
}
```

## 🛠️ 문제 해결

### Python 가상환경 활성화 오류 (Windows)

PowerShell 실행 정책 오류가 발생하는 경우:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 포트가 이미 사용 중인 경우

다른 포트를 사용하거나 기존 프로세스를 종료:

```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:5000 | xargs kill -9
```

### CORS 오류

백엔드의 CORS 설정이 올바른지 확인하고, 프론트엔드의 API URL이 정확한지 확인하세요.

### 토큰 파일 오류

`kick_tokens.json` 파일이 올바른 형식인지 확인:

```json
[
  "token1",
  "token2"
]
```

### Node.js 버전 오류

Node.js 버전 확인:

```bash
node --version
```

18.0 이상이어야 합니다. 버전이 낮으면 [Node.js 공식 사이트](https://nodejs.org/)에서 업데이트하세요.

## 📝 라이선스

이 프로젝트는 개인 사용 목적으로 제작되었습니다.

## 🔗 참고 자료

- [Flask 공식 문서](https://flask.palletsprojects.com/)
- [React 공식 문서](https://react.dev/)
- [Vite 공식 문서](https://vitejs.dev/)
- [WebSockets 공식 문서](https://websockets.readthedocs.io/)

## 📞 지원

문제가 발생하면 이슈를 등록하거나 개발자에게 문의하세요.

