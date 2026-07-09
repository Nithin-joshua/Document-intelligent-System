"""Alembic environment configuration."""

import os
import socket
from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import Base
from app.models.document import Document
from app.models.document_type import DocumentType
from app.models.audit_log import AuditLog
from app.models.user import User

target_metadata = Base.metadata

def get_database_url():
    """Use Docker hostname when available, otherwise fall back to localhost."""
    database_url = os.getenv("DATABASE_URL")
    if database_url and "@postgres:5432" in database_url:
        try:
            socket.gethostbyname("postgres")
        except socket.gaierror:
            database_url = database_url.replace("@postgres:5432", "@localhost:5432")
    return database_url


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = get_database_url() or config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    database_url = get_database_url()

    if database_url:
        connectable = engine_from_config(
            {"sqlalchemy.url": database_url},
            prefix="sqlalchemy.",
            poolclass=pool.NullPool,
        )
    else:
        connectable = engine_from_config(
            config.get_section(config.config_ini_section, {}),
            prefix="sqlalchemy.",
            poolclass=pool.NullPool,
        )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
