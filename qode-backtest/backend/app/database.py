"""
Database connection layer.

Defaults to MySQL (matches docker-compose.yml / README setup). Override with
the DATABASE_URL env var to point anywhere else, e.g.:

    export DATABASE_URL="mysql+pymysql://qode:qodepass@localhost:3306/qode_backtest"
    export DATABASE_URL="postgresql+psycopg2://user:password@localhost:5432/qode_backtest"
    export DATABASE_URL="sqlite:///./qode_backtest.db"   # zero-setup fallback

No application code needs to change -- SQLAlchemy abstracts the dialect away.
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv(
    "DATABASE_URL", "mysql+pymysql://qode:qodepass@localhost:3306/qode_backtest"
)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    # Import models so they register on Base before create_all
    from app import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
