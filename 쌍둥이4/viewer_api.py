"""
websockets.kick.com/viewer/v1/connect 방식
- Viewer 토큰 획득: https://websockets.kick.com/viewer/v1/token
- X-CLIENT-TOKEN 헤더 필요
- Channel Handshake: {"type": "channel_handshake", "data": {"message": {"channelId": CHANNEL_ID}}}
"""
import asyncio
import json
import websockets
import tls_client
import random
import time
import requests
import re

# 설정
CHANNEL_URL = "https://kick.com/xp119"
CHANNEL_ID = 0  # 런타임에 조회
CHANNEL_NAME = "xp119"
TARGET_BOTS = 250

class ViewerAPI:
    def __init__(self):
        self.client_token = None
        self.active_connections = 0
        self.successful_connections = 0
    
    def load_client_token(self):
        """X-CLIENT-TOKEN 로드"""
        try:
            with open("kick_token.json", "r") as f:
                data = json.load(f)
                self.client_token = data[0] if isinstance(data, list) else data
            print(f"✅ X-CLIENT-TOKEN 로드: {self.client_token[:20]}...")
        except Exception as e:
            print(f"❌ 토큰 로드 실패: {e}")
            exit(1)
    
    def get_channel_info(self):
        """URL에서 채널 정보 조회"""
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
        self.channel_name = channel_name
        self.channel_id = channel_id
        return channel_name, channel_id
    
    def get_viewer_token(self):
        """
        Viewer 토큰 획득: https://websockets.kick.com/viewer/v1/token
        X-CLIENT-TOKEN 헤더 필요
        """
        session = tls_client.Session(
            client_identifier="chrome_131",
            random_tls_extension_order=True
        )
        session.headers.update({
            'Accept': 'application/json',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Referer': 'https://kick.com/',
            'Origin': 'https://kick.com',
        })
        
        # kick.com 접속으로 세션 초기화
        session.get("https://kick.com")
        
        # X-CLIENT-TOKEN 추가 후 토큰 요청
        session.headers["X-CLIENT-TOKEN"] = self.client_token
        resp = session.get("https://websockets.kick.com/viewer/v1/token")
        
        if resp.status_code != 200:
            print(f"❌ 토큰 획득 실패: {resp.text}")
            return None
        
        viewer_token = resp.json().get("data", {}).get("token")
        return viewer_token
    
    async def connect_single_bot(self, bot_id: int, viewer_token: str):
        """
        Viewer WebSocket 연결: wss://websockets.kick.com/viewer/v1/connect?token={viewer_token}
        Channel Handshake: {"type": "channel_handshake", "data": {"message": {"channelId": CHANNEL_ID}}}
        """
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
                self.active_connections += 1
                self.successful_connections += 1
                print(f"   ✅ 봇 #{bot_id} 연결 성공! (활성: {self.active_connections})")
                
                # Channel Handshake 전송
                handshake = {
                    "type": "channel_handshake",
                    "data": {"message": {"channelId": self.channel_id}}
                }
                await ws.send(json.dumps(handshake))
                print(f"   🤝 봇 #{bot_id} handshake 전송")
                
                # Ping/Pong 루프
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
                
                self.active_connections -= 1
                print(f"   📤 봇 #{bot_id} 연결 종료 (활성: {self.active_connections})")
                
        except Exception as e:
            print(f"   ❌ 봇 #{bot_id} 연결 실패: {e}")
            self.active_connections -= 1
    
    async def run(self):
        """메인 실행"""
        print("=" * 60)
        print("🎯 websockets.kick.com/viewer/v1/connect 방식")
        print(f"   URL: {CHANNEL_URL}")
        print(f"   목표: {TARGET_BOTS}개 봇")
        print("=" * 60)
        
        # 채널 정보 조회
        print("\n1️⃣ 채널 정보 조회...")
        self.get_channel_info()
        
        # 토큰 로드
        print("\n2️⃣ X-CLIENT-TOKEN 로드...")
        self.load_client_token()
        
        # 봇 연결
        print(f"\n3️⃣ 봇 {TARGET_BOTS}개 연결 시작...\n")
        
        tasks = []
        for i in range(TARGET_BOTS):
            print(f"\n[봇 #{i+1}/{TARGET_BOTS}] 시작...")
            
            # Viewer 토큰 획득
            viewer_token = self.get_viewer_token()
            if not viewer_token:
                print(f"   ⚠️ 봇 #{i+1} 토큰 획득 실패, 건너뜀")
                continue
            
            # WebSocket 연결
            task = asyncio.create_task(self.connect_single_bot(i + 1, viewer_token))
            tasks.append(task)
            
            # 간격 대기
            if i < TARGET_BOTS - 1:
                await asyncio.sleep(random.uniform(1, 3))
        
        # 연결 유지
        print("\n\n4️⃣ 연결 유지 중... (Ctrl+C로 중단)")
        try:
            await asyncio.gather(*tasks)
        except KeyboardInterrupt:
            print("\n\n⚠️ 사용자 중단")
        
        # 결과 출력
        print("\n" + "=" * 60)
        print("📊 최종 결과")
        print("=" * 60)
        print(f"   활성 연결: {self.active_connections}")
        print(f"   성공한 연결: {self.successful_connections}")
        print(f"   성공률: {self.successful_connections / TARGET_BOTS * 100:.1f}%")
        print("=" * 60)

if __name__ == "__main__":
    bot = ViewerAPI()
    asyncio.run(bot.run())

