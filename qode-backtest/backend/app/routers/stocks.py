from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Stock
from app.schemas import StockOut

router = APIRouter(prefix="/api/stocks", tags=["stocks"])


@router.get("", response_model=List[StockOut])
def list_stocks(db: Session = Depends(get_db)):
    return db.query(Stock).order_by(Stock.symbol).all()


@router.get("/sectors", response_model=List[str])
def list_sectors(db: Session = Depends(get_db)):
    rows = db.query(Stock.sector).distinct().all()
    return sorted({r[0] for r in rows if r[0]})
