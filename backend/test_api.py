import urllib.request
import json

url = 'http://127.0.0.1:8000/api/v1/campaigns/'
data = {
    "title": "test",
    "user_prompt": "test",
    "platforms": ["facebook"],
    "brand_voice": "Friendly"
}
req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'))
req.add_header('Content-Type', 'application/json')
req.add_header('Origin', 'http://localhost:3001')

try:
    with urllib.request.urlopen(req) as response:
        print("Status:", response.status)
        print("Headers:", response.headers)
        print("Body:", response.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print("HTTP Error:", e.code)
    print("Headers:", e.headers)
    print("Body:", e.read().decode('utf-8'))
except Exception as e:
    print("Error:", e)
