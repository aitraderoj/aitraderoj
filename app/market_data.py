import yfinance as yf
import ccxt
import pandas as pd

def stock_bars(symbol, period="2y", interval="1d"):
    df = yf.download(symbol, period=period, interval=interval, auto_adjust=True, progress=False)
    if df is None or df.empty:
        return None
    if getattr(df.columns, "nlevels", 1) > 1:
        df.columns = df.columns.get_level_values(0)
    df.columns = [str(c).lower().replace(" ", "_") for c in df.columns]
    cols = ["open","high","low","close","volume"]
    return df[cols].dropna().sort_index() if set(cols).issubset(df.columns) else None

def crypto_bars(symbol, exchange_id="binance", timeframe="4h", limit=500):
    cls = getattr(ccxt, exchange_id, None)
    if cls is None:
        raise ValueError("Unsupported exchange: " + exchange_id)
    ex = cls({"enableRateLimit": True})
    try:
        rows = ex.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
        if not rows:
            return None
        df = pd.DataFrame(rows, columns=["timestamp","open","high","low","close","volume"])
        df["timestamp"] = pd.to_datetime(df.timestamp, unit="ms", utc=True)
        return df.set_index("timestamp")[["open","high","low","close","volume"]].astype(float)
    finally:
        ex.close()
