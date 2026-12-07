cat > bot.py << 'EOF'
import urllib.request, json, time, ssl, urllib.parse
ssl._create_default_https_context = ssl._create_unverified_context
TOKEN = "8697965311:AAHza-a00deabkB0MM_i16CUAQAOIuX12Iw"
CHAT_ID = "5418696516"
def get_klines(sym):
    url = f"https://api.binance.com/api/v3/klines?symbol={sym}&interval=1m&limit=50"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
data = json.loads(urllib.request.urlopen(urllib.request.request(url)).read())
    closes = [float(x[4]) for x in data]
    vols = [float(x[5]) for x in data]
    return closes, vols
def send_telegram(msg):
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage?chat_id={CHAT_ID}&text={urllib.parse.quote(msg)}"
        urllib.request.urlopen(url, timeout=5)
    except:
        pass
def calc_rsi(prices):
    gains = 0
    losses = 0
    for i in range(1, 15):
        d = prices[-i] - prices[-i-1]
        if d > 0:
            gains += d
        else:
            losses += -d
    if losses == 0:
        return 100
    rs = (gains/14) / (losses/14)
    return 100 - (100 / (1 + rs))
def calc_ema(prices, n):
    k = 2 / (n + 1)
    ema = prices[0]
    for p in prices[1:]:
        ema = p * k + ema * (1 - k)
    return ema
def get_score(closes, vols):
    score = 0
    reasons = []
    ema9 = calc_ema(closes, 9)
    ema21 = calc_ema(closes, 21)
    if ema9 > ema21:
        score += 1
        reasons.append("EMA-UP")
    r = calc_rsi(closes)
    if 50 < r < 68:
        score += 1
        reasons.append("RSI-OK")
    elif r < 30:
        score += 1
        reasons.append("RSI-OVERSOLD")
    ema12 = calc_ema(closes, 12)
    ema26 = calc_ema(closes, 26)
    if ema12 > ema26:
        score += 1
        reasons.append("MACD-UP")
    avg = sum(closes[-20:]) / 20
    sd = (sum([(x-avg)**2 for x in closes[-20:]]) / 20) ** 0.5
    lower = avg - 2*sd
    if closes[-1] > lower and closes[-1] < avg + 2*sd:
        score += 1
        reasons.append("BB-OK")
    if vols[-1] > sum(vols[-10:-1]) / 9:
        score += 1
        reasons.append("VOL-HIGH")
    if score >= 4:
        sig = "STRONG BUY"
    elif score == 3:
        sig = "BUY"
    elif score <= 1:
        sig = "SELL"
    else:
        sig = "WAIT"
    return sig, score, r, ",".join(reasons)
print("ULTRA PRO Bot chal gaya... BTC + GOLD | Telegram ON...")
send_telegram("Bot ON ho gaya! BTC + GOLD signal aun lag gaye.")
while True:
    try:
        btc_c, btc_v = get_klines("BTCUSDT")
        gold_c, gold_v = get_klines("PAXGUSDT")
        b_sig, b_sc, b_rsi, b_re = get_score(btc_c, btc_v)
        g_sig, g_sc, g_rsi, g_re = get_score(gold_c, gold_v)
        print(f"BTC: {btc_c[-1]:.2f} | {b_sig} ({b_sc}/5) RSI:{b_rsi:.0f} [{b_re}]")
        print(f"GOLD: {gold_c[-1]:.2f} | {g_sig} ({g_sc}/5) RSI:{g_rsi:.0f} [{g_re}]")
        print("---")
        if b_sig == "STRONG BUY":
            send_telegram(f"BTC STRONG BUY! {btc_c[-1]} Score {b_sc}/5")
        if g_sig == "STRONG BUY":
            send_telegram(f"GOLD STRONG BUY! {gold_c[-1]} Score {g_sc}/5")
        time.sleep(10)
    except Exception as e:
        print("Error:", e)
        time.sleep(10)
EOF
python3 -c "import pathlib; pathlib.Path('bot.py').write_text(pathlib.Path('bot.py').read_text().replace(chr(160),' '))" && python3 bot.py
