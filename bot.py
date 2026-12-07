from flask import Flask
import threading
import os
import urllib.request
import urllib.parse
import json
import time
TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
def get_price(symbol):
  url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
  data = json.loads(urllib.request.urlopen(urllib.request.Request(url)).read())
  return float(data["price"])
def send_message(text):
  url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
  data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
  urllib.request.urlopen(urllib.request.Request(url, data=data))
def main():
  app = Flask(__name__)
  @app.route('/')
  def home():
      return "Bot is running!"
threading.Thread(target=lambda: app.run(host='0.0.0.0', port=10000)).start()
while True:
  try:
    btc = get_price("BTCUSDT")
    eth = get_price("ETHUSDT")
    msg = f"BTC: ${btc:.2f}\nETH: ${eth:.2f}"
    send_message(msg)
  except Exception as e:
    print(f"Error: {e}")
    time.sleep(3600)
if __name__ == "__main__":
  main()
