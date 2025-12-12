"""
Flask 웹 서버 - 쌍둥이1 뷰봇 대시보드
"""
from flask import Flask, render_template_string, jsonify
from flask_cors import CORS
import threading
import asyncio
from kick import KickViewbot
import sys
import signal
import os
import warnings

# Flask 경고 메시지 완전히 숨기기
warnings.filterwarnings("ignore")
os.environ['FLASK_ENV'] = 'production'
os.environ['WERKZEUG_RUN_MAIN'] = 'true'
# WERKZEUG_SERVER_FD 환경 변수 제거 (오류 방지)
if 'WERKZEUG_SERVER_FD' in os.environ:
    del os.environ['WERKZEUG_SERVER_FD']

app = Flask(__name__)
CORS(app)

# 전역 봇 인스턴스
bot_instance = None
bot_thread = None
bot_running = False
status = {
    "running": False,
    "active_connections": 0,
    "successful_connections": 0,
    "channel_name": "",
    "channel_id": 0,
    "target_bots": 250
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta http-equiv="X-UA-Compatible" content="IE=edge">
    <title>쌍둥이1 - Kick 뷰봇 대시보드</title>
    <script>
        // 서비스 워커 비활성화
        if ('serviceWorker' in navigator) {
            navigator.serviceWorker.getRegistrations().then(function(registrations) {
                for(let registration of registrations) {
                    registration.unregister();
                }
            });
        }
    </script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        }
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5em;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 25px;
            border-radius: 15px;
            text-align: center;
            color: white;
            transition: transform 0.3s;
        }
        .stat-card:hover {
            transform: translateY(-5px);
        }
        .stat-value {
            font-size: 3em;
            font-weight: bold;
            margin: 10px 0;
        }
        .stat-label {
            font-size: 1.2em;
            opacity: 0.9;
        }
        .controls {
            display: flex;
            gap: 15px;
            justify-content: center;
            margin-bottom: 30px;
        }
        button {
            padding: 15px 30px;
            font-size: 1.1em;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.3s;
            font-weight: bold;
        }
        .btn-start {
            background: #00f260;
            color: white;
        }
        .btn-start:hover:not(:disabled) {
            background: #00d955;
        }
        .btn-stop {
            background: #ff6b6b;
            color: white;
        }
        .btn-stop:hover:not(:disabled) {
            background: #ff5252;
        }
        button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        .info-panel {
            background: #f8f9fa;
            border-radius: 15px;
            padding: 20px;
            margin-top: 20px;
        }
        .info-row {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #dee2e6;
        }
        .info-row:last-child {
            border-bottom: none;
        }
        .status-badge {
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
        }
        .status-running {
            background: #00f260;
            color: white;
        }
        .status-stopped {
            background: #ff6b6b;
            color: white;
        }
        .progress-bar {
            background: #e9ecef;
            height: 30px;
            border-radius: 15px;
            overflow: hidden;
            margin-top: 10px;
        }
        .progress-fill {
            background: linear-gradient(90deg, #00f260 0%, #0575e6 100%);
            height: 100%;
            transition: width 0.5s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 쌍둥이1 - Kick 뷰봇 대시보드</h1>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-label">활성 연결</div>
                <div class="stat-value" id="active">0</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">성공한 연결</div>
                <div class="stat-value" id="success">0</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">목표 봇 수</div>
                <div class="stat-value" id="target">250</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">진행률</div>
                <div class="stat-value" id="progress">0%</div>
            </div>
        </div>

        <div class="controls">
            <button class="btn-start" id="btnStart" onclick="startBot()">시작</button>
            <button class="btn-stop" id="btnStop" onclick="stopBot()" disabled>중지</button>
        </div>

        <div class="info-panel">
            <div class="info-row">
                <span><strong>상태:</strong></span>
                <span><span class="status-badge status-stopped" id="statusBadge">중지됨</span></span>
            </div>
            <div class="info-row">
                <span><strong>채널 URL:</strong></span>
                <span id="channelUrl">https://kick.com/macaotv-niuniu</span>
            </div>
            <div class="info-row">
                <span><strong>채널명:</strong></span>
                <span id="channelName">-</span>
            </div>
            <div class="info-row">
                <span><strong>채널 ID:</strong></span>
                <span id="channelId">-</span>
            </div>
            <div class="info-row">
                <span><strong>진행률:</strong></span>
                <span>
                    <div class="progress-bar">
                        <div class="progress-fill" id="progressBar" style="width: 0%">0%</div>
                    </div>
                </span>
            </div>
        </div>
    </div>

    <script>
        function updateStatus() {
            fetch('/api/status')
                .then(res => res.json())
                .then(data => {
                    document.getElementById('active').textContent = data.active_connections || 0;
                    document.getElementById('success').textContent = data.successful_connections || 0;
                    document.getElementById('target').textContent = data.target_bots || 250;
                    
                    const progress = data.target_bots > 0 
                        ? ((data.successful_connections / data.target_bots) * 100).toFixed(1)
                        : 0;
                    document.getElementById('progress').textContent = progress + '%';
                    document.getElementById('progressBar').style.width = progress + '%';
                    document.getElementById('progressBar').textContent = progress + '%';
                    
                    document.getElementById('channelName').textContent = data.channel_name || '-';
                    document.getElementById('channelId').textContent = data.channel_id || '-';
                    
                    const statusBadge = document.getElementById('statusBadge');
                    if (data.running) {
                        statusBadge.textContent = '실행 중';
                        statusBadge.className = 'status-badge status-running';
                        document.getElementById('btnStart').disabled = true;
                        document.getElementById('btnStop').disabled = false;
                    } else {
                        statusBadge.textContent = '중지됨';
                        statusBadge.className = 'status-badge status-stopped';
                        document.getElementById('btnStart').disabled = false;
                        document.getElementById('btnStop').disabled = true;
                    }
                })
                .catch(err => console.error('Status update failed:', err));
        }

        function startBot() {
            fetch('/api/start', { method: 'POST' })
                .then(res => res.json())
                .then(data => {
                    if (data.success) {
                        alert('봇 시작됨!');
                    } else {
                        alert('오류: ' + (data.error || '알 수 없는 오류'));
                    }
                });
        }

        function stopBot() {
            if (confirm('봇을 중지하시겠습니까?')) {
                fetch('/api/stop', { method: 'POST' })
                    .then(res => res.json())
                    .then(data => {
                        if (data.success) {
                            alert('봇 중지됨!');
                        }
                    });
            }
        }

        setInterval(updateStatus, 2000);
        updateStatus();
    </script>
</body>
</html>
"""

def run_bot():
    """봇 실행 (별도 스레드)"""
    global bot_instance, status, bot_running
    try:
        bot_instance = KickViewbot()
        bot_running = True
        status["running"] = True
        
        # 채널 정보 조회
        bot_instance.get_channel_info()
        status["channel_name"] = bot_instance.channel_name
        status["channel_id"] = bot_instance.channel_id
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(bot_instance.run())
    except Exception as e:
        print(f"봇 실행 오류: {e}")
        import traceback
        traceback.print_exc()
    finally:
        bot_running = False
        status["running"] = False

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/status', methods=['GET'])
def api_status():
    global bot_instance, status
    if bot_instance:
        status["active_connections"] = bot_instance.active_connections
        status["successful_connections"] = bot_instance.successful_connections
        status["channel_name"] = bot_instance.channel_name
        status["channel_id"] = bot_instance.channel_id
    return jsonify(status)

@app.route('/api/start', methods=['POST'])
def api_start():
    global bot_thread, status, bot_running
    if bot_running or status["running"]:
        return jsonify({"success": False, "error": "이미 실행 중입니다"})
    
    bot_thread = threading.Thread(target=run_bot, daemon=True)
    bot_thread.start()
    return jsonify({"success": True})

@app.route('/api/stop', methods=['POST'])
def api_stop():
    global bot_instance, status, bot_running
    if not bot_running and not status["running"]:
        return jsonify({"success": False, "error": "실행 중이 아닙니다"})
    
    bot_running = False
    status["running"] = False
    if bot_instance:
        bot_instance.running = False
    return jsonify({"success": True})

def signal_handler(sig, frame):
    """종료 시그널 처리"""
    global bot_instance, bot_running
    print("\n서버 종료 중...")
    bot_running = False
    if bot_instance:
        bot_instance.running = False
    sys.exit(0)

if __name__ == '__main__':
    import sys
    import warnings
    
    # Flask 경고 메시지 숨기기
    warnings.filterwarnings("ignore")
    os.environ['FLASK_ENV'] = 'production'
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 로깅 설정 (Flask 기본 로그 숨기기)
    import logging
    log = logging.getLogger('werkzeug')
    log.setLevel(logging.ERROR)
    
    print("=" * 60)
    print("🚀 쌍둥이1 웹 대시보드 시작")
    print("=" * 60)
    print("📱 브라우저에서 http://localhost:5001 접속")
    print("=" * 60)
    print("종료: Ctrl+C 또는 stop.bat 실행")
    print("=" * 60)
    print()
    
    try:
        # Flask 서버 실행 (경고 없이)
        from werkzeug.serving import WSGIRequestHandler
        import logging
        
        class QuietWSGIRequestHandler(WSGIRequestHandler):
            def log_request(self, code='-', size='-'):
                pass
        
        # 모든 로그 숨기기
        log = logging.getLogger('werkzeug')
        log.disabled = True
        
        print("서버 시작 중...")
        print(f"서버 주소: http://127.0.0.1:5001")
        print("서버 실행 중...")
        
        app.run(
            host='127.0.0.1', 
            port=5001, 
            debug=False, 
            use_reloader=False,
            request_handler=QuietWSGIRequestHandler,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n서버 종료")
        sys.exit(0)
    except Exception as e:
        print(f"서버 오류: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
