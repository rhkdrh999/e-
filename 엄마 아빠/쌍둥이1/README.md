# AdamBankz/kick-viewbot

Python 스크립트로 Kick.com 시청자 수 증가

## 특징
- X-CLIENT-TOKEN 사용
- Heartbeats로 안정적 연결 유지
- 250 viewers 제한 (최적화 필요)
- Accountless 방식

## 설치
```bash
pip install -r requirements.txt
```

## 사용
```bash
python kick.py
```

## 설정
- `kick_token.json` 파일에 X-CLIENT-TOKEN 필요
- `CHANNEL_ID` 및 `CHANNEL_NAME` 수정 가능

