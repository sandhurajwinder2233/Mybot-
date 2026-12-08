import os
import time
import requests
import threading
from flask import Flask
app = Flask(__name__)
@app.route("/")
def home():
    return "Bot is running"
threading.Thread(target=lambda: app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000))), daemon=True).start()
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHAT_ID = os.environ.get("CHAT_ID", "")
prices = {}
def send_msg(text):
    if not BOT_TOKEN or not CHAT_ID:
        return
    try:
        requests.post("https://api.telegram.org/bot" + BOT_TOKEN + "/sendMessage", data={"chat_id": CHAT_ID, "text": text}, timeout=10)
    except Exception as e:
        print("send error:", e)
while True:
    try:
        url = "https://api.binance.com/api/v3/ticker/price?symbols=[\"BTCUSDT\",\"ETHUSDT\"]"
        r = requests.get(url, timeout=10)
        data = r.json()
        for item in data:
            sym = item["symbol"]
            price = float(item["price"])
            if sym not in prices:
                prices[sym] = price
                send_msg(sym + " price: " + str(price))
            elif abs(price - prices[sym]) / prices[sym] * 100 > 1:
                send_msg(sym + " moved: " + str(prices[sym]) + " -> " + str(price))
                prices[sym] = price
    except Exception as e:
        print("loop error:", e)
    time.sleep(60)
