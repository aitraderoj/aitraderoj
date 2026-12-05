import time, traceback
from app.config import load_config
from app.db import init_db, connect, now
from app.market_data import stock_bars, crypto_bars
from app.strategy import evaluate
from app.shariah import shariah_gate
from app.paper import open_position, manage_positions, get_cash
from app.notify import send

def fetch(asset, market, cfg):
    if market == "stock":
        return stock_bars(asset["symbol"])
    return crypto_bars(asset["symbol"], asset.get("exchange",cfg["exchanges"]["default_crypto_exchange"]),
                       "4h", 500)

def latest_price(symbol, market, cfg):
    try:
        asset = next(a for a in cfg["assets"]["stocks" if market=="stock" else "crypto"] if a["symbol"]==symbol)
        d=fetch(asset,market,cfg)
        return float(d.close.iloc[-1]) if d is not None and not d.empty else None
    except Exception:
        return None

def scan_once(cfg):
    assets=[(a,"stock") for a in cfg["assets"]["stocks"]]+[(a,"crypto") for a in cfg["assets"]["crypto"]]
    candidates=[]
    for asset, market in assets:
        symbol=asset["symbol"]
        allowed, gate_reason=shariah_gate(asset)
        if not allowed:
            result={"decision":"REJECT_SHARIAH","score":0,"reason":gate_reason}
        else:
            try:
                bars=fetch(asset,market,cfg)
                result=evaluate(bars,cfg,market) if bars is not None else {
                    "decision":"SKIP","score":0,"reason":"No market data"}
                if result["decision"]=="BUY_CANDIDATE":
                    candidates.append((symbol,market,result))
            except Exception as exc:
                result={"decision":"DATA_ERROR","score":0,"reason":str(exc)[:180]}
        with connect() as con:
            con.execute("INSERT INTO signals(symbol,market,decision,score,reason,timestamp) VALUES(?,?,?,?,?,?)",
              (symbol,market,result["decision"],float(result["score"]),result["reason"],now()))
        print(market.upper(),symbol,result["decision"],result["reason"])
    for symbol,market,sig in candidates:
        ok,msg=open_position(symbol,market,sig,cfg)
        print(msg)
        if ok: send(msg)

def run():
    cfg=load_config()
    init_db(cfg["starting_capital"])
    print("HALAL TRADER AI — FULLY AUTOMATED PAPER MODE")
    print(f"Paper cash: ${get_cash():.2f}")
    print("LIVE ORDER EXECUTION: NOT INCLUDED / DISABLED")
    while True:
        try:
            for msg in manage_positions(lambda s,m:latest_price(s,m,cfg),cfg): send(msg)
            scan_once(cfg)
        except KeyboardInterrupt:
            print("Stopping."); break
        except Exception:
            traceback.print_exc()
        time.sleep(cfg["scan_interval_minutes"]*60)

if __name__=="__main__":
    run()
