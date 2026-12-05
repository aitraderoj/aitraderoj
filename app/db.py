import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "trader.sqlite3"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def now():
    return datetime.now(timezone.utc).isoformat()

def init_db(starting_cash=100.0):
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS cash(id INTEGER PRIMARY KEY CHECK(id=1), balance REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS positions(
          symbol TEXT PRIMARY KEY, market TEXT, quantity REAL, entry_price REAL,
          stop_price REAL, target_price REAL, opened_at TEXT);
        CREATE TABLE IF NOT EXISTS trades(
          id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT, market TEXT, side TEXT,
          quantity REAL, price REAL, fee REAL, pnl REAL, reason TEXT, timestamp TEXT);
        CREATE TABLE IF NOT EXISTS signals(
          id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT, market TEXT,
          decision TEXT, score REAL, reason TEXT, timestamp TEXT);
        """)
        if con.execute("SELECT 1 FROM cash WHERE id=1").fetchone() is None:
            con.execute("INSERT INTO cash VALUES(1, ?)", (starting_cash,))
