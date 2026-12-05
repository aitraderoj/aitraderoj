from app.db import init_db, connect
from app.config import load_config

def main():
    init_db(load_config()["starting_capital"])
    with connect() as con:
        cash=con.execute("SELECT balance FROM cash WHERE id=1").fetchone()[0]
        positions=con.execute("SELECT * FROM positions").fetchall()
        trades=con.execute("SELECT * FROM trades ORDER BY id DESC LIMIT 20").fetchall()
        signals=con.execute("SELECT * FROM signals ORDER BY id DESC LIMIT 20").fetchall()
    print(f"\nPAPER CASH: ${cash:.2f}")
    print("\nOPEN POSITIONS")
    for x in positions: print(dict(x))
    print("\nRECENT TRADES")
    for x in trades: print(dict(x))
    print("\nRECENT SIGNALS")
    for x in signals: print(dict(x))

if __name__=="__main__": main()
