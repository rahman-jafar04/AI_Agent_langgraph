import asyncio
import urllib.request
import json

async def check_api():
    print("Testing health endpoint...")
    try:
        req = urllib.request.Request("http://127.0.0.1:8000/health")
        with urllib.request.urlopen(req, timeout=2) as response:
            print("Health:", response.read().decode())
    except Exception as e:
        print("Health failed:", e)

    print("Testing create campaign...")
    try:
        url = 'http://127.0.0.1:8000/api/v1/campaigns/'
        data = {
            "title": "test_ping",
            "user_prompt": "test_ping",
            "platforms": ["facebook"],
            "brand_voice": "Friendly"
        }
        req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'))
        req.add_header('Content-Type', 'application/json')
        req.add_header('Origin', 'http://localhost:3001')
        
        with urllib.request.urlopen(req, timeout=5) as response:
            print("Campaign API Status:", response.status)
            print("Campaign API Body:", response.read().decode())
    except Exception as e:
        print("Campaign API failed:", e)

asyncio.run(check_api())
