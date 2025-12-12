from flask import Flask, request, jsonify
from flask_cors import CORS
import threading as th

# ===================== Flask REST API (웹 대시보드 백엔드) =====================
app = Flask(__name__)
# CORS 설정 (Flask 공식 문서 권장 방식)
CORS(app, resources={
    r"/api/*": {"origins": "*"},
    r"/*": {"origins": "*"}
})
controller = None  # 전역 컨트롤러 참조

@app.route('/status', methods=['GET'])
def api_status():
    """모든 URL의 뷰봇 상태 조회"""
    try:
        if controller is None:
            return jsonify({'error': 'Controller not running', 'data': []}), 500
        
        result = []
        for url, manager in controller.managers.items():
            result.append({
                'url': url,
                'channel_name': getattr(manager, 'CHANNEL_NAME', 'unknown'),
                'channel_id': getattr(manager, 'CHANNEL_ID', 0),
                'active': manager.active_connections,
                'success': manager.total_started,
                'fail': manager.total_failed,
                'total': manager.total_started + manager.total_failed,
                'progress': (manager.total_started / TARGET_BOTS * 100) if TARGET_BOTS else 0
            })
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Status API error: {e}", exc_info=True)
        return jsonify({'error': str(e), 'data': []}), 500

@app.route('/start', methods=['POST'])
def api_start():
    """뷰봇 시작 (개별 또는 전체)"""
    try:
        if controller is None:
            return jsonify({'error': 'Controller not running'}), 500
        
        if not request.is_json:
            return jsonify({'error': 'Content-Type must be application/json'}), 400
        
        data = request.json or {}
        url = data.get('url')
        all_flag = data.get('all', False)
        
        if all_flag:
            # 전체 시작
            controller.start_all()
            return jsonify({'success': True, 'message': 'All viewbots started', 'data': {'type': 'all'}}), 200
        elif url:
            # 개별 시작
            if url not in controller.url_list:
                return jsonify({'error': 'URL not registered', 'url': url}), 400
            controller.start(url)
            return jsonify({'success': True, 'message': 'Viewbot started', 'data': {'url': url}}), 200
        else:
            return jsonify({'error': 'Invalid request: url or all parameter required'}), 400
    except Exception as e:
        logger.error(f"Start API error: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500

@app.route('/stop', methods=['POST'])
def api_stop():
    """뷰봇 정지 (개별 또는 전체, 10초 카운트다운)"""
    try:
        if controller is None:
            return jsonify({'error': 'Controller not running'}), 500
        
        if not request.is_json:
            return jsonify({'error': 'Content-Type must be application/json'}), 400
        
        data = request.json or {}
        url = data.get('url')
        all_flag = data.get('all', False)
        
        if all_flag:
            # 전체 정지 (10초 카운트다운)
            controller.stop_all()
            return jsonify({
                'success': True,
                'message': 'All viewbots stop requested',
                'data': {'type': 'all', 'countdown': 10}
            }), 200
        elif url:
            # 개별 정지 (10초 카운트다운)
            if url not in controller.url_list:
                return jsonify({'error': 'URL not registered', 'url': url}), 400
            controller.stop_sync(url)
            return jsonify({
                'success': True,
                'message': 'Viewbot stop requested',
                'data': {'url': url, 'countdown': 10}
            }), 200
        else:
            return jsonify({'error': 'Invalid request: url or all parameter required'}), 400
    except Exception as e:
        logger.error(f"Stop API error: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500

@app.route('/urls', methods=['GET'])
def api_urls():
    """등록된 URL 목록 조회"""
    try:
        if controller is None:
            return jsonify({'urls': []}), 200
        return jsonify({'urls': controller.url_list}), 200
    except Exception as e:
        logger.error(f"URLs API error: {e}", exc_info=True)
        return jsonify({'error': str(e), 'urls': []}), 500

@app.route('/add-url', methods=['POST'])
def api_add_url():
    """URL 등록"""
    try:
        if controller is None:
            return jsonify({'error': 'Controller not running'}), 500
        
        if not request.is_json:
            return jsonify({'error': 'Content-Type must be application/json'}), 400
        
        data = request.json or {}
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        # URL 형식 검증 (정규식 사용)
        import re
        url_pattern = re.compile(r'https?://(?:www\.)?kick\.com/[\w\d_\-]+/?')
        if not url_pattern.match(url):
            return jsonify({'error': 'Invalid Kick.com URL format. Expected: https://kick.com/channelname'}), 400
        
        # 중복 확인
        if url in controller.url_list:
            return jsonify({'error': 'URL already registered', 'url': url}), 409
        
        # 최대 30개 제한
        if len(controller.url_list) >= 30:
            return jsonify({'error': 'Maximum 30 URLs allowed'}), 400
        
        # URL 추가
        controller.add_url(url)
        return jsonify({
            'success': True,
            'message': 'URL added successfully',
            'data': {'url': url, 'total_urls': len(controller.url_list)}
        }), 201
    except Exception as e:
        logger.error(f"Add URL API error: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500

@app.route('/remove-url', methods=['POST'])
def api_remove_url():
    """URL 등록 해지"""
    try:
        if controller is None:
            return jsonify({'error': 'Controller not running'}), 500
        
        if not request.is_json:
            return jsonify({'error': 'Content-Type must be application/json'}), 400
        
        data = request.json or {}
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        # URL 제거 (실행 중이면 먼저 정지)
        if url in controller.url_list:
            # 실행 중이면 정지
            if url in controller.managers:
                controller.stop_sync(url)
            controller.remove_url(url)
            return jsonify({
                'success': True,
                'message': 'URL removed successfully',
                'data': {'url': url, 'total_urls': len(controller.url_list)}
            }), 200
        else:
            return jsonify({'error': 'URL not found', 'url': url}), 404
    except Exception as e:
        logger.error(f"Remove URL API error: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500
"""
================================================================================
포트 2222 뷰봇 - 올바른 Pusher 설정 (최적화: 3.5시간 완성)
================================================================================
검색으로 찾은 정확한 Pusher 설정 적용:
- App Key: 32cbd69e4b950bf97679
- Cluster: us2
- WebSocket URL: wss://ws-us2.pusher.com/app/32cbd69e4b950bf97679
- 생성 간격: 2~6초 (3300개 → 3.5시간)
- 시청 시간: 4~24시간 (안전 마진 20분)
================================================================================
"""
import asyncio
import json
import websockets
import logging
import random
import time
from datetime import datetime
from pathlib import Path

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('correct_2222.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 설정

# ===================== 활성 뷰어 추적용 =====================
import threading
active_viewers_lock = threading.Lock()
active_viewers = set()

# ===================== 사용자 입력/설정 =====================
import argparse

parser = argparse.ArgumentParser(description="Kick.com Viewbot (멀티URL/개별제어)")
parser.add_argument('--urls', type=str, default=None, help='Kick.com 채널 URL 목록(최대 30개, 콤마/개행/공백 구분)')
parser.add_argument('--target', type=int, default=3300, help='목표 봇 수(각 URL별)')
parser.add_argument('--concurrent', type=int, default=3300, help='동시 연결 최대값(각 URL별)')
parser.add_argument('--interval-min', type=float, default=0.7, help='봇 생성 최소 간격(초)')
parser.add_argument('--interval-max', type=float, default=2.0, help='봇 생성 최대 간격(초)')
parser.add_argument('--watch-min', type=int, default=14400, help='최소 시청 시간(초)')
parser.add_argument('--watch-max', type=int, default=86400, help='최대 시청 시간(초)')
args, _ = parser.parse_known_args()

def parse_urls(urls_raw):
    if not urls_raw:
        return []
    # 콤마, 개행, 공백 모두 구분자로 사용
    import re
    url_list = re.split(r'[\s,]+', urls_raw.strip())
    # 빈 문자열 제거, 최대 30개 제한
    return [u for u in url_list if u][:30]

URL_LIST = parse_urls(args.urls)
# URL_LIST가 비어있어도 동작하도록 허용 (웹 대시보드에서 추가 가능)

TARGET_BOTS = args.target
MAX_CONCURRENT = args.concurrent
BOT_CREATE_INTERVAL_MIN = round(args.interval_min * 1.4, 2)
BOT_CREATE_INTERVAL_MAX = round(args.interval_max * 1.4, 2)
WATCH_DURATION_MIN = args.watch_min
WATCH_DURATION_MAX = args.watch_max

# URL별 봇 매니저 인스턴스 관리용
viewbot_managers = {}

# 올바른 Pusher 설정 (검색으로 확인)
PUSHER_APP_KEY = "32cbd69e4b950bf97679"
PUSHER_CLUSTER = "us2"
PUSHER_WS_URL = f"wss://ws-{PUSHER_CLUSTER}.pusher.com/app/{PUSHER_APP_KEY}?protocol=7&client=js&version=8.4.0-rc2&flash=false"

class Correct2222Viewbot:
    def __init__(self, instance_id=None, channel_name='unknown', channel_id=0):
        self.real_tokens = []
        self.token_index = 0
        self.active_connections = 0
        self.total_started = 0
        self.total_failed = 0
        self.running = True
        self.connection_semaphore = asyncio.Semaphore(MAX_CONCURRENT)

        # 🔥 고유 인스턴스 ID 생성 (타임스탬프 기반)
        if instance_id is None:
            self.instance_id = int(time.time() * 1000) % 100000
        else:
            self.instance_id = instance_id

        self.status_file = Path(f"bot_status_{self.instance_id}.json")
        self.start_time = None
        self.CHANNEL_NAME = channel_name
        self.CHANNEL_ID = channel_id
        logger.info(f"🆔 인스턴스 ID: {self.instance_id} | 상태 파일: {self.status_file}")

    def load_tokens(self) -> bool:
        """실제 계정 토큰 로드"""
        token_file = Path("kick_tokens.json")
        if not token_file.exists():
            logger.error(f"토큰 파일 없음: {token_file}")
            return False

        try:
            with open(token_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.real_tokens = data if isinstance(data, list) else [data]

            if not self.real_tokens:
                logger.error("토큰 목록이 비어있음")
                return False

            logger.info(f"✅ 실제 계정 토큰 {len(self.real_tokens)}개 로드 완료")
            return True

        except Exception as e:
            logger.error(f"토큰 로드 에러: {e}")
            return False

    def save_status(self) -> None:
        """상태 저장"""
        try:
            elapsed = time.time() - self.start_time if self.start_time else 0
            progress = min(100.0, (self.total_started / TARGET_BOTS) * 100)

            with active_viewers_lock:
                active_count = len(active_viewers)
            status = {
                "active": self.active_connections,
                "active_viewers": active_count,
                "total_started": self.total_started,
                "total_failed": self.total_failed,
                "target": TARGET_BOTS,
                "channel": self.CHANNEL_NAME,
                "channel_id": self.CHANNEL_ID,
                "progress": progress,
                "elapsed_seconds": int(elapsed),
                "timestamp": datetime.now().isoformat(),
                "pusher_app_key": PUSHER_APP_KEY,
                "pusher_cluster": PUSHER_CLUSTER
            }

            temp_file = self.status_file.with_suffix('.tmp')
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(status, f, indent=2)
            temp_file.replace(self.status_file)

        except Exception as e:
            logger.error(f"상태 저장 실패: {e}")

    async def connect_single_bot(self, bot_id: int) -> None:
        """단일 봇 연결 (올바른 Pusher 설정)"""
        async with self.connection_semaphore:
            global active_viewers, active_viewers_lock
            ws = None
            try:
                if not self.real_tokens:
                    raise ValueError("토큰이 없음")

                # 토큰 선택 (라운드 로빈)
                account_token = self.real_tokens[self.token_index % len(self.real_tokens)]
                self.token_index += 1

                logger.info(f"봇{bot_id}: WebSocket 연결 시도 (올바른 Pusher 설정)")

                # websockets 15.0.1 표준
                ws = await asyncio.wait_for(
                    websockets.connect(
                        PUSHER_WS_URL,
                        additional_headers={
                            "Origin": "https://kick.com",
                            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
                        }
                    ),
                    timeout=10
                )

                self.active_connections += 1
                self.total_started += 1
                with active_viewers_lock:
                    active_viewers.add(bot_id)
                logger.info(f"✅ 봇{bot_id}: WebSocket 연결 성공! (활성: {self.active_connections})")

                # Pusher 연결 이벤트 대기
                try:
                    connection_established = await asyncio.wait_for(ws.recv(), timeout=5)
                    logger.info(f"봇{bot_id}: Pusher 연결 이벤트: {connection_established[:100]}")
                except asyncio.TimeoutError:
                    logger.warning(f"봇{bot_id}: Pusher 연결 이벤트 타임아웃")

                # Pusher 구독 (채널 ID 기반)
                subscribe_msg = {
                    "event": "pusher:subscribe",
                    "data": {
                        "auth": account_token,
                        "channel": f"channel.{self.CHANNEL_ID}"
                    }
                }
                await ws.send(json.dumps(subscribe_msg))
                logger.info(f"봇{bot_id}: Pusher 구독 요청 전송 (channel.{self.CHANNEL_ID})")

                # 구독 응답 대기
                try:
                    subscribe_response = await asyncio.wait_for(ws.recv(), timeout=5)
                    logger.info(f"봇{bot_id}: 구독 응답: {subscribe_response[:200]}")
                except asyncio.TimeoutError:
                    logger.warning(f"봇{bot_id}: 구독 응답 타임아웃")

                # 핑/퐁 루프 (4~24시간)
                watch_duration = random.uniform(WATCH_DURATION_MIN, WATCH_DURATION_MAX)
                end_time = time.time() + watch_duration
                logger.info(f"봇{bot_id}: {watch_duration // 3600:.1f}시간 유지 예정")

                ping_count = 0
                while time.time() < end_time and self.running:
                    try:
                        # Pusher ping
                        await ws.send(json.dumps({"event": "pusher:ping", "data": {}}))
                        ping_count += 1

                        if ping_count % 20 == 0:  # 20번마다 로그 (5분마다)
                            elapsed = int(time.time() - (end_time - watch_duration))
                            logger.info(f"봇{bot_id}: {elapsed // 60}분 경과 (총 {watch_duration // 3600:.1f}시간)")

                        # pong 대기
                        response = await asyncio.wait_for(ws.recv(), timeout=20)

                        await asyncio.sleep(15)  # 15초 간격

                    except asyncio.TimeoutError:
                        logger.warning(f"봇{bot_id}: 타임아웃 (ping {ping_count})")
                        break
                    except websockets.exceptions.ConnectionClosed as e:
                        logger.warning(f"봇{bot_id}: 연결 종료 - {e}")
                        break
                    except Exception as e:
                        logger.error(f"봇{bot_id}: 루프 에러 - {e}")
                        break

                self.active_connections -= 1
                with active_viewers_lock:
                    active_viewers.discard(bot_id)
                logger.info(f"봇{bot_id}: 종료 (활성: {self.active_connections})")

            except Exception as e:
                self.total_failed += 1
                logger.error(f"❌ 봇{bot_id}: 연결 실패 - {e}")

            finally:
                if ws:
                    try:
                        await ws.close()
                    except Exception:
                        pass

    async def run(self) -> None:
        """메인 실행"""
        if not self.load_tokens():
            logger.error("토큰 로드 실패 - 종료")
            return

        # 🔥 병렬 실행 시 충돌 방지: 랜덤 초기 지연 (0~6초)
        initial_delay = random.uniform(0, 6)
        logger.info(f"⏳ 병렬 충돌 방지: {initial_delay:.1f}초 후 시작...")
        await asyncio.sleep(initial_delay)

        self.start_time = time.time()
        logger.info(f"🚀 뷰봇 시작 (목표: {TARGET_BOTS}개, 예상 완성: 3.5시간)")
        logger.info(f"📺 채널: {self.CHANNEL_NAME} (ID: {self.CHANNEL_ID})")
        logger.info(f"⏱️ 생성 간격: {BOT_CREATE_INTERVAL_MIN}~{BOT_CREATE_INTERVAL_MAX}초")
        logger.info(f"⌛ 시청 시간: {WATCH_DURATION_MIN // 3600}~{WATCH_DURATION_MAX // 3600}시간")

        # 초기 상태 파일 생성
        self.save_status()

        tasks = []
        for i in range(1, TARGET_BOTS + 1):
            task = asyncio.create_task(self.connect_single_bot(i))
            tasks.append(task)

            # 다음 봇 생성 전 2~6초 대기 (자연스러운 간격)
            if i < TARGET_BOTS:
                wait_time = random.uniform(BOT_CREATE_INTERVAL_MIN, BOT_CREATE_INTERVAL_MAX)
                logger.info(f"다음 봇까지 {wait_time:.1f}초 대기...")
                await asyncio.sleep(wait_time)

            # 매 봇마다 상태 저장 (프론트엔드 실시간 업데이트)
            self.save_status()

            # 100개마다 진행 로그
            if i % 100 == 0:
                elapsed = time.time() - self.start_time
                estimated_total = (elapsed / i) * TARGET_BOTS
                remaining = estimated_total - elapsed
                logger.info(f"📊 진행: {i}/3300 ({i/33:.1f}%) | 예상 완료: {remaining/3600:.1f}시간 후")

        logger.info("모든 봇 생성 완료 - 유지 중...")
        self.save_status()

        # 모든 봇 완료 대기
        await asyncio.gather(*tasks, return_exceptions=True)

        logger.info(f"🏁 종료 - 성공: {self.total_started}, 실패: {self.total_failed}")
        self.save_status()


# ===================== URL별 개별 봇 매니저 실행/정지 =====================
import signal

import requests

class ViewbotController:
    def __init__(self, url_list):
        self.url_list = url_list if url_list else []
        self.managers = {}
        self.tasks = {}
        self.loop = asyncio.get_event_loop()
        self.stop_flags = {url: asyncio.Event() for url in self.url_list}

    def parse_channel_info(self, url):
        # URL에서 채널명 추출
        import re
        m = re.search(r"kick.com/([\w\d_\-]+)", url)
        channel_name = m.group(1) if m else "unknown"
        # Kick.com 공식 API로 채널ID 조회
        channel_id = 0
        try:
            resp = requests.get(f"https://kick.com/api/v2/channels/{channel_name}", timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                channel_id = data.get("id", 0)
        except Exception as e:
            logger.warning(f"[WARN] 채널ID 조회 실패: {e}")
        return channel_name, channel_id
    def print_status(self):
        print("\n===== 전체 상태 요약 =====")
        for url, manager in self.managers.items():
            status = {
                "URL": url,
                "채널명": getattr(manager, 'CHANNEL_NAME', 'unknown'),
                "채널ID": getattr(manager, 'CHANNEL_ID', 0),
                "활성뷰어": manager.active_connections,
                "성공": manager.total_started,
                "실패": manager.total_failed,
                "전체시도": manager.total_started + manager.total_failed,
                "진행률%": f"{(manager.total_started / TARGET_BOTS * 100):.1f}" if TARGET_BOTS else '0',
                "마지막상태": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            for k, v in status.items():
                print(f"{k}: {v}")
            print("----------------------")

    async def start_for_url(self, url):
        channel_name, channel_id = self.parse_channel_info(url)
        manager = Correct2222Viewbot(instance_id=None, channel_name=channel_name, channel_id=channel_id)
        self.managers[url] = manager
        logger.info(f"[START] {url} 봇 시작")
        await manager.run()

    def start(self, url):
        if url in self.tasks and not self.tasks[url].done():
            logger.info(f"[INFO] {url} 이미 실행 중")
            return
        self.stop_flags[url].clear()
        self.tasks[url] = self.loop.create_task(self.start_for_url(url))

    async def stop(self, url):
        logger.info(f"[STOP] {url} 봇 정지 요청 (10초간 완전 중단)")
        if url in self.managers:
            manager = self.managers[url]
            # 1. 실행 중지 플래그 설정
            manager.running = False
            logger.info(f"[STOP] {url} 실행 중지 플래그 설정됨")
            
            # 2. 10초간 점진적 종료 대기
            for i in range(10, 0, -1):
                logger.info(f"[STOP] {url} 종료 카운트다운: {i}초 (활성 연결: {manager.active_connections})")
                await asyncio.sleep(1)
            
            # 3. 태스크 취소
            if url in self.tasks:
                task = self.tasks[url]
                if not task.done():
                    task.cancel()
                    try:
                        await task
                    except asyncio.CancelledError:
                        pass
                logger.info(f"[STOP] {url} 태스크 취소 완료")
        
        logger.info(f"[STOP] {url} 봇 완전 중단 완료")

    def stop_sync(self, url):
        self.loop.create_task(self.stop(url))

    def stop_all(self):
        """모든 URL의 봇을 10초간 카운트다운하면서 완전히 정지"""
        logger.info(f"[STOP ALL] 전체 봇 정지 요청 (10초간 완전 중단)")
        for url in self.url_list:
            self.stop_sync(url)

    async def start_all_async(self):
        for idx, url in enumerate(self.url_list):
            self.start(url)
            await asyncio.sleep(2.0)  # URL별 2초 텀

    def start_all(self):
        self.loop.create_task(self.start_all_async())
    
    def add_url(self, url):
        """URL 추가"""
        if url not in self.url_list:
            self.url_list.append(url)
            self.stop_flags[url] = asyncio.Event()
            logger.info(f"[ADD] URL 추가: {url}")
    
    def remove_url(self, url):
        """URL 제거"""
        if url in self.url_list:
            self.url_list.remove(url)
            # 실행 중인 태스크 취소
            if url in self.tasks:
                if not self.tasks[url].done():
                    self.tasks[url].cancel()
                del self.tasks[url]
            # 매니저 제거
            if url in self.managers:
                del self.managers[url]
            # 플래그 제거
            if url in self.stop_flags:
                del self.stop_flags[url]
            logger.info(f"[REMOVE] URL 제거: {url}")

def main():
    global controller
    controller = ViewbotController(URL_LIST)
    # URL이 있으면 자동 시작, 없으면 대시보드에서 추가 대기
    if URL_LIST:
        controller.start_all()
    else:
        logger.info("[INFO] URL이 없습니다. 웹 대시보드에서 URL을 추가하세요.")
    # Flask 서버는 별도 스레드에서 실행
    def flask_thread():
        app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
    th.Thread(target=flask_thread, daemon=True).start()
    try:
        controller.loop.run_forever()
    except KeyboardInterrupt:
        logger.info("[CTRL+C] 전체 뷰봇 정지 요청")
        controller.stop_all()
        controller.loop.stop()
    except Exception as e:
        logger.error(f"치명적 에러: {e}", exc_info=True)

if __name__ == "__main__":
    main()
