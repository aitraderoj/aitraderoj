from app.db import connect, now
from app.risk import calculate_quantity

def get_cash():
    with connect() as con:
        return float(con.execute("SELECT balance FROM cash WHERE id=1").fetchone()["balance"])

def open_position(symbol, market, sig, cfg):
    with connect() as con:
        cash = float(con.execute("SELECT balance FROM cash WHERE id=1").fetchone()["balance"])
        if con.execute("SELECT COUNT(*) FROM positions").fetchone()[0] >= cfg["max_open_positions"]:
            return False, "Position limit reached"
        if con.execute("SELECT 1 FROM positions WHERE symbol=?", (symbol,)).fetchone():
            return False, "Already holding this symbol"
        qty = calculate_quantity(cash, sig["price"], sig["stop"], cfg)
        if qty <= 0:
            return False, "Position size is zero"
        entry = sig["price"]*(1+cfg["paper_slippage_rate"])
        fee = qty*entry*cfg["paper_fee_rate"]
        cost = qty*entry+fee
        if cost > cash:
            qty = cash/(entry*(1+cfg["paper_fee_rate"]))
            cost = qty*entry*(1+cfg["paper_fee_rate"])
            fee = qty*entry*cfg["paper_fee_rate"]
        con.execute("UPDATE cash SET balance=? WHERE id=1", (cash-cost,))
        con.execute("INSERT INTO positions VALUES(?,?,?,?,?,?,?)",
          (symbol,market,qty,entry,sig["stop"],sig["target"],now()))
        con.execute("INSERT INTO trades(symbol,market,side,quantity,price,fee,pnl,reason,timestamp) VALUES(?,?,?,?,?,?,?,?,?)",
          (symbol,market,"BUY",qty,entry,fee,None,sig["reason"],now()))
        return True, f"PAPER BUY {symbol}: qty={qty:.8f}, entry={entry:.4f}"

def manage_positions(price_lookup, cfg):
    events=[]
    with connect() as con:
        for p in con.execute("SELECT * FROM positions").fetchall():
            price = price_lookup(p["symbol"],p["market"])
            if price is None: continue
            reason = "STOP_LOSS" if price <= p["stop_price"] else ("TAKE_PROFIT" if price >= p["target_price"] else None)
            if not reason: continue
            exit_price = price*(1-cfg["paper_slippage_rate"])
            qty=p["quantity"]; fee=qty*exit_price*cfg["paper_fee_rate"]
            proceeds=qty*exit_price-fee
            pnl=(exit_price-p["entry_price"])*qty-fee
            con.execute("UPDATE cash SET balance=balance+? WHERE id=1",(proceeds,))
            con.execute("INSERT INTO trades(symbol,market,side,quantity,price,fee,pnl,reason,timestamp) VALUES(?,?,?,?,?,?,?,?,?)",
              (p["symbol"],p["market"],"SELL",qty,exit_price,fee,pnl,reason,now()))
            con.execute("DELETE FROM positions WHERE symbol=?",(p["symbol"],))
            events.append(f"{reason} {p['symbol']} at {exit_price:.4f}; realized P/L ${pnl:.2f}")
    return events
