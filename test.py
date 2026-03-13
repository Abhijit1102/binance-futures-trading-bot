import time
import hmac
import hashlib
import requests
import urllib.parse
import os

from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("BINANCE_API_KEY")
api_secret = os.getenv("BINANCE_API_SECRET")

base_url = "https://testnet.binancefuture.com"

params = {
    "timestamp": int(time.time() * 1000)
}

query_string = urllib.parse.urlencode(params)

signature = hmac.new(
    api_secret.encode(),
    query_string.encode(),
    hashlib.sha256
).hexdigest()

params["signature"] = signature

headers = {
    "X-MBX-APIKEY": api_key
}

url = base_url + "/fapi/v2/account"

response = requests.get(url, headers=headers, params=params)

print(response.status_code)
print(response.text)
