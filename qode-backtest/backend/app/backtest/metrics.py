"""Performance analytics computed from the daily equity curve."""
import numpy as np
import pandas as pd

TRADING_DAYS_PER_YEAR = 252
RISK_FREE_RATE = 0.0  # could be parameterized; kept simple/explicit


def compute_drawdown_series(equity: pd.Series) -> pd.Series:
    running_max = equity.cummax()
    return (equity / running_max) - 1.0


def cagr(equity: pd.Series) -> float:
    if len(equity) < 2 or equity.iloc[0] <= 0:
        return 0.0
    days = (equity.index[-1] - equity.index[0]).days
    years = days / 365.25
    if years <= 0:
        return 0.0
    return (equity.iloc[-1] / equity.iloc[0]) ** (1 / years) - 1


def annualized_volatility(daily_returns: pd.Series) -> float:
    if daily_returns.std() is None or len(daily_returns) < 2:
        return 0.0
    return float(daily_returns.std() * np.sqrt(TRADING_DAYS_PER_YEAR))


def sharpe_ratio(daily_returns: pd.Series) -> float:
    vol = annualized_volatility(daily_returns)
    if vol == 0:
        return 0.0
    ann_return = daily_returns.mean() * TRADING_DAYS_PER_YEAR
    return float((ann_return - RISK_FREE_RATE) / vol)


def max_drawdown(equity: pd.Series) -> float:
    dd = compute_drawdown_series(equity)
    return float(dd.min()) if len(dd) else 0.0


def win_rate(period_returns: pd.Series) -> float:
    if len(period_returns) == 0:
        return 0.0
    return float((period_returns > 0).mean() * 100)


def full_metrics(equity: pd.Series, period_returns: pd.Series, benchmark_equity: pd.Series = None) -> dict:
    daily_returns = equity.pct_change().dropna()
    result = {
        "cagr": cagr(equity),
        "total_return_pct": float((equity.iloc[-1] / equity.iloc[0] - 1) * 100) if len(equity) > 1 else 0.0,
        "annualized_volatility": annualized_volatility(daily_returns),
        "sharpe_ratio": sharpe_ratio(daily_returns),
        "max_drawdown_pct": max_drawdown(equity) * 100,
        "win_rate_pct": win_rate(period_returns),
        "num_rebalances": int(len(period_returns)),
        "benchmark_cagr": None,
        "alpha": None,
    }
    if benchmark_equity is not None and len(benchmark_equity) > 1:
        b_cagr = cagr(benchmark_equity)
        result["benchmark_cagr"] = b_cagr
        result["alpha"] = result["cagr"] - b_cagr
    return result
