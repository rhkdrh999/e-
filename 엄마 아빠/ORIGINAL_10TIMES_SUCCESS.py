"""
================================================================================

dfaf 10회 이상 성공했던 그 당시의 코딩 (원본)
================================================================================
기준: test_ws_connection.py (2025-12-12 오전 6:46:05)
- 10회 이상 성공 검증된 원본 로직
- 토큰 실패 시 exit(1) (continue 없음)
- slotlife-eng-official 채널
- 단순하고 안정적인 구조
================================================================================
"""
import asyncio
import json
import websockets
import tls_client
import random

# 설정
CHANNEL_ID = 72572772  # slotlife-eng-official
CHANNEL_NAME = "slotlife-eng-official"
TARGET_BOTS = 100  # 100개 봇
CONNECTION_INTERVAL = 15  # 15초에 1개

class Original10TimesSuccess:
    def __init__(self):
        self.client_token = None
        self.active_connections = 0
        self.successful_connections = 0
    
    def load_client_token(self):
        """CLIENT_TOKEN 로드 (10회 이상 성공 검증된 원본 방식)"""
        with open("kick_token.json", "r") as f:
            data = json.load(f)
            self.client_token = data[0] if isinstance(data, list) else data
        print(f"✅ CLIENT_TOKEN 로드: {self.client_token[:20]}...")
    
    def get_viewer_token(self):
        """viewer_token 획득 (10회 이상 성공 검증된 원본 방식)"""
        session = tls_client.Session(
            client_identifier="chrome_131",
            random_tls_extension_order=True
        )
        session.headers.update({
            'Accept': 'application/json',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Referer': 'https://kick.com/',
            'Origin': 'https://kick.com',
        })
        
        # 먼저 kick.com 접속 (쿠키/세션 초기화) - 10회 이상 성공 검증된 원본 방식
        session.get("https://kick.com")
        
        # X-CLIENT-TOKEN 추가 후 토큰 요청
        session.headers["X-CLIENT-TOKEN"] = self.client_token
        resp = session.get("https://websockets.kick.com/viewer/v1/token")
        
        # 10회 이상 성공 검증된 원본 방식: 실패 시 exit (continue 없음)
        if resp.status_code != 200:
            print(f"   실패: {resp.text}")
            exit(1)
        
        viewer_token = resp.json().get("data", {}).get("token")
        return viewer_token
    
    async def connect_single_bot(self, bot_id: int, viewer_token: str):
        """
        단일 봇 연결 (10회 이상 성공 검증된 원본 로직)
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
                
                # 핸드셰이크 (10회 이상 성공 검증된 원본 방식)
                handshake = {
                    "type": "channel_handshake",
                    "data": {"message": {"channelId": CHANNEL_ID}}
                }
                await ws.send(json.dumps(handshake))
                
                # 핑/퐁 루프 (20분~1시간 유지) - 10회 이상 성공 검증된 원본 로직
                ping_count = 0
                max_pings = random.randint(80, 240)  # 20분~60분
                print(f"   🕐 봇 #{bot_id} 유지 시간: {max_pings * 15 // 60}분")
                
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
    
    async def run(self):
        """
        메인 실행 (10회 이상 성공 검증된 원본 로직)
        """
        print("=" * 60)
        print("🎯 10회 이상 성공했던 그 당시의 코딩 (원본)")
        print(f"   채널: {CHANNEL_NAME}")
        print(f"   목표: {TARGET_BOTS}개 봇")
        print(f"   간격: {CONNECTION_INTERVAL}초")
        print("=" * 60)
        
        # 1. 토큰 로드
        print("\n1️⃣ 토큰 준비...")
        self.load_client_token()
        
        # 2. 봇 1개씩 연결 (10회 이상 성공 검증된 원본 방식)
        print(f"\n2️⃣ 봇 {TARGET_BOTS}개 연결 시작...")
        print(f"   (각 봇 사이 {CONNECTION_INTERVAL}초 대기)\n")
        
        tasks = []
        for i in range(TARGET_BOTS):
            print(f"\n[봇 #{i+1}/{TARGET_BOTS}] 시작...")
            
            # viewer_token 획득 (실패 시 exit - 10회 이상 성공 검증된 원본 방식)
            print(f"   토큰 획득 중...")
            token = self.get_viewer_token()  # 실패 시 exit(1)
            print(f"   토큰: {token[:15]}...")
            
            # WebSocket 연결 (백그라운드)
            task = asyncio.create_task(self.connect_single_bot(i + 1, token))
            tasks.append(task)
            
            # 상태 출력
            print(f"\n   📊 현재 상태: 활성={self.active_connections}, 성공={self.successful_connections}")
            
            # 다음 봇까지 대기
            if i < TARGET_BOTS - 1:
                print(f"\n   ⏳ 다음 봇까지 {CONNECTION_INTERVAL}초 대기...")
                await asyncio.sleep(CONNECTION_INTERVAL)
        
        # 3. 결과 대기 (1시간 유지)
        print("\n\n3️⃣ 연결 유지 중... (1시간)")
        print("   (Ctrl+C로 중단 가능)\n")
        
        # 10초마다 상태 출력
        for i in range(360):  # 1시간 = 360 * 10초
            await asyncio.sleep(10)
            print(f"   [{i*10//60}분 경과] 활성: {self.active_connections}, 성공: {self.successful_connections}")
        
        # 4. 결과 출력
        print("\n" + "=" * 60)
        print("📊 최종 결과")
        print("=" * 60)
        print(f"   활성 연결: {self.active_connections}")
        print(f"   성공한 연결: {self.successful_connections}")
        print(f"   성공률: {self.successful_connections / TARGET_BOTS * 100:.1f}%")
        print("=" * 60)
        
        # 태스크 정리
        for task in tasks:
            task.cancel()

if __name__ == "__main__":
    bot = Original10TimesSuccess()
    asyncio.run(bot.run())


