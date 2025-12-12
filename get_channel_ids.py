"""채널 ID 조회 스크립트"""
import requests
import re

urls = [
    'https://kick.com/macaotv-niuniu',
    'https://kick.com/ggmmm1',
    'https://kick.com/ai684',
    'https://kick.com/xp119'
]

print("채널 ID 조회 중...\n")
for url in urls:
    m = re.search(r"kick.com/([\w\d_\-]+)", url)
    channel_name = m.group(1) if m else "unknown"
    try:
        resp = requests.get(f"https://kick.com/api/v2/channels/{channel_name}", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            channel_id = data.get("id", 0)
            print(f"{channel_name}: {channel_id}")
        else:
            print(f"{channel_name}: 조회 실패 (상태 코드: {resp.status_code})")
    except Exception as e:
        print(f"{channel_name}: 오류 - {e}")

