"""Document Type database model."""

from sqlalchemy import Column, Integer, String, JSON
from app.database import Base

class DocumentType(Base):
    """Database table mapping for 'document_types' config profiles."""

    __tablename__ = "document_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    code = Column(String, unique=True, nullable=False, index=True)
    description = Column(String, nullable=True)
    
    # Prompt template for extraction instructions
    prompt_template = Column(String, nullable=False)
    
    # Expected structured JSON schema to match against (e.g. required types or key lists)
    schema_json = Column(JSON, nullable=True)
    
    # Custom rule engine patterns, required fields checks, bounds
    validation_rules = Column(JSON, nullable=True)
