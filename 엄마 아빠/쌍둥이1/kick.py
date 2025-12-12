"""
AdamBankz/kick-viewbot (2025-10-01 업데이트)
- X-CLIENT-TOKEN 사용
- Heartbeats로 안정적 연결 유지
- 250 viewers 제한 (최적화 필요)
- Accountless 방식
"""
import asyncio
import json
import websockets
import tls_client
import random
import time

# 설정
CHANNEL_ID = 72572772  # 기본 채널 ID
CHANNEL_NAME = "slotlife-eng-official"
TARGET_BOTS = 250  # 최대 250개 제한
HEARTBEAT_INTERVAL = 30  # 30초마다 heartbeat

class KickViewbot:
    def __init__(self):
        self.client_token = None
        self.active_connections = 0
        self.successful_connections = 0
        self.heartbeat_tasks = []
    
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
    
    def get_viewer_token(self):
        """Viewer 토큰 획득 (X-CLIENT-TOKEN 사용)"""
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
            'X-CLIENT-TOKEN': self.client_token
        })
        
        # kick.com 접속으로 세션 초기화
        session.get("https://kick.com")
        
        # Viewer 토큰 요청
        resp = session.get("https://websockets.kick.com/viewer/v1/token")
        
        if resp.status_code != 200:
            print(f"❌ 토큰 획득 실패: {resp.text}")
            return None
        
        viewer_token = resp.json().get("data", {}).get("token")
        return viewer_token
    
    async def send_heartbeat(self, ws, bot_id):
        """Heartbeat 전송 (안정적 연결 유지)"""
        while True:
            try:
                await asyncio.sleep(HEARTBEAT_INTERVAL)
                await ws.send(json.dumps({"type": "ping"}))
                print(f"   💓 봇 #{bot_id} heartbeat 전송")
            except Exception as e:
                print(f"   ❌ 봇 #{bot_id} heartbeat 실패: {e}")
                break
    
    async def connect_single_bot(self, bot_id: int, viewer_token: str):
        """단일 봇 연결 (Accountless 방식)"""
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
                
                # Channel Handshake
                handshake = {
                    "type": "channel_handshake",
                    "data": {"message": {"channelId": CHANNEL_ID}}
                }
                await ws.send(json.dumps(handshake))
                print(f"   🤝 봇 #{bot_id} handshake 전송")
                
                # Heartbeat 태스크 시작
                heartbeat_task = asyncio.create_task(self.send_heartbeat(ws, bot_id))
                self.heartbeat_tasks.append(heartbeat_task)
                
                # 연결 유지 (최대 4시간)
                max_duration = 4 * 3600  # 4시간
                start_time = time.time()
                
                while time.time() - start_time < max_duration:
                    try:
                        response = await asyncio.wait_for(ws.recv(), timeout=60)
                        # pong 또는 기타 메시지 처리
                    except asyncio.TimeoutError:
                        continue
                    except Exception as e:
                        print(f"   ❌ 봇 #{bot_id} 수신 오류: {e}")
                        break
                
                # Heartbeat 태스크 종료
                heartbeat_task.cancel()
                self.active_connections -= 1
                print(f"   📤 봇 #{bot_id} 연결 종료 (활성: {self.active_connections})")
                
        except Exception as e:
            print(f"   ❌ 봇 #{bot_id} 연결 실패: {e}")
            self.active_connections -= 1
    
    async def run(self):
        """메인 실행"""
        print("=" * 60)
        print("🎯 AdamBankz/kick-viewbot (2025-10-01)")
        print(f"   채널: {CHANNEL_NAME} (ID: {CHANNEL_ID})")
        print(f"   목표: {TARGET_BOTS}개 봇 (최대 제한)")
        print(f"   Heartbeat: {HEARTBEAT_INTERVAL}초 간격")
        print("=" * 60)
        
        # 토큰 로드
        print("\n1️⃣ X-CLIENT-TOKEN 로드...")
        self.load_client_token()
        
        # 봇 연결
        print(f"\n2️⃣ 봇 {TARGET_BOTS}개 연결 시작...\n")
        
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
            
            # 간격 대기 (1-3초)
            if i < TARGET_BOTS - 1:
                await asyncio.sleep(random.uniform(1, 3))
        
        # 연결 유지
        print("\n\n3️⃣ 연결 유지 중... (Ctrl+C로 중단)")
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
    bot = KickViewbot()
    asyncio.run(bot.run())

