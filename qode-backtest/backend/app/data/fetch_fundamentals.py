"""
Fetches fundamental data (P&L, Balance Sheet, Cash Flow, ratios) by scraping
Screener.in company pages.

Screener.in renders most of its tables server-side in plain HTML tables,
which makes it scrapeable with requests + pandas.read_html / BeautifulSoup.
This is a real, runnable scraper -- it just requires outbound internet
access (blocked in this sandbox), so `seed_demo_data.py` substitutes for it
during local development/demo.

Usage:
    python -m app.data.fetch_fundamentals
"""
import re
import sys
import time
from datetime import date
import requests
from bs4 import BeautifulSoup
import pandas as pd
from sqlalchemy.orm import Session

from app.database import SessionLocal, init_db
from app.models import Stock, Fundamental
from app.data.nse_universe import NSE_100

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; QodeBacktestBot/1.0)"}


def screener_url(symbol_without_suffix: str) -> str:
    return f"https://www.screener.in/company/{symbol_without_suffix}/consolidated/"


def _clean_number(text: str):
    text = text.replace(",", "").replace("%", "").strip()
    text = text.replace("\u2013", "-")
    try:
        return float(text)
    except ValueError:
        return None


def parse_ratios_and_quarters(html: str) -> dict:
    """
    Pulls the top-level ratio strip (Market Cap, ROCE, ROE, P/E, etc.) and the
    most recent quarterly P&L row (Sales, Net Profit) from a Screener company page.
    Screener's DOM changes occasionally -- this targets the stable `#top-ratios`
    list and the `Quarterly Results` table, with graceful fallbacks to None.
    """
    soup = BeautifulSoup(html, "html.parser")
    result = {}

    ratios_list = soup.select("#top-ratios li")
    for li in ratios_list:
        name_el = li.select_one(".name")
        val_el = li.select_one(".value")
        if not name_el or not val_el:
            continue
        key = name_el.get_text(strip=True).lower()
        val = _clean_number(val_el.get_text(strip=True))
        if "market cap" in key:
            result["market_cap"] = val
        elif "roce" in key:
            result["roce"] = val
        elif key == "roe" or "return on equity" in key:
            result["roe"] = val
        elif key in ("stock p/e", "p/e"):
            result["pe"] = val
        elif "book value" in key:
            result["book_value"] = val

    # Latest quarter P&L
    quarter_table = soup.find("section", {"id": "quarters"})
    if quarter_table:
        try:
            df = pd.read_html(str(quarter_table))[0]
            df = df.set_index(df.columns[0])
            last_col = df.columns[-1]
            sales_row = df.loc[df.index.str.contains("Sales", case=False, na=False)]
            profit_row = df.loc[df.index.str.contains("Net Profit", case=False, na=False)]
            if not sales_row.empty:
                result["revenue"] = _clean_number(str(sales_row[last_col].iloc[0]))
            if not profit_row.empty:
                result["pat"] = _clean_number(str(profit_row[last_col].iloc[0]))
        except Exception:
            pass

    return result


def fetch_one(symbol_without_suffix: str) -> dict:
    resp = requests.get(screener_url(symbol_without_suffix), headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return parse_ratios_and_quarters(resp.text)


def run():
    init_db()
    db: Session = SessionLocal()
    try:
        for symbol, (name, sector) in NSE_100.items():
            bare = symbol.replace(".NS", "")
            print(f"Scraping fundamentals for {bare} ...")
            try:
                data = fetch_one(bare)
                stock = db.query(Stock).filter_by(symbol=symbol).first()
                if stock is None:
                    stock = Stock(symbol=symbol, name=name, sector=sector, exchange="NSE")
                    db.add(stock)
                    db.commit()
                    db.refresh(stock)

                fund = Fundamental(
                    stock_id=stock.id,
                    period_end=date.today(),
                    reported_date=date.today(),
                    revenue=data.get("revenue"),
                    pat=data.get("pat"),
                    market_cap=data.get("market_cap"),
                    roce=data.get("roce"),
                    roe=data.get("roe"),
                    pe=data.get("pe"),
                )
                db.add(fund)
                db.commit()
            except Exception as e:
                print(f"  failed: {e}", file=sys.stderr)
            time.sleep(2)  # polite scraping delay
    finally:
        db.close()


if __name__ == "__main__":
    run()
