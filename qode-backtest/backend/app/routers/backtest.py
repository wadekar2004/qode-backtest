import os
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models import Stock, PriceHistory, Fundamental
from app.schemas import BacktestConfig, BacktestResult
from app.backtest.engine import run_backtest

router = APIRouter(prefix="/api/backtest", tags=["backtest"])

# Cache the last result in-memory so the /export endpoint can reuse it without
# re-running the backtest. Fine for a single-user demo app; swap for a
# per-session store (Redis, DB table) for multi-user production use.
_LAST_RESULT_CACHE = {"result": None, "config": None}


def _load_dataframes(db: Session):
    stocks = pd.read_sql(db.query(Stock).statement, db.bind)
    stocks = stocks.rename(columns={"id": "stock_id"})

    prices = pd.read_sql(db.query(PriceHistory).statement, db.bind)
    prices["date"] = pd.to_datetime(prices["date"]).dt.date

    fundamentals = pd.read_sql(db.query(Fundamental).statement, db.bind)
    fundamentals["period_end"] = pd.to_datetime(fundamentals["period_end"]).dt.date
    fundamentals["reported_date"] = pd.to_datetime(fundamentals["reported_date"]).dt.date

    benchmark = None
    if os.path.exists("nifty50_benchmark.csv"):
        benchmark = pd.read_csv("nifty50_benchmark.csv")
        benchmark["date"] = pd.to_datetime(benchmark["date"]).dt.date

    return stocks, prices, fundamentals, benchmark


@router.post("/run", response_model=BacktestResult)
def run(config: BacktestConfig, db: Session = Depends(get_db)):
    if config.start_date >= config.end_date:
        raise HTTPException(400, "start_date must be before end_date")

    stocks, prices, fundamentals, benchmark = _load_dataframes(db)
    if stocks.empty:
        raise HTTPException(400, "No stock data loaded. Run the data seed/fetch script first.")

    try:
        raw = run_backtest(config, prices, fundamentals, stocks, benchmark)
    except ValueError as e:
        raise HTTPException(400, str(e))

    result = BacktestResult(config=config, **raw)
    _LAST_RESULT_CACHE["result"] = result
    _LAST_RESULT_CACHE["config"] = config
    return result


def get_last_result():
    return _LAST_RESULT_CACHE["result"]
