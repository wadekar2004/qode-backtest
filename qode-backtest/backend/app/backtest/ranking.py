"""
Ranking system.

Supports ranking by a single metric, or a composite rank that averages the
(weighted) per-metric rank positions -- e.g. rank by ROE descending AND PE
ascending, then average the two rank numbers to get a final composite rank.
Lower composite rank = better, and the top `portfolio_size` rows are selected.
"""
from typing import List
import pandas as pd
from app.schemas import RankingRule


def apply_ranking(df: pd.DataFrame, ranking: List[RankingRule], portfolio_size: int) -> pd.DataFrame:
    if df.empty:
        return df

    if not ranking:
        # No explicit ranking rule -> just take the first N by market cap desc (sensible default)
        return df.sort_values("market_cap", ascending=False).head(portfolio_size)

    work = df.copy()
    rank_cols = []

    for i, rule in enumerate(ranking):
        if rule.metric not in work.columns:
            raise ValueError(f"Unknown ranking metric: {rule.metric}")
        ascending = rule.direction == "asc"
        col_name = f"_rank_{i}"
        # rank() with ascending=True gives rank 1 to the smallest value.
        # We want rank 1 to always mean "best", so flip ascending per direction.
        work[col_name] = work[rule.metric].rank(ascending=ascending, method="average", na_option="bottom")
        rank_cols.append((col_name, rule.weight))

    total_weight = sum(w for _, w in rank_cols) or 1.0
    work["composite_rank"] = sum(work[c] * w for c, w in rank_cols) / total_weight

    work = work.sort_values("composite_rank", ascending=True)
    return work.head(portfolio_size).drop(columns=[c for c, _ in rank_cols] + ["composite_rank"])
