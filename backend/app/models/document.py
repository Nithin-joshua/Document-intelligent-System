"""Document database model."""

import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Enum as SqlAlchemyEnum, Float, JSON, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base

class DocumentWorkflowStatus(str, enum.Enum):
    """Detailed stages of the generic Document processing workflow."""
    uploaded = "uploaded"
    processing = "processing"
    validation_passed = "validation_passed"
    validation_failed = "validation_failed"
    pending_review = "pending_review"
    approved = "approved"
    rejected = "rejected"

class Document(Base):
    """Database table schema mapping to the 'documents' table."""

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    
    # Association to the dynamic DocumentType profile
    document_type_id = Column(Integer, ForeignKey("document_types.id"), nullable=True)
    
    status = Column(
        SqlAlchemyEnum(DocumentWorkflowStatus),
        default=DocumentWorkflowStatus.uploaded,
        nullable=False
    )
    
    # Ingestion tracking details
    confidence_score = Column(Float, nullable=True)
    raw_ocr_text = Column(String, nullable=True)
    
    # Store dynamic field key/value outcomes
    extracted_json = Column(JSON, nullable=True)
    
    # Store confidence ratios per extracted field
    confidence_json = Column(JSON, nullable=True)
    
    # Rule engine outcome errors/warnings
    validation_results = Column(JSON, nullable=True)
    
    source_type = Column(String, default="upload", nullable=False)
    
    processed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    document_type = relationship("DocumentType")
