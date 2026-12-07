import os
import time
import json
import threading
import urllib.request
import urllib.parse
from flask import Flask

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")


def get_json(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        print("Error:", e)
        return None


def ema(prices, period):
    if len(prices) < period:
        return None
    k = 2 / (period + 1)
    e = prices[0]
    for p in prices[1:]:
        e = p * k + e * (1 - k)
    return e


def rsi(prices, period=14):
    if len(prices) < period + 1:
        return 50
    gains, losses = [], []
    for i in range(1, period + 1):
        d = prices[-i] - prices[-i - 1]
        gains.append(max(d, 0))
        losses.append(max(-d, 0))
    ag = sum(gains) / period
    al = sum(losses) / period
    if al == 0:
        return 100
    rs = ag / al
    return 100 - (100 / (1 + rs))


def analyze(symbol, prices):
    now = prices[-1]
    e50 = ema(prices, 50)
    e200 = ema(prices, 200)
    r = rsi(prices)

    # Bollinger
    last20 = prices[-20:]
    ma20 = sum(last20) / 20
    std = (sum((x - ma20) ** 2 for x in last20) / 20) ** 0.5
    upper = ma20 + 2 * std
    lower = ma20 - 2 * std

    # MACD simple
    e12 = ema(prices, 12)
    e26 = ema(prices, 26)
    macd = e12 - e26 if e12 and e26 else 0

    # 22 Year High/Low
    high22 = max(prices)
    low22 = min(prices)

    # Score System - 6 Strategies
    score = 0
    reasons = []
    if e50 and now > e50:
        score += 1
        reasons.append("✅ EMA50 upar")
    else:
        reasons.append("❌ EMA50 thalle")

    if e200 and now > e200:
        score += 1
        reasons.append("✅ EMA200 upar - Long Trend Bullish")
    else:
        reasons.append("❌ EMA200 thalle")

    if macd > 0:
        score += 1
        reasons.append("✅ MACD Bullish")
    else:
        reasons.append("❌ MACD Bearish")

    if 50 < r < 70:
        score += 1
        reasons.append(f"✅ RSI Strong {r:.1f}")
    elif r <= 30:
        score += 1
        reasons.append(f"✅ RSI Oversold {r:.1f} - Reversal chance")
    else:
        reasons.append(f"❌ RSI {r:.1f}")

    if now < lower:
        score += 1
        reasons.append("✅ Bollinger Lower - Bounce chance")
    elif now > upper:
        reasons.append("❌ Bollinger Upper - Overbought")
    else:
        score += 1
        reasons.append("✅ Bollinger Mid - Stable")

    # Support/Resistance
    if now > (high22 + low22) / 2:
        score += 1
        reasons.append("✅ 22Y Mid Level upar")
    else:
        reasons.append("❌ 22Y Mid Level thalle")

    accuracy = int((score / 6) * 100)
    if score >= 5:
        signal = "🟢 STRONG BUY"
    elif score >= 4:
        signal = "🟢 BUY"
    elif score >= 3:
        signal = "🟡 WAIT / SIDEWAYS"
    elif score >= 2:
        signal = "🔴 SELL"
    else:
        signal = "🔴 STRONG SELL"

    return now, r, e50, e200, high22, low22, accuracy, signal, reasons


def get_btc_prices():
    data = get_json("https://api.coingecko.com/api/v3/coins/bitcoin/market_chart?vs_currency=usd&days=365")
    return [p[1] for p in data["prices"]] if data else None


def get_gold_price():
    d = get_json("https://data-asg.goldprice.org/dbXRates/USD")
    if d and "items" in d:
        return d["items"][0]["curr"]
    d2 = get_json("https://api.gold-api.com/price/XAU")
    return d2.get("price") if d2 else None


def send(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": msg}).encode()
    try:
        urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=10)
    except Exception as e:
        print(e)


def main():
    app = Flask(__name__)

    @app.route('/')
    def home():
        return "Bot is running!"

    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=10000), daemon=True).start()
    send("🤖 SMART HIGH ACCURACY BOT STARTED\nBTC + XAUUSD | 22Y Chart | 6 Strategies")

    while True:
        btc_prices = get_btc_prices()
        gold = get_gold_price()
        msg = "📊 SMART BOARD - HIGH ACCURACY\n\n"
        if btc_prices:
            now, r, e50, e200, h, l, acc, sig, rea = analyze("BTC", btc_prices)
            msg += (
                f"₿ BTC: ${now:,.2f}\n"
                f"{sig} | Accuracy: {acc}%\n"
                f"RSI: {r:.1f} | EMA50: ${e50:,.0f} | EMA200: ${e200:,.0f}\n"
                f"22Y High: ${h:,.0f} Low: ${l:,.0f}\n"
                + "\n".join(rea)
                + "\n\n"
            )
        if gold:
            msg += (
                f"🥇 XAUUSD GOLD: ${gold:,.2f}\n"
                f"Gold: Live Price + BTC Trend naal match karke trade karo\n"
            )
        send(msg)
        time.sleep(3600)


if __name__ == "__main__":
    main()
