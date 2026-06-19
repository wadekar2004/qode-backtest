"""
Synthetic data generator.

This sandbox has no outbound access to Yahoo Finance / Screener, so this
module generates statistically reasonable (not real) daily OHLCV prices and
quarterly fundamentals for the same 100+ symbol universe defined in
nse_universe.py, and loads them into the database via the *exact same*
models the real fetchers use. Swap this for fetch_yfinance.py +
fetch_fundamentals.py once the app is deployed somewhere with internet
access -- nothing else in the stack needs to change.

Run:
    python -m app.data.seed_demo_data
"""
import random
from datetime import date, timedelta
import numpy as np

from app.database import SessionLocal, init_db, engine, Base
from app.models import Stock, PriceHistory, Fundamental
from app.data.nse_universe import NSE_100

random.seed(42)
np.random.seed(42)

START_DATE = date(2018, 1, 1)
END_DATE = date(2025, 12, 31)


def business_days(start: date, end: date):
    d = start
    while d <= end:
        if d.weekday() < 5:
            yield d
        d += timedelta(days=1)


def quarter_ends(start: date, end: date):
    from dateutil.relativedelta import relativedelta
    dates = []
    d = date(start.year, ((start.month - 1) // 3) * 3 + 3, 1)
    while d <= end:
        next_month = d + relativedelta(months=1)
        qe = next_month - timedelta(days=1)
        dates.append(qe)
        d = d + relativedelta(months=3)
    return dates


def gen_price_series(start_price: float, days: list, annual_drift: float, annual_vol: float):
    n = len(days)
    daily_drift = annual_drift / 252
    daily_vol = annual_vol / np.sqrt(252)
    shocks = np.random.normal(daily_drift, daily_vol, n)
    log_prices = np.log(start_price) + np.cumsum(shocks)
    closes = np.exp(log_prices)
    opens = closes * (1 + np.random.normal(0, 0.002, n))
    highs = np.maximum(opens, closes) * (1 + np.abs(np.random.normal(0, 0.004, n)))
    lows = np.minimum(opens, closes) * (1 - np.abs(np.random.normal(0, 0.004, n)))
    volumes = np.random.lognormal(mean=13, sigma=0.6, size=n)
    return opens, highs, lows, closes, volumes


SECTOR_PROFILES = {
    # sector -> (annual_drift, annual_vol, base_roce_range, base_pe_range)
    "IT": (0.16, 0.28, (18, 35), (15, 32)),
    "Banking": (0.14, 0.30, (10, 18), (8, 22)),
    "NBFC": (0.15, 0.35, (12, 20), (15, 35)),
    "FMCG": (0.13, 0.20, (20, 45), (35, 65)),
    "Pharma": (0.12, 0.26, (12, 25), (20, 40)),
    "Automobile": (0.13, 0.32, (8, 22), (10, 30)),
    "Energy": (0.09, 0.30, (6, 16), (6, 18)),
    "Metals": (0.10, 0.40, (5, 18), (5, 16)),
    "Cement": (0.12, 0.30, (8, 18), (15, 35)),
    "Infrastructure": (0.13, 0.32, (8, 16), (15, 30)),
    "Power": (0.10, 0.22, (8, 14), (8, 16)),
    "Mining": (0.09, 0.35, (10, 25), (5, 14)),
    "Insurance": (0.14, 0.26, (10, 20), (25, 55)),
    "Consumer Durables": (0.15, 0.28, (15, 30), (35, 70)),
    "Capital Goods": (0.13, 0.30, (10, 22), (20, 45)),
    "Telecom": (0.10, 0.30, (4, 12), (20, 60)),
    "Defence": (0.20, 0.35, (12, 24), (25, 50)),
    "Chemicals": (0.14, 0.32, (12, 26), (18, 38)),
    "Auto Components": (0.12, 0.30, (10, 20), (15, 30)),
    "Retail": (0.18, 0.34, (8, 18), (40, 90)),
    "Internet": (0.10, 0.45, (-5, 8), (0, 0)),
    "Diversified": (0.12, 0.28, (8, 18), (12, 28)),
    "Healthcare": (0.16, 0.26, (12, 22), (35, 65)),
    "Aviation": (0.08, 0.45, (-5, 12), (10, 40)),
    "Travel": (0.15, 0.35, (8, 20), (25, 55)),
    "Consumer Electronics": (0.20, 0.40, (15, 30), (40, 80)),
    "Consumer Services": (0.14, 0.30, (10, 22), (30, 70)),
    "Textiles": (0.10, 0.28, (10, 20), (20, 40)),
}
DEFAULT_PROFILE = (0.12, 0.30, (8, 18), (15, 30))


def seed():
    init_db()
    db = SessionLocal()
    days = list(business_days(START_DATE, END_DATE))
    qends = quarter_ends(START_DATE, END_DATE)

    try:
        # wipe existing demo data for idempotent re-runs
        db.query(PriceHistory).delete()
        db.query(Fundamental).delete()
        db.query(Stock).delete()
        db.commit()

        for symbol, (name, sector) in NSE_100.items():
            drift, vol, roce_range, pe_range = SECTOR_PROFILES.get(sector, DEFAULT_PROFILE)
            stock = Stock(symbol=symbol, name=name, sector=sector, exchange="NSE")
            db.add(stock)
            db.commit()
            db.refresh(stock)

            start_price = float(np.random.uniform(50, 4000))
            opens, highs, lows, closes, volumes = gen_price_series(start_price, days, drift, vol)

            price_rows = [
                PriceHistory(stock_id=stock.id, date=d, open=float(o), high=float(h),
                             low=float(l), close=float(c), volume=float(v))
                for d, o, h, l, c, v in zip(days, opens, highs, lows, closes, volumes)
            ]
            db.bulk_save_objects(price_rows)

            # Build a per-quarter fundamentals trail; market cap derived from price * a
            # randomized (but stock-stable) share count so it correlates with price moves.
            shares_outstanding = np.random.uniform(5e7, 3e9)
            base_pat_margin = np.random.uniform(0.05, 0.22)
            base_revenue = np.random.uniform(500, 50000)  # INR Cr

            fund_rows = []
            for q_idx, qe in enumerate(qends):
                price_idx = min(range(len(days)), key=lambda i: abs((days[i] - qe).days))
                close_on_qe = float(closes[price_idx])
                market_cap = close_on_qe * shares_outstanding / 1e7  # INR Cr

                revenue = base_revenue * (1 + 0.02 * q_idx) * (1 + np.random.normal(0, 0.05))
                pat = revenue * base_pat_margin * (1 + np.random.normal(0, 0.15))
                roce = float(np.clip(np.random.uniform(*roce_range) + np.random.normal(0, 2), -20, 60))
                roe = float(np.clip(roce * np.random.uniform(0.8, 1.2), -20, 65))
                pe = float(np.clip(np.random.uniform(*pe_range) if pe_range[1] > 0 else 0, 0, 150))
                pb = float(np.clip(roe / 100 * pe, 0.3, 25)) if pe else 0
                debt_to_equity = float(np.clip(np.random.uniform(0.1, 1.8), 0, 3))
                eps = float(pat * 1e7 / shares_outstanding) if shares_outstanding else 0

                # Reported with a realistic ~30-45 day lag after the quarter ends
                reported_date = qe + timedelta(days=int(np.random.uniform(30, 45)))

                fund_rows.append(Fundamental(
                    stock_id=stock.id, period_end=qe, reported_date=reported_date,
                    revenue=float(revenue), pat=float(pat),
                    ebitda=float(revenue * np.random.uniform(0.12, 0.30)),
                    total_assets=float(revenue * np.random.uniform(1.5, 4)),
                    total_debt=float(revenue * debt_to_equity * 0.3),
                    net_worth=float(market_cap / max(pb, 0.5)) if pb else float(market_cap),
                    operating_cash_flow=float(pat * np.random.uniform(0.8, 1.4)),
                    free_cash_flow=float(pat * np.random.uniform(0.4, 1.1)),
                    market_cap=float(market_cap), roce=roce, roe=roe, pe=pe, pb=pb,
                    debt_to_equity=debt_to_equity, eps=eps,
                ))
            db.bulk_save_objects(fund_rows)
            db.commit()
            print(f"Seeded {symbol} ({sector}): {len(price_rows)} price rows, {len(fund_rows)} fundamental rows")

        # Synthetic NIFTY 50 benchmark series, stored as a JSON-free CSV alongside the DB
        # so the engine/router can load it without a dedicated table.
        import pandas as pd
        bench_drift, bench_vol = 0.12, 0.18
        o, h, l, c, v = gen_price_series(10000, days, bench_drift, bench_vol)
        bench_df = pd.DataFrame({"date": days, "close": c})
        bench_df.to_csv("nifty50_benchmark.csv", index=False)
        print("Wrote synthetic NIFTY50 benchmark series to nifty50_benchmark.csv")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
