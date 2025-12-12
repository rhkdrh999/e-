"""
blazejszhxk/kick-viewbot (2025-09-19)
- PoC 스크립트
- websockets.kick.com/viewer/v1/connect 방식
- Viewer 토큰 획득: https://websockets.kick.com/viewer/v1/token
- X-CLIENT-TOKEN 헤더 필요
- Channel Handshake: {"type": "channel_handshake", "data": {"message": {"channelId": CHANNEL_ID}}}
"""
import asyncio
import json
import websockets
import requests
import random
import re

# 설정
CHANNEL_URL = "https://kick.com/ai684"
CHANNEL_ID = 0  # 런타임에 조회
CHANNEL_NAME = "ai684"
TARGET_BOTS = 250
X_CLIENT_TOKEN = None  # kick_token.json에서 로드

def load_client_token():
    """X-CLIENT-TOKEN 로드"""
    global X_CLIENT_TOKEN
    try:
        with open("kick_token.json", "r") as f:
            data = json.load(f)
            X_CLIENT_TOKEN = data[0] if isinstance(data, list) else data
        print(f"✅ X-CLIENT-TOKEN 로드: {X_CLIENT_TOKEN[:20]}...")
    except Exception as e:
        print(f"❌ 토큰 로드 실패: {e}")
        exit(1)

def get_channel_info():
    """URL에서 채널 정보 조회"""
    global CHANNEL_ID, CHANNEL_NAME
    m = re.search(r"kick.com/([\w\d_\-]+)", CHANNEL_URL)
    channel_name = m.group(1) if m else "unknown"
    channel_id = 0
    try:
        resp = requests.get(f"https://kick.com/api/v2/channels/{channel_name}", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            channel_id = data.get("id", 0)
            print(f"✅ 채널 정보 조회: {channel_name} (ID: {channel_id})")
        else:
            print(f"⚠️ 채널 ID 조회 실패: 상태 코드 {resp.status_code}")
    except Exception as e:
        print(f"⚠️ 채널 ID 조회 오류: {e}")
    CHANNEL_NAME = channel_name
    CHANNEL_ID = channel_id
    return channel_name, channel_id

def get_viewer_token():
    """Viewer 토큰 획득"""
    headers = {
        'Accept': 'application/json',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Origin': 'https://kick.com',
        'Referer': 'https://kick.com/',
        'X-CLIENT-TOKEN': X_CLIENT_TOKEN
    }
    
    resp = requests.get("https://websockets.kick.com/viewer/v1/token", headers=headers)
    
    if resp.status_code != 200:
        print(f"❌ 토큰 획득 실패: {resp.text}")
        return None
    
    viewer_token = resp.json().get("data", {}).get("token")
    return viewer_token

async def connect_bot(bot_id: int):
    """단일 봇 연결 (PoC)"""
    # Viewer 토큰 획득
    viewer_token = get_viewer_token()
    if not viewer_token:
        print(f"   ❌ 봇 #{bot_id} 토큰 획득 실패")
        return
    
    ws_url = f"wss://websockets.kick.com/viewer/v1/connect?token={viewer_token}"
    
    try:
        async with websockets.connect(
            ws_url,
            ping_interval=None,
            additional_headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0.0.0',
                'Origin': 'https://kick.com',
            }
        ) as ws:
            print(f"   ✅ 봇 #{bot_id} 연결 성공!")
            
            # Channel Handshake
            handshake = {
                "type": "channel_handshake",
                "data": {"message": {"channelId": CHANNEL_ID}}
            }
            await ws.send(json.dumps(handshake))
            print(f"   🤝 봇 #{bot_id} handshake 전송")
            
            # Ping/Pong 루프 (최대 4시간)
            ping_count = 0
            max_pings = random.randint(80, 240)  # 20분~60분
            
            while ping_count < max_pings:
                await ws.send(json.dumps({"type": "ping"}))
                ping_count += 1
                
                try:
                    response = await asyncio.wait_for(ws.recv(), timeout=20)
                    # pong 받음
                except asyncio.TimeoutError:
                    break
                
                await asyncio.sleep(15)  # 15초 간격
            
            print(f"   📤 봇 #{bot_id} 연결 종료")
            
    except Exception as e:
        print(f"   ❌ 봇 #{bot_id} 연결 실패: {e}")

async def main():
    """메인 실행 (PoC)"""
    print("=" * 60)
    print("🎯 blazejszhxk/kick-viewbot")
    print(f"   URL: {CHANNEL_URL}")
    print(f"   목표: {TARGET_BOTS}개 봇")
    print("=" * 60)
    
    # 채널 정보 조회
    print("\n1️⃣ 채널 정보 조회...")
    get_channel_info()
    
    # 토큰 로드
    print("\n2️⃣ X-CLIENT-TOKEN 로드...")
    load_client_token()
    
    # 봇 연결
    print(f"\n3️⃣ 봇 {TARGET_BOTS}개 연결 시작...\n")
    
    tasks = []
    for i in range(TARGET_BOTS):
        task = asyncio.create_task(connect_bot(i + 1))
        tasks.append(task)
        await asyncio.sleep(1)  # 1초 간격
    
    # 대기
    print("\n4️⃣ 연결 유지 중... (Ctrl+C로 중단)")
    await asyncio.gather(*tasks)
    
    print("\n✅ PoC 완료!")

if __name__ == "__main__":
    asyncio.run(main())

