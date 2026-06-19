"""Pydantic schemas used by the FastAPI routers (request validation + response shapes)."""
from datetime import date
from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class FilterRule(BaseModel):
    metric: str                       # e.g. "market_cap", "roce", "pat"
    operator: Literal["gt", "gte", "lt", "lte", "eq", "between"]
    value: float
    value2: Optional[float] = None    # used when operator == "between"


class RankingRule(BaseModel):
    metric: str
    direction: Literal["asc", "desc"] = "desc"
    weight: float = 1.0               # used when combining multiple ranks into a composite score


class BacktestConfig(BaseModel):
    start_date: date
    end_date: date
    rebalance_freq: Literal["monthly", "quarterly", "yearly"] = "quarterly"
    portfolio_size: int = Field(20, gt=0, le=200)
    position_sizing: Literal["equal", "market_cap", "metric"] = "equal"
    sizing_metric: Optional[str] = None   # required if position_sizing == "metric"
    initial_capital: float = 1_000_000
    filters: List[FilterRule] = []
    ranking: List[RankingRule] = []
    benchmark_symbol: Optional[str] = "NIFTY50"


class TradeLogRow(BaseModel):
    rebalance_date: date
    symbol: str
    name: str
    weight: float
    shares: float
    entry_price: float
    exit_price: Optional[float] = None
    period_return: Optional[float] = None


class EquityPoint(BaseModel):
    date: date
    portfolio_value: float
    benchmark_value: Optional[float] = None


class DrawdownPoint(BaseModel):
    date: date
    drawdown_pct: float


class PerformanceMetrics(BaseModel):
    cagr: float
    total_return_pct: float
    annualized_volatility: float
    sharpe_ratio: float
    max_drawdown_pct: float
    win_rate_pct: float
    num_rebalances: int
    benchmark_cagr: Optional[float] = None
    alpha: Optional[float] = None


class StockReturn(BaseModel):
    symbol: str
    name: str
    period_return_pct: float


class BacktestResult(BaseModel):
    config: BacktestConfig
    equity_curve: List[EquityPoint]
    drawdown_curve: List[DrawdownPoint]
    metrics: PerformanceMetrics
    top_winners: List[StockReturn]
    top_losers: List[StockReturn]
    portfolio_log: List[TradeLogRow]


class StockOut(BaseModel):
    symbol: str
    name: str
    sector: Optional[str] = None

    class Config:
        from_attributes = True
