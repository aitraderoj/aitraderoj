import pandas as pd

def add_indicators(df, cfg, market):
    minimum = cfg["minimum_bars"] if market == "stock" else 220
    if df is None or len(df) < minimum:
        return None
    d = df.copy()
    s = cfg["strategy"]
    d["sma20"] = d.close.rolling(s["pullback_sma"]).mean()
    d["sma50"] = d.close.rolling(s["medium_sma"]).mean()
    d["sma200"] = d.close.rolling(s["trend_sma"]).mean()
    delta = d.close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/s["rsi_period"], adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/s["rsi_period"], adjust=False).mean()
    rs = gain / loss.replace(0, float("nan"))
    d["rsi"] = 100 - 100/(1+rs)
    tr = pd.concat([d.high-d.low, (d.high-d.close.shift()).abs(),
                    (d.low-d.close.shift()).abs()], axis=1).max(axis=1)
    d["atr"] = tr.rolling(14).mean()
    d["vol_avg20"] = d.volume.rolling(20).mean()
    return d.dropna()

def evaluate(df, cfg, market):
    d = add_indicators(df, cfg, market)
    if d is None or len(d) < 2:
        return {"decision":"SKIP","score":0.0,"reason":"Insufficient market history"}
    x = d.iloc[-1]
    s = cfg["strategy"]
    close = float(x.close)
    checks = [
        close > float(x.sma200) and float(x.sma50) > float(x.sma200),
        abs(close/float(x.sma20)-1) <= s["max_distance_from_sma20_pct"],
        s["rsi_min"] <= float(x.rsi) <= s["rsi_max"],
        float(x.volume) >= 0.5*float(x.vol_avg20) if x.vol_avg20 else False
    ]
    score = sum(checks)/4
    if all(checks):
        stop = close - s["stop_atr_multiple"]*float(x.atr)
        if stop <= 0 or stop >= close:
            return {"decision":"SKIP","score":score,"reason":"Invalid ATR stop"}
        return {"decision":"BUY_CANDIDATE","score":score,"price":close,"stop":stop,
                "target":close+s["reward_risk"]*(close-stop),
                "reason":"Trend + pullback + RSI + volume conditions met"}
    labels = ["trend","pullback","RSI","volume"]
    return {"decision":"SKIP","score":score,
            "reason":"Failed: "+", ".join(n for n,ok in zip(labels,checks) if not ok)}
