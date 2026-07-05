"""Database schema bootstrap and seeding logic."""

import logging
from sqlalchemy import inspect
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.document_type import DocumentType
from app.seed.seed_db import seed_database

logger = logging.getLogger(__name__)

def ensure_database_schema_current(engine: Engine) -> None:
    """Create database tables and auto-seed default document types if needed."""
    logger.info("Initializing schema verification...")
    # Recreate all metadata tables
    Base.metadata.create_all(bind=engine)
    
    # Check if we need to seed the default document profiles
    inspector = inspect(engine)
    if "document_types" in inspector.get_table_names():
        SessionLocal = sessionmaker(bind=engine)
        db = SessionLocal()
        try:
            count = db.query(DocumentType).count()
            if count == 0:
                logger.info("No document types found. Running auto-seeding...")
                seed_database()
            else:
                logger.info("Database already initialized with %d document types.", count)
        except Exception as e:
            logger.error("Error during auto-seeding: %s", str(e))
        finally:
            db.close()
