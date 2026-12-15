"""Database engine, session factory, and dependency injection for FastAPI.

When ``DATABASE_URL`` env-var is set (e.g. in Docker), PostgreSQL is used.
Otherwise falls back to a local SQLite file for easy local development.
"""

import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv("DATABASE_URL", "")

if not DATABASE_URL:
    # Fallback: SQLite for local development (no Postgres needed)
    _db_path = Path(__file__).resolve().parent.parent.parent / "data" / "learnpilot.db"
    DATABASE_URL = f"sqlite:///{_db_path}"

connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency — yields a DB session and closes it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
