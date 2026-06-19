import io
import pandas as pd
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.routers.backtest import get_last_result

router = APIRouter(prefix="/api/export", tags=["export"])


def _result_to_frames(result):
    return {
        "equity_curve": pd.DataFrame([p.model_dump() for p in result.equity_curve]),
        "drawdown_curve": pd.DataFrame([p.model_dump() for p in result.drawdown_curve]),
        "portfolio_log": pd.DataFrame([p.model_dump() for p in result.portfolio_log]),
        "metrics": pd.DataFrame([result.metrics.model_dump()]),
        "top_winners": pd.DataFrame([p.model_dump() for p in result.top_winners]),
        "top_losers": pd.DataFrame([p.model_dump() for p in result.top_losers]),
    }


@router.get("/csv")
def export_csv():
    result = get_last_result()
    if result is None:
        raise HTTPException(400, "No backtest has been run yet")
    frames = _result_to_frames(result)
    # Concatenate the portfolio log (most actionable table) as the primary CSV export
    buf = io.StringIO()
    frames["portfolio_log"].to_csv(buf, index=False)
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=portfolio_log.csv"},
    )


@router.get("/excel")
def export_excel():
    result = get_last_result()
    if result is None:
        raise HTTPException(400, "No backtest has been run yet")
    frames = _result_to_frames(result)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for sheet_name, df in frames.items():
            df.to_excel(writer, sheet_name=sheet_name[:31], index=False)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=backtest_results.xlsx"},
    )
