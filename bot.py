import os
import threading
from flask import Flask
app = Flask(__name__)
@app.route('/')
def home():
    return "OK"
def run_web():
    port = int(os.environ.get("PORT",10000))
  app.run(host="0.0.0.0", port=port)
threading.Thread(target=run_web,daemon=True).start()
import urllib.request, json, time

print("Bot chal gaya... BTC dekh reha aa...")
prices = []

while True:
    try:
        url = "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"
        data = json.loads(urllib.request.urlopen(url).read())
        price = float(data['price'])
        prices.append(price)
        if len(prices) > 20:
            prices.pop(0)

        fast = sum(prices[-5:]) / len(prices[-5:])
        slow = sum(prices) / len(prices)
        signal = "BUY" if fast > slow else "WAIT"
        print(f"Price: {price} | Signal: {signal}")
        time.sleep(10)
    except Exception as e:
        print("Error:", e)
        time.sleep(10)
