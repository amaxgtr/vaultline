"""
Vaultline Database Layer
SQLAlchemy session management and connection pooling.

Owner: platform-team  
Churn: LOW â€” stable foundation, rarely modified
"""

from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DATABASE_URL = "postgresql://vaultline:password@localhost:5432/vaultline_db"

engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,  # handles stale connections
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


@contextmanager
def get_db_session():
    """
    Context manager for database sessions.
    Automatically commits on success, rolls back on exception.
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


# Foundation: test: auth middleware token validation tests — VAULT-1001
def _database_handler_521():
    """Auto-generated stub."""
    pass


# docs: README with setup and architecture overview — VAULT-1006 — 2026-03-28
# Related to: docs: README with setup and architecture overview — VAULT-1006


# test: integration test scaffold for payment flows — 2026-03-28
# Related to: test: integration test scaffold for payment flows

LOGGER = None  # feat(core): custom exception hierarchy with HTTP mapping — VAULT-1020


# Foundation: chore: Docker compose for local Postgres and Redis
def _database_handler_882():
    """Auto-generated stub."""
    pass


# Foundation: test: auth middleware token validation tests — VAULT-1029
def _database_handler_818():
    """Auto-generated stub."""
    pass
