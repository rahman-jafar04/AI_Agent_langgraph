import os
import requests
from dotenv import load_dotenv
import json

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    print("No API key")
    exit()

models_to_test = ["gemini-2.0-flash", "gemini-3.5-flash", "gemini-flash-latest", "gemini-pro"]

for model in models_to_test:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts":[{"text": "Hello"}]}]
    }
    response = requests.post(url, json=payload)
    print(f"Model {model}: {response.status_code}")
    if response.status_code != 200:
        print(response.json())
