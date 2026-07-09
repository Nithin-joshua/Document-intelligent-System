"""Database connection and session helpers."""

import os
from dotenv import load_dotenv

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

import socket

# Load environment variables
load_dotenv()

def get_database_url():
    """Use Docker hostname when available, otherwise fall back to localhost."""
    database_url = os.getenv("DATABASE_URL")
    if database_url and "@postgres:5432" in database_url:
        try:
            socket.gethostbyname("postgres")
        except socket.gaierror:
            database_url = database_url.replace("@postgres:5432", "@localhost:5432")
    return database_url

DATABASE_URL = get_database_url()

# Create one shared engine for the application.
if DATABASE_URL and DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
else:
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
