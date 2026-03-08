"""Database primitives."""

from typing import Iterator

from fastapi import Request
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker


class Base(DeclarativeBase):
    """Base class for SQLAlchemy models."""


def create_db_engine(database_url: str):
    """Create a SQLAlchemy engine for the configured database."""

    connect_args = {}
    if database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    return create_engine(database_url, connect_args=connect_args, future=True)


def create_session_factory(engine):
    """Create a session factory bound to the engine."""

    return sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def init_database(engine) -> None:
    """Create tables for the current metadata."""

    Base.metadata.create_all(bind=engine)


def get_session(request: Request) -> Iterator[Session]:
    """Provide a request-scoped database session."""

    session_factory = request.app.state.session_factory
    session = session_factory()
    try:
        yield session
    finally:
        session.close()

