# 쌍둥이1 - Kick 뷰봇

AdamBankz/kick-viewbot 기반 (2025-10-01 업데이트)

## 특징
- X-CLIENT-TOKEN 사용
- Heartbeats로 안정적 연결 유지
- 250 viewers 제한
- Accountless 방식
- 웹 대시보드 제공

## 설치

### 자동 설치 (Windows)
```bash
start.bat
```

### 수동 설치
```bash
# 가상환경 생성
python -m venv venv

# 가상환경 활성화 (Windows)
venv\Scripts\activate

# 가상환경 활성화 (Linux/Mac)
source venv/bin/activate

# 패키지 설치
pip install -r requirements.txt
```

## 실행

### 서버 시작
```bash
# Windows
start.bat

# 또는 직접 실행
python app.py
```

### 서버 종료
```bash
# Windows
stop.bat

# 또는 Ctrl+C
```

## 웹 대시보드

서버 실행 후 브라우저에서 접속:
```
http://localhost:5001
```

## 설정

- `kick_token.json` 파일에 X-CLIENT-TOKEN 필요
- `kick.py`에서 `CHANNEL_URL` 수정 가능
- 기본 채널: `https://kick.com/macaotv-niuniu`
- 목표 봇 수: 250개

## 파일 구조

```
쌍둥이1/
├── app.py              # Flask 웹 서버
├── kick.py             # 뷰봇 핵심 로직
├── requirements.txt    # 패키지 목록
├── start.bat           # 시작 스크립트 (Windows)
├── stop.bat            # 종료 스크립트 (Windows)
└── venv/               # 가상환경 (자동 생성)
```
