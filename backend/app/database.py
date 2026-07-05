"""Database connection and session helpers."""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker


DATABASE_URL = os.getenv("DATABASE_URL")


# Create one shared engine for the application.
engine = create_engine(DATABASE_URL)


# Give each request its own database session.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Base class for all SQLAlchemy models.
Base = declarative_base()


def get_db():
    """
    Purpose:
        Yield a database session for the current request.
    Inputs:
        None.
    Outputs:
        - Session: SQLAlchemy session instance yielded for request duration.
    """
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
