# app/db/session.py
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import OperationalError
from contextlib import contextmanager
import time

from app.core.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger("db")

# ---------------------------------------------------------------------------
# Engine Creation
# ---------------------------------------------------------------------------
DATABASE_URL = settings.resolved_database_url

connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    # SQLite requires check_same_thread
    connect_args["check_same_thread"] = False
    engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False)
else:
    # Postgres / others
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
        pool_timeout=30,
        echo=False
    )

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# ---------------------------------------------------------------------------
# Log Slow Queries
# ---------------------------------------------------------------------------
@event.listens_for(engine, "before_cursor_execute")
def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    context._query_start_time = time.time()


@event.listens_for(engine, "after_cursor_execute")
def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    duration_ms = (time.time() - context._query_start_time) * 1000
    if duration_ms > 200:
        logger.warning(
            "Slow query detected",
            extra={"duration_ms": round(duration_ms, 2), "statement": statement[:200]},
        )

# ---------------------------------------------------------------------------
# Retry Decorator
# ---------------------------------------------------------------------------
def db_retry(retries: int = 3, delay: float = 0.5):
    def decorator(func):
        def wrapper(*args, **kwargs):
            attempts = 0
            while True:
                try:
                    return func(*args, **kwargs)
                except OperationalError as e:
                    attempts += 1
                    if attempts > retries:
                        logger.error("DB operation failed after retries", extra={"error": str(e)})
                        raise
                    logger.warning(f"Retrying DB operation ({attempts}/{retries})...")
                    time.sleep(delay)
        return wrapper
    return decorator

# ---------------------------------------------------------------------------
# Context Manager
# ---------------------------------------------------------------------------
@contextmanager
def db_session() -> Session:
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

# ---------------------------------------------------------------------------
# FastAPI Dependency
# ---------------------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
