# websockets.kick.com/viewer/v1/connect 방식

Viewer API를 사용한 Kick.com 시청자 봇

## 특징
- Viewer 토큰 획득: https://websockets.kick.com/viewer/v1/token
- X-CLIENT-TOKEN 헤더 필요
- Viewer WebSocket 연결: wss://websockets.kick.com/viewer/v1/connect?token={viewer_token}
- Channel Handshake: {"type": "channel_handshake", "data": {"message": {"channelId": CHANNEL_ID}}}

## 설치
```bash
pip install -r requirements.txt
```

## 사용
```bash
python viewer_api.py
```

## 설정
- `kick_token.json` 파일에 X-CLIENT-TOKEN 필요
- `CHANNEL_ID` 및 `CHANNEL_NAME` 수정 가능

