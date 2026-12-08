import os
import threading
from flask import Flask
app = Flask(__name__)
@app.route('/')
def home():
    return "OK"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
threading.Thread(target=run_web, daemon=True).start()
import threading, os
app = Flask(__name__)
@app.route('/')
def home():
    return "GOLD BOT RUNNING"
threading.Thread(target=lambda: app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000))), daemon=True).start()
import urllib.request
import json
import time
import ssl
import os
import urllib.parse
from datetime import datetime, timezone

ssl._create_default_https_context = ssl._create_unverified_context

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

last_signal = ""
trades_today = 0
current_day = datetime.now(timezone.utc).date()

def send(msg):
    if not TOKEN or not CHAT_ID:
        print("Warning: TOKEN or CHAT_ID environment variable not set.")
        return
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage?chat_id={CHAT_ID}&text={urllib.parse.quote(msg)}"
        urllib.request.urlopen(url, timeout=5)
    except Exception as e:
        print("Telegram Send Error:", e)

def get_gold():
    url = "https://yahoo.com"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    response = urllib.request.urlopen(req, timeout=10).read()
    d = json.loads(response)
    q = d['chart']['result'][0]['indicators']['quote'][0]
    
    closes = [x for x in q['close'] if x is not None]
    highs = [x for x in q['high'] if x is not None]
    lows = [x for x in q['low'] if x is not None]
    return closes[-1], closes, highs, lows

print("GOLD PRO BOT STARTED - Liquidity + Session + Fibo")
send("✅ GOLD PRO BOT STARTED\nLiquidity + London/NY Session + Fibonacci 0.618\n50 AUD | 0.01 LOT | Max 2/Day")

while True:
    try:
        now_utc = datetime.now(timezone.utc)
        
        if now_utc.date() != current_day:
            trades_today = 0
            last_signal = ""
            current_day = now_utc.date()

        price, closes, highs, lows = get_gold()

        # 1. SESSION FILTER
        hour = now_utc.hour
        is_london = 7 <= hour < 11
        is_ny = 12 <= hour < 16
        session = "LONDON" if is_london else "NEW YORK" if is_ny else "ASIAN/OFF"

        if not (is_london or is_ny):
            print(f"GOLD {price:.2f} | Session {session} - NO TRADE")
            time.sleep(120)
            continue

        # 2. TREND + RSI
        fast = sum(closes[-5:]) / 5
        slow = sum(closes[-20:]) / 20
        
        gains = []
        losses = []
        for i in range(1, 15):
            diff = closes[-i] - closes[-i - 1]
            gains.append(max(diff, 0))
            losses.append(max(-diff, 0))
            
        rs = (sum(gains) / 14) / ((sum(losses) / 14) + 0.00001)
        rsi = 100 - (100 / (1 + rs))

        # 3. LIQUIDITY SWEEP
        recent_high = max(highs[-25:-5])
        recent_low = min(lows[-25:-5])
        swept_high = max(highs[-5:]) > recent_high and price < recent_high
        swept_low = min(lows[-5:]) < recent_low and price > recent_low

        # 4. FIBONACCI 0.618
        swing_high = max(highs[-50:])
        swing_low = min(lows[-50:])
        fib_618_buy = swing_low + (swing_high - swing_low) * 0.382
        fib_618_sell = swing_low + (swing_high - swing_low) * 0.618
        near_fib_buy = abs(price - fib_618_buy) < 3
        near_fib_sell = abs(price - fib_618_sell) < 3

        print(f"GOLD {price:.2f} | {session} | RSI {rsi:.1f} | SweepH {swept_high} SweepL {swept_low} | FiboBuy {near_fib_buy} FiboSell {near_fib_sell}")

        signal = ""
        if swept_low and near_fib_buy and fast > slow and 45 < rsi < 65 and trades_today < 2:
            signal = "BUY"
        elif swept_high and near_fib_sell and fast < slow and 35 < rsi < 55 and trades_today < 2:
            signal = "SELL"

        if signal and signal != last_signal:
            sl = price - 20 if signal == "BUY" else price + 20
            tp = price + 40 if signal == "BUY" else price - 40
            send(f"🔥 GOLD {signal} @ {price:.2f}\nSession: {session} | RSI: {rsi:.1f}\nLiquidity Sweep + Fibo 0.618 ✅\nSL: {sl:.2f} | TP: {tp:.2f}\nLOT: 0.01 | MT5 ch la de")
            last_signal = signal
            trades_today += 1

        time.sleep(120)

    except Exception as e:
        print("Error:", e)
        time.sleep(120)
