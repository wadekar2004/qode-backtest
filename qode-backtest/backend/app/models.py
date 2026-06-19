"""
Normalized relational schema.

stocks              -- master list of listed companies (1 row per company)
price_history        -- daily OHLCV, FK -> stocks, indexed on (stock_id, date)
fundamentals          -- quarterly/annual fundamental snapshots, FK -> stocks,
                         indexed on (stock_id, period_end)

Keeping price and fundamental data in separate tables (rather than one wide
table) lets each grow independently, keeps daily price inserts narrow/fast,
and avoids repeating slow-changing fundamental fields on every price row.
"""
from sqlalchemy import (
    Column, Integer, String, Float, Date, ForeignKey, UniqueConstraint, Index
)
from sqlalchemy.orm import relationship
from app.database import Base


class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(32), unique=True, nullable=False, index=True)   # e.g. "RELIANCE.NS"
    name = Column(String(128), nullable=False)
    sector = Column(String(64), index=True)
    exchange = Column(String(16), default="NSE")

    prices = relationship("PriceHistory", back_populates="stock", cascade="all, delete-orphan")
    fundamentals = relationship("Fundamental", back_populates="stock", cascade="all, delete-orphan")


class PriceHistory(Base):
    __tablename__ = "price_history"

    id = Column(Integer, primary_key=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    date = Column(Date, nullable=False)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float, nullable=False)
    volume = Column(Float)

    stock = relationship("Stock", back_populates="prices")

    __table_args__ = (
        UniqueConstraint("stock_id", "date", name="uq_price_stock_date"),
        Index("ix_price_stock_date", "stock_id", "date"),
    )


class Fundamental(Base):
    """
    One row per company per reporting period (quarterly).
    period_end = the fiscal period the figures belong to.
    reported_date = when the figures actually became public (used to avoid
    look-ahead bias -- the backtest engine only ever uses a fundamental row
    once `reported_date <= as_of_date`).
    """
    __tablename__ = "fundamentals"

    id = Column(Integer, primary_key=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    period_end = Column(Date, nullable=False)
    reported_date = Column(Date, nullable=False)

    # P&L
    revenue = Column(Float)
    pat = Column(Float)            # Profit After Tax
    ebitda = Column(Float)

    # Balance sheet
    total_assets = Column(Float)
    total_debt = Column(Float)
    net_worth = Column(Float)

    # Cash flow
    operating_cash_flow = Column(Float)
    free_cash_flow = Column(Float)

    # Ratios / valuation (some are derived & stored for query speed)
    market_cap = Column(Float)        # in INR Cr
    roce = Column(Float)              # %
    roe = Column(Float)               # %
    pe = Column(Float)
    pb = Column(Float)
    debt_to_equity = Column(Float)
    eps = Column(Float)

    stock = relationship("Stock", back_populates="fundamentals")

    __table_args__ = (
        UniqueConstraint("stock_id", "period_end", name="uq_fund_stock_period"),
        Index("ix_fund_stock_period", "stock_id", "period_end"),
        Index("ix_fund_reported_date", "reported_date"),
    )
