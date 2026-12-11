"""SQLAlchemy engine, base model, and request database session."""

import os
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    """base class for all entities"""

DATABASE_URL = os.environ.get("LIBRARY_DATABASE_URL", "sqlite:///library.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(engine)

def get_session() -> Iterator:
    with SessionLocal() as session:
        yield session
