"""
================================================================================
포트 3333 뷰봇 모니터링 서버
================================================================================
실시간 상태 모니터링 웹 인터페이스
- 1초마다 자동 업데이트
- bot_status_2222.json 파일 읽기
- 포트: 3333
================================================================================
"""
from flask import Flask, jsonify, Response
import json
from pathlib import Path
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='.')

# Simple CORS decorator
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
    return response

@app.route('/')
def index():
    """메인 HTML 페이지"""
    return '''<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kick 뷰봇 모니터 (포트 88898)</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        }
        h1 {
            color: white;
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: rgba(255, 255, 255, 0.2);
            padding: 25px;
            border-radius: 15px;
            text-align: center;
            transition: transform 0.3s;
        }
        .stat-card:hover {
            transform: translateY(-5px);
        }
        .stat-value {
            font-size: 3em;
            font-weight: bold;
            color: white;
            margin: 10px 0;
        }
        .stat-label {
            font-size: 1.2em;
            color: rgba(255, 255, 255, 0.8);
        }
        .progress-container {
            background: rgba(255, 255, 255, 0.2);
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 20px;
        }
        .progress-bar {
            background: rgba(255, 255, 255, 0.3);
            height: 40px;
            border-radius: 20px;
            overflow: hidden;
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
        .info-panel {
            background: rgba(255, 255, 255, 0.2);
            border-radius: 15px;
            padding: 20px;
            color: white;
        }
        .info-row {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }
        .success {
            color: #00f260;
        }
        .warning {
            color: #ffd700;
        }
        .error {
            color: #ff6b6b;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎮 Kick 뷰봇 모니터링</h1>

        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-label">활성 뷰어</div>
                <div class="stat-value" id="active">0</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">총 시작</div>
                <div class="stat-value" id="total">0</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">실패</div>
                <div class="stat-value error" id="failed">0</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">목표</div>
                <div class="stat-value" id="target">3300</div>
            </div>
        </div>

        <div class="progress-container">
            <h3 style="color: white; margin-bottom: 10px;">진행률</h3>
            <div class="progress-bar">
                <div class="progress-fill" id="progress" style="width: 0%">0%</div>
            </div>
        </div>

        <div class="info-panel">
            <div class="info-row">
                <span>🤖 실행 중인 인스턴스:</span>
                <span id="instances" class="success">0</span>
            </div>
            <div class="info-row">
                <span>채널:</span>
                <span id="channel" class="success">-</span>
            </div>
            <div class="info-row">
                <span>경과 시간:</span>
                <span id="elapsed">-</span>
            </div>
            <div class="info-row">
                <span>Pusher App Key:</span>
                <span id="pusher-key">-</span>
            </div>
            <div class="info-row">
                <span>Pusher Cluster:</span>
                <span id="pusher-cluster">-</span>
            </div>
            <div class="info-row">
                <span>마지막 업데이트:</span>
                <span id="timestamp">-</span>
            </div>
        </div>
    </div>

    <script>
        function formatTime(seconds) {
            const hours = Math.floor(seconds / 3600);
            const minutes = Math.floor((seconds % 3600) / 60);
            const secs = seconds % 60;
            return `${hours}시간 ${minutes}분 ${secs}초`;
        }

        async function updateStatus() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();

                document.getElementById('active').textContent = data.active || 0;
                document.getElementById('total').textContent = data.total_started || 0;
                document.getElementById('failed').textContent = data.total_failed || 0;
                document.getElementById('target').textContent = data.target || 3300;

                const progress = data.progress || 0;
                document.getElementById('progress').style.width = progress + '%';
                document.getElementById('progress').textContent = progress.toFixed(1) + '%';

                document.getElementById('instances').textContent = data.instances || 0;
                document.getElementById('channel').textContent = data.channel || '-';
                document.getElementById('elapsed').textContent = data.elapsed_seconds
                    ? formatTime(data.elapsed_seconds)
                    : '-';
                document.getElementById('pusher-key').textContent = data.pusher_app_key || '-';
                document.getElementById('pusher-cluster').textContent = data.pusher_cluster || '-';
                document.getElementById('timestamp').textContent = data.timestamp || '-';

            } catch (error) {
                console.error('Status update failed:', error);
            }
        }

        setInterval(updateStatus, 1000);
        updateStatus();
    </script>
</body>
</html>'''

@app.route('/api/status')
def get_status():
    """모든 인스턴스의 상태를 합산하여 반환"""
    try:
        # 모든 bot_status_*.json 파일 찾기
        status_files = list(Path('.').glob('bot_status_*.json'))

        if not status_files:
            logger.warning("⚠️ 상태 파일이 하나도 없음")
            return jsonify({
                "active": 0,
                "total_started": 0,
                "total_failed": 0,
                "target": 3300,
                "channel": "jamesdon1234",
                "progress": 0.0,
                "elapsed_seconds": 0,
                "timestamp": "-",
                "pusher_app_key": "32cbd69e4b950bf97679",
                "pusher_cluster": "us2",
                "instances": 0
            })

        # 모든 파일 읽어서 합산
        total_active = 0
        total_started = 0
        total_failed = 0
        max_elapsed = 0
        latest_timestamp = "-"

        for status_file in status_files:
            try:
                with open(status_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    total_active += data.get('active', 0)
                    total_started += data.get('total_started', 0)
                    total_failed += data.get('total_failed', 0)
                    elapsed = data.get('elapsed_seconds', 0)
                    if elapsed > max_elapsed:
                        max_elapsed = elapsed
                        latest_timestamp = data.get('timestamp', '-')
            except Exception as e:
                logger.error(f"파일 읽기 실패 {status_file}: {e}")
                continue

        progress = min(100.0, (total_started / 3300) * 100) if total_started > 0 else 0.0

        result = {
            "active": total_active,
            "total_started": total_started,
            "total_failed": total_failed,
            "target": 3300,
            "channel": "jamesdon1234",
            "progress": progress,
            "elapsed_seconds": max_elapsed,
            "timestamp": latest_timestamp,
            "pusher_app_key": "32cbd69e4b950bf97679",
            "pusher_cluster": "us2",
            "instances": len(status_files)
        }

        return jsonify(result)

    except Exception as e:
        logger.error(f"Status aggregation error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    logger.info("🚀 포트 88898 모니터링 서버 시작")
    app.run(host='0.0.0.0', port=88898, debug=False)
