"""
Fetches historical OHLCV price data for NSE-listed stocks via yfinance.

This module talks to real Yahoo Finance servers and therefore requires
outbound internet access (not available inside this sandbox, which is why
`seed_demo_data.py` exists as a stand-in for development/demo purposes).
To use real data, simply run:

    python -m app.data.fetch_yfinance

It writes straight into the `stocks` and `price_history` tables.
"""
import sys
import time
from datetime import date
import pandas as pd
import yfinance as yf
from sqlalchemy.orm import Session

from app.database import SessionLocal, init_db
from app.models import Stock, PriceHistory
from app.data.nse_universe import NSE_100  # symbol -> (name, sector)


def upsert_stock(db: Session, symbol: str, name: str, sector: str) -> Stock:
    stock = db.query(Stock).filter_by(symbol=symbol).first()
    if stock is None:
        stock = Stock(symbol=symbol, name=name, sector=sector, exchange="NSE")
        db.add(stock)
        db.commit()
        db.refresh(stock)
    return stock


def fetch_prices(symbol: str, start: str, end: str) -> pd.DataFrame:
    """symbol must include the Yahoo suffix, e.g. 'RELIANCE.NS'"""
    df = yf.download(symbol, start=start, end=end, progress=False, auto_adjust=False)
    df = df.reset_index().rename(columns={
        "Date": "date", "Open": "open", "High": "high",
        "Low": "low", "Close": "close", "Volume": "volume"
    })
    return df[["date", "open", "high", "low", "close", "volume"]]


def run(start="2018-01-01", end=None, sleep_between=1.0):
    end = end or date.today().isoformat()
    init_db()
    db = SessionLocal()
    try:
        for symbol, (name, sector) in NSE_100.items():
            print(f"Fetching {symbol} ...")
            try:
                stock = upsert_stock(db, symbol, name, sector)
                df = fetch_prices(symbol, start, end)
                rows = [
                    PriceHistory(stock_id=stock.id, date=r["date"].date(), open=r["open"],
                                 high=r["high"], low=r["low"], close=r["close"], volume=r["volume"])
                    for _, r in df.iterrows() if pd.notna(r["close"])
                ]
                db.bulk_save_objects(rows)
                db.commit()
            except Exception as e:
                print(f"  failed: {e}", file=sys.stderr)
            time.sleep(sleep_between)  # be polite to the API
    finally:
        db.close()


if __name__ == "__main__":
    run()
