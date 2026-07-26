import os
import requests
from dotenv import load_dotenv

load_dotenv()
access_token = os.environ.get("FACEBOOK_PAGE_ACCESS_TOKEN")

print("Checking token type...")
res = requests.get(f"https://graph.facebook.com/me?access_token={access_token}")
print(res.text)
