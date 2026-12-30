from threading import Lock

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
_schema_lock = Lock()
_schema_ready = False


class Base(DeclarativeBase):
    pass


def upgrade_account_schema(bind):
    """Add account-management fields to existing databases without resetting data."""
    columns = {
        "is_active": "BOOLEAN NOT NULL DEFAULT 1",
        "token_version": "INTEGER NOT NULL DEFAULT 0",
    }
    with bind.begin() as connection:
        inspector = inspect(connection)
        if not inspector.has_table("users"):
            return
        existing = {column["name"] for column in inspector.get_columns("users")}
        for name, definition in columns.items():
            if name in existing:
                continue
            try:
                connection.execute(
                    text(f"ALTER TABLE users ADD COLUMN {name} {definition}")
                )
            except SQLAlchemyError:
                # Another worker may have applied the same additive upgrade.
                if name not in {
                    column["name"]
                    for column in inspect(connection).get_columns("users")
                }:
                    raise


def get_db():
    global _schema_ready
    if not _schema_ready:
        with _schema_lock:
            if not _schema_ready:
                upgrade_account_schema(engine)
                _schema_ready = True
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
