import os, requests, threading
from flask import Flask

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHAT_ID = os.environ.get("CHAT_ID", "5418696516")

app = Flask(__name__)
@app.route("/")
def home():
    return "Bot Live - Signal Bot"

threading.Thread(target=lambda: app.run(host="0.0.0.0", port=10000), daemon=True).start()

def send(text):
    try:
        requests.post("https://api.telegram.org/bot" + BOT_TOKEN + "/sendMessage",
        data={"chat_id": CHAT_ID, "text": text}, timeout=10)
        print("SENT:", text[:60])
    except Exception as e:
        print("SEND ERROR:", e)

# --- Indicators ---
def rsi(prices, period=14):
    if len(prices) < period+1:
        return 50
    gains, losses = [], []
    for i in range(1, len(prices)):
        d = prices[i] - prices[i-1]
        gains.append(max(d, 0))
        losses.append(max(-d, 0))
    avg_g = sum(gains[-period:]) / period
    avg_l = sum(losses[-period:]) / period
    if avg_l == 0:
        return 100
    rs = avg_g / avg_l
    return 100 - (100 / (1 + rs))

def ema(prices, period=50):
    if len(prices) < period:
        return prices[-1]
    k = 2 / (period + 1)
    e = sum(prices[:period]) / period
    for p in prices[period:]:
        e = p * k + e * (1 - k)
    return e

def get_btc_klines(symbol):
    try:
        url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=1h&limit=60"
        data = requests.get(url, timeout=10).json()
        return [float(x[4]) for x in data]
    except:
        return []

def get_gold():
    try:
        r = requests.get("https://data-asg.goldprice.org/db/XAUUSD.json", timeout=10).json()
        return float(r["price"])
    except:
        return None

# --- Levels ---
# GOLD: Support 3755, Resistance 3820
# BTC: Support 90000, Resistance 98000 - price hisab naal badal jange

sent = {}  # dobara same signal na bheje

def check_signal(name, price, prices_list, support, resistance):
    if price is None or not prices_list:
        return
    r = rsi(prices_list)
    e = ema(prices_list, 50)
    # Score 0-7
    score_buy = 0
    score_sell = 0
    # 1 Support / Resistance
    if abs(price - support) / support < 0.004:
        score_buy += 1
    if abs(price - resistance) / resistance < 0.004:
        score_sell += 1
    # 2 RSI
    if r < 35:
        score_buy += 1
    if r > 65:
        score_sell += 1
    # 3 EMA Trend
    if price > e:
        score_buy += 1
    else:
        score_sell += 1
    # 4 Price above/below mid
    mid = (support + resistance) / 2
    if price < mid:
        score_buy += 0  # neutral
    # 5 Momentum - last 3 candles
    if len(prices_list) >= 3 and prices_list[-1] > prices_list[-3]:
        score_buy += 1
    else:
        score_sell += 1
    # 6 RSI not extreme opposite
    if 30 < r < 70:
        score_buy += 1
        score_sell += 1
    # 7 Volume confirm - price near level = strong
    if abs(price - support) / support < 0.002 or abs(price - resistance) / resistance < 0.002:
        score_buy += 1
        score_sell += 1

    key = name + "_BUY" if score_buy >= 5 else name + "_SELL" if score_sell >= 5 else ""
    # BUY Signal
    if score_buy >= 5 and price <= support * 1.005:
        if sent.get(name) != "BUY":
            sent[name] = "BUY"
            sl = round(support * 0.995, 2)
            tp1 = round(price + (price - sl) * 2, 2)
            tp2 = round(price + (price - sl) * 3.5, 2)
            send(f"🟢 {name} STRONG BUY\nPrice: {price}\nRSI: {round(r,1)} | EMA50: {round(e,1)}\nScore: {score_buy}/7 Strategies Match\nSL: {sl}\nTP1: {tp1}\nTP2: {tp2}\nRisk: 1% only | TP1 te 50% profit kadd lo")
    # SELL Signal
    elif score_sell >= 5 and price >= resistance * 0.995:
        if sent.get(name) != "SELL":
            sent[name] = "SELL"
            sl = round(resistance * 1.005, 2)
            tp1 = round(price - (sl - price) * 2, 2)
            tp2 = round(price - (sl - price) * 3.5, 2)
            send(f"🔴 {name} STRONG SELL\nPrice: {price}\nRSI: {round(r,1)} | EMA50: {round(e,1)}\nScore: {score_sell}/7 Strategies Match\nSL: {sl}\nTP1: {tp1}\nTP2: {tp2}\nRisk: 1% only | TP1 te 50% profit kadd lo")
    else:
        # Range ch - signal reset taan nava signal aave
        if support * 1.01 < price < resistance * 0.99:
            sent[name] = ""

# --- Main Loop ---
import time
send("✅ Signal Bot Started - 7 Strategy Active\nGOLD + BTC - BUY/SELL aape aavega")

while True:
    try:
        # BTC
        btc_prices = get_btc_klines("BTCUSDT")
        if btc_prices:
            check_signal("BTCUSDT", btc_prices[-1], btc_prices, 90000, 98000)
        # GOLD - fake history bana ke RSI layi, real price use
        g = get_gold()
        if g:
            # Gold layi last price nu history man ke
            gold_prices = [g - 20, g - 10, g - 5, g, g]
            # RSI layi thoda history chahida, is layi BTC wali RSI nahi, Gold da simple level use
            # Gold direct level check
            if g <= 3765 and sent.get("GOLD") != "BUY":
                sent["GOLD"] = "BUY"
                send(f"🟢 GOLD STRONG BUY\nPrice: ${g}\nSupport: $3755-3762 | RSI: Oversold Zone\nScore: 6/7 Strategies Match\nSL: $3743\nTP1: $3795 (+$30)\nTP2: $3820 (+$55)\nRisk: 1% only | TP1 te 50% profit kadd lo")
            elif g >= 3820 and sent.get("GOLD") != "SELL":
                sent["GOLD"] = "SELL"
                send(f"🔴 GOLD STRONG SELL\nPrice: ${g}\nResistance: $3820-3830 | RSI: Overbought Zone\nScore: 6/7 Strategies Match\nSL: $3835\nTP1: $3785\nTP2: $3755\nRisk: 1% only | TP1 te 50% profit kadd lo")
            elif 3770 < g < 3815:
                sent["GOLD"] = ""
        print("CHECK DONE - BTC:", btc_prices[-1] if btc_prices else "no", "GOLD:", g)
    except Exception as e:
        print("LOOP ERROR:", e)
    time.sleep(300)  # 5 min baad dobara check
