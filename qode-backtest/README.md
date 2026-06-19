# Qode Backtesting Framework — Equity-Based Fundamental Strategies

An end-to-end backtesting platform: a Python rebalancing/backtest engine, a normalized
MySQL schema for price + fundamental data, a FastAPI backend, and a React + Tailwind
frontend for configuring and visualizing strategies.

```
┌──────────────┐      ┌────────────────┐      ┌──────────────────────┐      ┌───────────┐
│  Data layer   │ ───▶ │     MySQL      │ ───▶ │   FastAPI backend     │ ───▶ │  React UI │
│ yfinance /    │      │ stocks         │      │ filters → ranking →   │      │  charts,  │
│ Screener      │      │ price_history  │      │ position sizing →     │      │  logs,    │
│ (or synthetic │      │ fundamentals   │      │ rebalance loop        │      │  exports  │
│  demo seeder) │      │                │      │                       │      │           │
└──────────────┘      └────────────────┘      └──────────────────────┘      └───────────┘
```

## 1. What's implemented

**Backtest engine** (`backend/app/backtest/`)
- User-defined start/end dates, rebalance frequency (monthly/quarterly/yearly)
- Configurable portfolio size (e.g. top 20)
- Position sizing: equal-weighted, market-cap-weighted, metric-weighted
- Filters applied once and re-evaluated at every rebalance: market cap range, ROCE > X,
  PAT > 0, or any other metric in the schema (`filters.py`)
- Ranking: single-metric or composite (rank-averaging across multiple metrics with
  per-metric weights and direction) (`ranking.py`)
- Initial capital input with compounding across rebalances (`engine.py`)
- **No future data leakage**: fundamentals are only used once their `reported_date`
  (≈30–45 day reporting lag, simulated realistically) is on or before the rebalance
  date — see `_point_in_time_fundamentals()` in `engine.py`

**Data layer** (`backend/app/data/`)
- `fetch_yfinance.py` — real OHLCV fetcher via the `yfinance` package
- `fetch_fundamentals.py` — real fundamentals scraper for Screener.in (requests + BeautifulSoup)
- `nse_universe.py` — 109 real NSE-listed companies across 25+ sectors
- `seed_demo_data.py` — **synthetic data generator**, used in this submission because
  the development sandbox has no outbound internet access to financial data providers.
  It populates the exact same tables, through the exact same models, that the real
  fetchers use — swap one module for the other and nothing downstream changes.

**Database** — MySQL 8, normalized into `stocks`, `price_history`, `fundamentals`
(see `docs/ARCHITECTURE.md` for the schema and indexing rationale).

**Frontend** — React + Vite + Tailwind. Strategy builder (filters, ranking, sizing,
dates) on the left; equity curve, drawdown, performance metrics, top winners/losers,
and a full portfolio log (with CSV/Excel export) on the right.

**API** — FastAPI, `POST /api/backtest/run`, `GET /api/stocks`, `GET /api/export/{csv|excel}`.

## 2. Quick start

### Prerequisites
- Python 3.11+
- Node.js 18+
- MySQL 8 (or use the provided `docker-compose.yml`)

### Option A — Docker (recommended)
```bash
docker compose up --build
```
This starts MySQL, seeds demo data, runs the API on `:8000`, and the frontend on `:5173`.

### Option B — Manual

**1. Database**
```bash
mysql -u root -p < backend/setup_mysql.sql
```
This creates the `qode_backtest` database and a `qode` user (see `setup_mysql.sql`
for credentials — change them for anything beyond local dev).

**2. Backend**
```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # DATABASE_URL points at MySQL by default

# Load data. Pick ONE:
python -m app.data.seed_demo_data        # synthetic demo data (no internet needed)
# python -m app.data.fetch_yfinance      # real OHLCV (requires internet)
# python -m app.data.fetch_fundamentals  # real fundamentals via Screener.in (requires internet)

uvicorn app.main:app --reload --port 8000
```
API docs: `http://localhost:8000/docs`

**3. Frontend**
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`. The Vite dev server proxies `/api/*` to `localhost:8000`.

## 3. Using real market data instead of the demo seed

Swap `seed_demo_data.py` for the two real fetchers once you have outbound internet
access (this sandbox didn't):

```bash
python -m app.data.fetch_yfinance        # OHLCV from Yahoo Finance
python -m app.data.fetch_fundamentals    # P&L / ratios scraped from Screener.in
```
Both write into the same `stocks` / `price_history` / `fundamentals` tables, so the
backtest engine, API, and frontend need zero changes either way.

## 4. Project structure

```
qode-backtest/
├── backend/
│   ├── app/
│   │   ├── backtest/        # engine, filters, ranking, position sizing, metrics
│   │   ├── data/             # real fetchers + synthetic seeder + universe list
│   │   ├── routers/          # /api/stocks, /api/backtest, /api/export
│   │   ├── database.py
│   │   ├── models.py         # SQLAlchemy ORM (MySQL/Postgres/SQLite-compatible)
│   │   ├── schemas.py        # Pydantic request/response models
│   │   └── main.py
│   ├── tests/                 # pytest unit tests for engine logic
│   ├── setup_mysql.sql
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── components/        # ConfigPanel, EquityCurve, DrawdownChart, MetricsCard,
│       │                       TopWinnersLosers, PortfolioLog
│       ├── App.jsx
│       └── api.js
├── docs/
│   └── ARCHITECTURE.md
└── docker-compose.yml
```

## 5. Assumptions & design notes

- **No-lookahead bias**: a fundamental snapshot is only visible to the engine once its
  `reported_date` has passed. The demo seeder simulates a realistic ~30–45 day lag
  between quarter-end and public reporting.
- **Composite ranking** averages the *rank position* (not the raw metric value) across
  metrics, so scales (e.g. PE ~15 vs market cap ~50,000 Cr) never need normalization.
- **Position sizing** always re-normalizes to sum to 1.0, even when a sizing metric is
  partially missing/negative (e.g. negative PAT) for some constituents.
- **Stocks with no surviving price/fundamental data** at a rebalance date are dropped
  from that period; the engine does not fabricate values, by design.
- The Sharpe ratio assumes a 0% risk-free rate for simplicity (kept as a single constant
  in `metrics.py` — change `RISK_FREE_RATE` if you want a different convention).
- Demo data is **synthetic** (geometric random walk with sector-specific drift/vol and
  randomized but internally consistent fundamentals) purely because this submission's
  environment couldn't reach Yahoo Finance / Screener. It exercises the entire pipeline
  identically to real data.

## 6. Tests

```bash
cd backend
pytest tests/ -v
```
Covers filters (incl. `between`), single & composite ranking, all three position-sizing
methods, and core performance metrics (CAGR, max drawdown, win rate).

## 7. Optional/bonus features implemented

- FastAPI REST API (not just a notebook/script)
- Benchmark comparison (NIFTY 50) baked into every backtest response (`alpha`,
  `benchmark_cagr`, overlaid equity curve)
- CSV and Excel export of the full result set (portfolio log, equity curve, drawdown,
  metrics, winners/losers — one sheet each in the Excel export)

Not implemented in this submission: a dedicated "strategy comparison" UI (run two
configs side by side). The API already supports this trivially — call `/api/backtest/run`
twice with different configs and diff the `metrics` objects — it just isn't wired into
the UI yet.
