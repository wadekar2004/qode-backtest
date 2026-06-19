"""
Backtest engine.

Walk-forward loop over rebalance dates:
  1. Build the point-in-time fundamentals snapshot as of the rebalance date
     (only fundamentals with reported_date <= rebalance_date are visible --
     this is the no-look-ahead guarantee).
  2. Apply filters -> ranking -> position sizing to pick the new portfolio.
  3. Hold those weights until the next rebalance date, pricing the portfolio
     daily using actual close prices (no future prices are used to decide
     today's holdings).
  4. Compound: the ending capital of one holding period becomes the starting
     capital of the next.
"""
from datetime import date
from dateutil.relativedelta import relativedelta
import pandas as pd
import numpy as np

from app.backtest.filters import apply_filters
from app.backtest.ranking import apply_ranking
from app.backtest.position_sizing import size_positions
from app.backtest import metrics as metrics_mod
from app.schemas import BacktestConfig


def _rebalance_dates(start: date, end: date, freq: str) -> list:
    step = {"monthly": relativedelta(months=1),
            "quarterly": relativedelta(months=3),
            "yearly": relativedelta(years=1)}[freq]
    dates = []
    current = start
    while current <= end:
        dates.append(current)
        current = current + step
    if dates[-1] != end:
        dates.append(end)  # final partial period close-out
    return dates


def _point_in_time_fundamentals(fundamentals_df: pd.DataFrame, as_of: date) -> pd.DataFrame:
    """
    For each stock, take the most recent fundamental row whose reported_date
    is on or before `as_of`. This is the no-look-ahead step.
    """
    visible = fundamentals_df[fundamentals_df["reported_date"] <= as_of]
    if visible.empty:
        return visible
    latest_idx = visible.sort_values("reported_date").groupby("stock_id").tail(1).index
    return visible.loc[latest_idx].set_index("stock_id")


def _prepare_price_lookup(prices_df: pd.DataFrame):
    price_work = prices_df[["stock_id", "date", "close"]].copy()
    price_work["date"] = pd.to_datetime(price_work["date"])
    price_work = price_work.sort_values(["stock_id", "date"])

    lookup = {}
    for stock_id, group in price_work.groupby("stock_id", sort=False):
        lookup[int(stock_id)] = (
            group["date"].to_numpy(dtype="datetime64[ns]"),
            group["close"].to_numpy(dtype=float),
        )
    return price_work, lookup


def _price_on_or_before(price_lookup: dict, stock_id: int, target: date):
    series = price_lookup.get(int(stock_id))
    if series is None:
        return None
    dates, closes = series
    target_ts = np.datetime64(pd.Timestamp(target), "ns")
    pos = np.searchsorted(dates, target_ts, side="right") - 1
    if pos < 0:
        return None
    return float(closes[pos])


def run_backtest(config: BacktestConfig, prices_df: pd.DataFrame, fundamentals_df: pd.DataFrame,
                  stocks_df: pd.DataFrame, benchmark_df: pd.DataFrame = None) -> dict:
    """
    prices_df: columns [stock_id, date, open, high, low, close, volume]
    fundamentals_df: columns [stock_id, period_end, reported_date, market_cap, roce, roe, pe, pb, pat, ...]
    stocks_df: columns [stock_id, symbol, name, sector]
    benchmark_df: columns [date, close]  (optional)
    """
    rebal_dates = _rebalance_dates(config.start_date, config.end_date, config.rebalance_freq)
    price_work, price_lookup = _prepare_price_lookup(prices_df)

    capital = config.initial_capital
    equity_curve = []
    portfolio_log = []
    period_returns = []
    stock_period_returns = {}  # symbol -> list of period returns, for winners/losers

    id_to_symbol = dict(zip(stocks_df["stock_id"], stocks_df["symbol"]))
    id_to_name = dict(zip(stocks_df["stock_id"], stocks_df["name"]))

    for i in range(len(rebal_dates) - 1):
        rebal_date = rebal_dates[i]
        next_rebal_date = rebal_dates[i + 1]

        pit = _point_in_time_fundamentals(fundamentals_df, rebal_date)
        if pit.empty:
            continue
        pit = pit.reset_index()  # stock_id back as column

        filtered = apply_filters(pit, config.filters)
        selected = apply_ranking(filtered, config.ranking, config.portfolio_size)
        if selected.empty:
            # No stocks passed filters this period -- hold cash, value carries forward flat
            equity_curve.append((rebal_date, capital))
            continue

        weights = size_positions(selected, config.position_sizing, config.sizing_metric)

        # Price each holding at entry and exit
        entry_prices, exit_prices, shares = {}, {}, {}
        for idx in selected.index:
            sid = selected.loc[idx, "stock_id"]
            ep = _price_on_or_before(price_lookup, sid, rebal_date)
            xp = _price_on_or_before(price_lookup, sid, next_rebal_date)
            if ep is None or ep == 0:
                continue
            entry_prices[sid] = ep
            exit_prices[sid] = xp if xp is not None else ep
            alloc = capital * weights.loc[idx]
            shares[sid] = alloc / ep

        # Build daily equity path for this holding period using available price dates
        start_ts = pd.Timestamp(rebal_date)
        end_ts = pd.Timestamp(next_rebal_date)
        period_prices = price_work[
            (price_work["date"] >= start_ts)
            & (price_work["date"] <= end_ts)
            & (price_work["stock_id"].isin(shares.keys()))
        ]

        if period_prices.empty or not shares:
            equity_curve.append((rebal_date, capital))
            equity_curve.append((next_rebal_date, capital))
        else:
            price_matrix = (
                period_prices.pivot(index="date", columns="stock_id", values="close")
                .sort_index()
                .ffill()
            )
            share_series = pd.Series(shares, dtype=float)
            for sid, entry_price in entry_prices.items():
                if sid not in price_matrix.columns:
                    price_matrix[sid] = entry_price
            price_matrix = price_matrix[list(shares.keys())].fillna(pd.Series(entry_prices))
            daily_values = price_matrix.mul(share_series, axis=1).sum(axis=1)
            equity_curve.extend((d.date(), float(v)) for d, v in daily_values.items())

        end_value = sum(shares[sid] * exit_prices[sid] for sid in shares) if shares else capital
        period_return = (end_value / capital) - 1 if capital > 0 else 0.0
        period_returns.append(period_return)

        for sid in shares:
            symbol = id_to_symbol.get(sid, str(sid))
            stock_ret = (exit_prices[sid] / entry_prices[sid]) - 1
            stock_period_returns.setdefault(symbol, []).append(stock_ret)
            portfolio_log.append({
                "rebalance_date": rebal_date,
                "symbol": symbol,
                "name": id_to_name.get(sid, symbol),
                "weight": float(weights.loc[selected[selected["stock_id"] == sid].index[0]]),
                "shares": float(shares[sid]),
                "entry_price": float(entry_prices[sid]),
                "exit_price": float(exit_prices[sid]),
                "period_return": float(stock_ret),
            })

        capital = end_value

    if not equity_curve:
        equity_curve = [(config.start_date, config.initial_capital), (config.end_date, config.initial_capital)]

    eq_df = pd.DataFrame(equity_curve, columns=["date", "portfolio_value"]).drop_duplicates("date").sort_values("date")
    eq_series = eq_df.set_index("date")["portfolio_value"]

    benchmark_series = None
    if benchmark_df is not None and not benchmark_df.empty:
        b = benchmark_df[(benchmark_df["date"] >= config.start_date) & (benchmark_df["date"] <= config.end_date)]
        b = b.sort_values("date").set_index("date")["close"]
        if len(b) > 1:
            benchmark_series = b / b.iloc[0] * config.initial_capital
            eq_df["benchmark_value"] = eq_df["date"].map(benchmark_series.to_dict())

    drawdown_series = metrics_mod.compute_drawdown_series(eq_series) * 100
    perf = metrics_mod.full_metrics(eq_series, pd.Series(period_returns), benchmark_series)

    avg_returns = {s: float(np.mean(rs)) * 100 for s, rs in stock_period_returns.items()}
    sorted_returns = sorted(avg_returns.items(), key=lambda kv: kv[1], reverse=True)
    name_lookup = dict(zip(stocks_df["symbol"], stocks_df["name"]))
    top_winners = [{"symbol": s, "name": name_lookup.get(s, s), "period_return_pct": r} for s, r in sorted_returns[:5]]
    top_losers = [{"symbol": s, "name": name_lookup.get(s, s), "period_return_pct": r} for s, r in sorted_returns[-5:]][::-1]

    return {
        "equity_curve": [
            {"date": d, "portfolio_value": float(v),
             "benchmark_value": float(eq_df.set_index("date")["benchmark_value"].get(d)) if "benchmark_value" in eq_df.columns and not pd.isna(eq_df.set_index("date")["benchmark_value"].get(d)) else None}
            for d, v in eq_series.items()
        ],
        "drawdown_curve": [{"date": d, "drawdown_pct": float(v)} for d, v in drawdown_series.items()],
        "metrics": perf,
        "top_winners": top_winners,
        "top_losers": top_losers,
        "portfolio_log": portfolio_log,
    }
