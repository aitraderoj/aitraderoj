# HALAL TRADER AI v1.0

Automated research and PAPER-trading starter for swing setups in US stocks and crypto spot markets.

## Safety boundaries
- PAPER TRADING ONLY. There is no broker order-placement module in this project.
- No exchange trading API keys are required or used.
- The asset lists in `config.yaml` are empty by default. Keep them empty until each asset is independently reviewed.
- `shariah_status: approved` is an administrative record of a manual review, NOT a fatwa or certification by this software.
- Crypto permissibility is disputed and depends on the asset and transaction structure. Seek qualified Shariah review.
- Paper results and backtests cannot guarantee future profits or Shariah compliance.

## Local installation
1. Install Python 3.11+.
2. Copy `.env.example` to `.env`.
3. Create a virtual environment and install: `pip install -r requirements.txt`.
4. Add reviewed assets to `config.yaml` only after independent review.
5. Start: `python -m app.engine`
6. Report in another terminal: `python -m app.report`

## Asset schema examples (not recommendations)
Stock:
```yaml
assets:
  stocks:
    - symbol: MSFT
      shariah_status: approved
      reviewed_on: "2026-12-05"
      reviewer: "Qualified reviewer / methodology reference"
      notes: "Document the methodology and evidence separately."
  crypto: []
```
Crypto:
```yaml
assets:
  stocks: []
  crypto:
    - symbol: BTC/USDT
      exchange: binance
      shariah_status: approved
      reviewed_on: "2026-12-05"
      reviewer: "Qualified reviewer / methodology reference"
      notes: "Spot only; no leverage, lending, derivatives or yield products."
```
Examples only: they do not assert that either asset is halal. The 90-day re-review rule is a conservative software setting, not a religious standard.

## Cloud deployment on a small Linux VPS
1. Provision a Linux VPS with Docker Compose.
2. Upload this project folder using secure file transfer or a private repository.
3. Run `cp .env.example .env`.
4. Keep exchange trading credentials out of the server. Telegram credentials are optional.
5. Keep asset lists empty until reviewed.
6. Run `docker compose up -d --build`.
7. Logs: `docker compose logs -f`.
8. Stop: `docker compose down`.

Secure the VPS with SSH keys and a firewall; update Docker/OS; back up `data/trader.sqlite3`; never expose the database publicly.

## Tests and reports
- Install pytest: `pip install pytest`
- Run: `pytest -q`
- Report: `python -m app.report`

## Known limitations
- Strategy is a simple baseline, not a proven trading edge.
- Stocks use daily bars; crypto uses 4-hour bars.
- No full walk-forward backtest, broker integration, live execution, or dashboard yet.
- Stops/targets are evaluated at sampled prices, not guaranteed fills. Gaps, fees, latency and slippage can worsen outcomes.
- Public data may be delayed, missing, rate-limited or inaccurate.
- SQLite initializes the paper balance once; remove `data/trader.sqlite3` while stopped to reset the paper account.
