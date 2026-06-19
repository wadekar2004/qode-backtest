"""Position sizing: turn a selected list of stocks into portfolio weights that sum to 1.0."""
import pandas as pd


def size_positions(df: pd.DataFrame, method: str, sizing_metric: str = None) -> pd.Series:
    """
    df: selected stocks for this rebalance (already filtered + ranked + truncated to portfolio_size)
    Returns a pd.Series of weights indexed the same as df, summing to 1.0.
    """
    n = len(df)
    if n == 0:
        return pd.Series(dtype=float)

    if method == "equal":
        return pd.Series(1.0 / n, index=df.index)

    if method == "market_cap":
        weights = df["market_cap"].clip(lower=0).fillna(0)
        if weights.sum() == 0:
            return pd.Series(1.0 / n, index=df.index)
        return weights / weights.sum()

    if method == "metric":
        if not sizing_metric or sizing_metric not in df.columns:
            raise ValueError("sizing_metric must be provided and present in data for 'metric' weighting")
        weights = df[sizing_metric].clip(lower=0).fillna(0)
        if weights.sum() == 0:
            return pd.Series(1.0 / n, index=df.index)
        return weights / weights.sum()

    raise ValueError(f"Unknown position sizing method: {method}")
