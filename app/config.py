from pathlib import Path
import os, yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

def load_config():
    with open(ROOT / "config.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    for key, env, cast in [
        ("starting_capital","STARTING_CAPITAL",float),
        ("risk_per_trade","RISK_PER_TRADE",float),
        ("max_open_positions","MAX_OPEN_POSITIONS",int),
        ("max_position_fraction","MAX_POSITION_FRACTION",float),
        ("paper_fee_rate","PAPER_FEE_RATE",float),
        ("paper_slippage_rate","PAPER_SLIPPAGE_RATE",float),
        ("scan_interval_minutes","SCAN_INTERVAL_MINUTES",int)]:
        if os.getenv(env):
            cfg[key] = cast(os.getenv(env))
    return cfg
