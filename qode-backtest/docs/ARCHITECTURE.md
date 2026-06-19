# Architecture

## Data flow

```
[yfinance / Screener.in]  --or-->  [seed_demo_data.py]
            │                              │
            └──────────────┬───────────────┘
                            ▼
                    MySQL (qode_backtest)
            stocks ── price_history
                   └─ fundamentals
                            │
                            ▼
                  FastAPI (app/main.py)
        /api/stocks   /api/backtest/run   /api/export/*
                            │
                            ▼
                  React frontend (Vite)
     ConfigPanel → EquityCurve / DrawdownChart / MetricsRow /
                   TopWinnersLosers / PortfolioLog
```

## Database schema

Three normalized tables, chosen so price ingestion (high write volume, narrow rows)
and fundamentals (low write volume, wide rows) don't compete for the same table, and
so neither needs to repeat the other's slow/fast-changing fields.

```sql
stocks
  id              INT PK
  symbol          VARCHAR(32) UNIQUE   -- e.g. 'RELIANCE.NS'
  name            VARCHAR(128)
  sector          VARCHAR(64)  INDEX
  exchange        VARCHAR(16)

price_history
  id              INT PK
  stock_id        INT FK -> stocks.id
  date            DATE
  open, high, low, close, volume   FLOAT
  UNIQUE (stock_id, date)
  INDEX (stock_id, date)              -- fast range scans per stock

fundamentals
  id              INT PK
  stock_id        INT FK -> stocks.id
  period_end      DATE                 -- which quarter the figures describe
  reported_date   DATE                 -- when they became public (no-lookahead key)
  revenue, pat, ebitda, total_assets, total_debt, net_worth,
  operating_cash_flow, free_cash_flow,
  market_cap, roce, roe, pe, pb, debt_to_equity, eps   FLOAT
  UNIQUE (stock_id, period_end)
  INDEX (stock_id, period_end)
  INDEX (reported_date)                -- fast "what was known as of date X" scans
```

`DATABASE_URL` is the only thing that changes to swap MySQL for Postgres or SQLite —
SQLAlchemy's dialect layer handles the rest; no model or query code is database-specific.

## Backtest engine walk-forward loop

1. Compute rebalance dates between `start_date` and `end_date` at the chosen frequency.
2. For each rebalance date `t`:
   a. Build the **point-in-time fundamentals** snapshot: for every stock, take its most
      recent fundamental row with `reported_date <= t`. This is the single mechanism
      that prevents look-ahead bias — a stock's Q2 numbers can't influence a rebalance
      that happens before Q2 was actually reported.
   b. Apply `filters` (market cap range, ROCE/PAT thresholds, etc.) to that snapshot.
   c. Apply `ranking` (single metric, or a composite of multiple rank-weighted metrics)
      and keep the top `portfolio_size`.
   d. Apply `position_sizing` (equal / market-cap / metric-weighted) to get portfolio
      weights summing to 1.0.
   e. Allocate the *current* capital (compounded from the prior period) across those
      weights at entry prices, mark-to-market daily using actual closes until the next
      rebalance date, then realize P&L at exit prices.
3. Capital compounds: `capital_{t+1} = capital_t * (1 + period_return_t)`.
4. The full daily equity path, drawdown series, and per-rebalance trade log are returned
   alongside summary metrics (CAGR, Sharpe, max drawdown, win rate, alpha vs NIFTY 50).

## Frontend component map

- `ConfigPanel` — strategy builder: dates, rebalance frequency, portfolio size, dynamic
  filter rows, dynamic ranking rows (with direction + weight), position sizing.
- `EquityCurve` — strategy vs NIFTY 50, area + dashed benchmark line.
- `DrawdownChart` — filled drawdown area.
- `MetricsCard` — tile row (CAGR, total return, Sharpe, max DD, volatility, win rate,
  rebalance count, alpha).
- `TopWinnersLosers` — bar-style ranked lists of best/worst average per-period returns.
- `PortfolioLog` — full per-rebalance, per-stock trade table with CSV/Excel export links.

## Why synthetic data in this submission

The development environment this was built in has no outbound network access to
financial data providers (Yahoo Finance, Screener.in, NSE, etc.) — only package
registries (PyPI, npm) are reachable. `seed_demo_data.py` generates statistically
reasonable OHLCV (geometric random walk with sector-specific drift/volatility) and
quarterly fundamentals (correlated with price, sector-typical ROCE/PE ranges, a
realistic reporting lag) for the same 109-company universe the real fetchers target.
It writes through the identical SQLAlchemy models, so switching to live data is a
one-line change (which script you run), not a refactor.
