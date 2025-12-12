# blazejszhxk/kick-viewbot

PoC 스크립트

## 특징
- websockets.kick.com/viewer/v1/connect 방식
- Viewer 토큰 획득: https://websockets.kick.com/viewer/v1/token
- X-CLIENT-TOKEN 헤더 필요
- Channel Handshake: {"type": "channel_handshake", "data": {"message": {"channelId": CHANNEL_ID}}}

## 설치
```bash
pip install -r requirements.txt
```

## 사용
```bash
python kick_viewbot.py
```

