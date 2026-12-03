"""Database setup (SQLAlchemy).

SQLite is used now because it needs zero setup. All access goes through
SQLAlchemy models, so moving to PostgreSQL later only means changing
DATABASE_URL in .env.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import DATABASE_URL

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    """FastAPI dependency: one DB session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create tables if they do not exist yet."""
    from . import models  # noqa: F401  (import registers the tables)

    Base.metadata.create_all(bind=engine)
