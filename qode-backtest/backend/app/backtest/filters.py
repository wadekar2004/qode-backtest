"""
Filtering system.

Filters are evaluated against the fundamental snapshot that was valid (i.e.
already publicly reported) as of each rebalance date. They are defined once
by the user and re-applied at every rebalance against that rebalance's point-
in-time data -- this is what the assignment calls "applied once at the
beginning, used for every rebalance": the *rule* is fixed, but the universe
it produces can differ each time as fundamentals change.
"""
from typing import List
import pandas as pd
from app.schemas import FilterRule

OPERATORS = {
    "gt": lambda s, v, v2: s > v,
    "gte": lambda s, v, v2: s >= v,
    "lt": lambda s, v, v2: s < v,
    "lte": lambda s, v, v2: s <= v,
    "eq": lambda s, v, v2: s == v,
    "between": lambda s, v, v2: (s >= v) & (s <= v2),
}


def apply_filters(df: pd.DataFrame, filters: List[FilterRule]) -> pd.DataFrame:
    """
    df: one row per stock, point-in-time fundamentals as of the rebalance date.
    Returns the filtered subset. Missing/NaN values for a filtered metric are
    dropped (a stock can't pass a filter on data it doesn't have).
    """
    if not filters:
        return df

    mask = pd.Series(True, index=df.index)
    for rule in filters:
        if rule.metric not in df.columns:
            raise ValueError(f"Unknown filter metric: {rule.metric}")
        col = df[rule.metric]
        valid = col.notna()
        rule_mask = OPERATORS[rule.operator](col, rule.value, rule.value2)
        mask &= (valid & rule_mask)

    return df[mask]
