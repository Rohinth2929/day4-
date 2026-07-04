"""
SQLAlchemy engine + session setup.

This module is the single source of truth for how the app talks to MySQL.
Every model imports `Base` from here; every route gets a session through
the `get_db` dependency instead of creating one itself.
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # checks a connection is still alive before reusing it
    pool_recycle=3600,   # recycle connections older than 1h (MySQL default wait_timeout safety)
    echo=False,          # set True locally if you want to see every SQL statement
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Every model in app/models/ inherits from this."""
    pass


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that yields a database session and guarantees it's
    closed afterwards, even if the request raises an exception.

    Usage in a route:
        def my_route(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
