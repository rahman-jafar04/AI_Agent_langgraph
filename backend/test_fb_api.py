import os
import requests
from dotenv import load_dotenv

load_dotenv()
access_token = os.environ.get("FACEBOOK_PAGE_ACCESS_TOKEN")
ig_user_id = os.environ.get("INSTAGRAM_ACCOUNT_ID")

print(f"Token length: {len(access_token) if access_token else 0}")
print(f"IG ID: {ig_user_id}")

container_url = f"https://graph.facebook.com/v19.0/{ig_user_id}/media"
payload = {
    "image_url": "https://images.unsplash.com/photo-1526304640581-d334cdbbf45e?ixlib=rb-4.0.3&auto=format&fit=crop&w=1080&q=80",
    "caption": "Test post from API",
    "access_token": access_token
}
print("Requesting...")
res = requests.post(container_url, data=payload)
print(f"Status: {res.status_code}")
print(f"Response: {res.text}")
