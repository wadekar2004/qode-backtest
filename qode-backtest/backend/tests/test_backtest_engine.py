import pandas as pd
import numpy as np
from app.backtest.filters import apply_filters
from app.backtest.ranking import apply_ranking
from app.backtest.position_sizing import size_positions
from app.backtest import metrics as m
from app.schemas import FilterRule, RankingRule


def sample_df():
    return pd.DataFrame({
        "stock_id": [1, 2, 3, 4, 5],
        "market_cap": [2000, 8000, 12000, 500, 9000],
        "roce": [25, 10, 18, 30, 22],
        "pe": [15, 40, 20, 8, 12],
        "pat": [10, -5, 20, 1, 8],
    })


def test_filters_market_cap_and_pat():
    df = sample_df()
    rules = [FilterRule(metric="market_cap", operator="gt", value=1000),
             FilterRule(metric="pat", operator="gt", value=0)]
    out = apply_filters(df, rules)
    assert set(out["stock_id"]) == {1, 3, 5}


def test_filters_between():
    df = sample_df()
    rules = [FilterRule(metric="market_cap", operator="between", value=1000, value2=10000)]
    out = apply_filters(df, rules)
    assert set(out["stock_id"]) == {1, 2, 5}


def test_single_metric_ranking():
    df = sample_df()
    ranking = [RankingRule(metric="roce", direction="desc")]
    out = apply_ranking(df, ranking, portfolio_size=2)
    assert list(out["stock_id"]) == [4, 1]  # roce 30, 25


def test_composite_ranking():
    df = sample_df()
    ranking = [RankingRule(metric="roce", direction="desc"), RankingRule(metric="pe", direction="asc")]
    out = apply_ranking(df, ranking, portfolio_size=5)
    assert len(out) == 5
    assert out.iloc[0]["stock_id"] in (1, 4)  # best combined roce desc + pe asc


def test_equal_weighting_sums_to_one():
    df = sample_df()
    w = size_positions(df, "equal")
    assert abs(w.sum() - 1.0) < 1e-9
    assert all(abs(x - 0.2) < 1e-9 for x in w)


def test_market_cap_weighting_sums_to_one():
    df = sample_df()
    w = size_positions(df, "market_cap")
    assert abs(w.sum() - 1.0) < 1e-9
    # higher market cap -> higher weight
    assert w.loc[df["market_cap"].idxmax()] == w.max()


def test_metric_weighting():
    df = sample_df()
    w = size_positions(df, "metric", sizing_metric="roce")
    assert abs(w.sum() - 1.0) < 1e-9
    assert w.loc[df["roce"].idxmax()] == w.max()


def test_cagr_simple_doubling():
    idx = pd.date_range("2020-01-01", periods=2, freq="365D").date
    equity = pd.Series([100, 200], index=idx)
    assert abs(m.cagr(equity) - 1.0) < 0.01  # ~100% in 1 year


def test_max_drawdown():
    equity = pd.Series([100, 120, 90, 110])
    dd = m.max_drawdown(equity)
    assert abs(dd - (90 / 120 - 1)) < 1e-9


def test_win_rate():
    returns = pd.Series([0.05, -0.02, 0.01, -0.03, 0.04])
    assert m.win_rate(returns) == 60.0
