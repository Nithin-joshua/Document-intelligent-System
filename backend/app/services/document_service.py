"""Business logic and DB queries for general documents."""

import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.document import Document, DocumentWorkflowStatus
from app.models.document_type import DocumentType
from app.schemas.document import DocumentCreate, DocumentUpdate
from app.services.audit_log_service import create_audit_log

logger = logging.getLogger("document_intelligence.document_service")

def get_document(db: Session, doc_id: int) -> Optional[Document]:
    """Retrieve a document by ID."""
    return db.query(Document).filter(Document.id == doc_id).first()

def get_documents(
    db: Session,
    status: Optional[str] = None,
    document_type_id: Optional[int] = None,
    limit: int = 100,
    offset: int = 0
) -> List[Document]:
    """Retrieve documents with optional status and type filters."""
    query = db.query(Document)
    if status:
        query = query.filter(Document.status == status)
    if document_type_id:
        query = query.filter(Document.document_type_id == document_type_id)
    return query.order_by(Document.created_at.desc()).offset(offset).limit(limit).all()

def create_document(db: Session, doc_in: DocumentCreate) -> Document:
    """Create a new document database record."""
    db_doc = Document(
        filename=doc_in.filename,
        document_type_id=doc_in.document_type_id,
        status=doc_in.status,
        confidence_score=doc_in.confidence_score,
        raw_ocr_text=doc_in.raw_ocr_text,
        extracted_json=doc_in.extracted_json,
        confidence_json=doc_in.confidence_json,
        validation_results=doc_in.validation_results,
        source_type=doc_in.source_type
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    return db_doc

def update_document(
    db: Session,
    doc_id: int,
    doc_in: DocumentUpdate
) -> Optional[Document]:
    """Update an existing document's status, extracted fields, and validation results."""
    db_doc = get_document(db, doc_id)
    if not db_doc:
        return None

    status_before = db_doc.status.value if hasattr(db_doc.status, "value") else db_doc.status

    if doc_in.status is not None:
        db_doc.status = doc_in.status
    if doc_in.extracted_json is not None:
        db_doc.extracted_json = doc_in.extracted_json
    if doc_in.validation_results is not None:
        db_doc.validation_results = doc_in.validation_results
        
    db_doc.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_doc)

    status_after = db_doc.status.value if hasattr(db_doc.status, "value") else db_doc.status

    create_audit_log(
        db=db,
        action="DOCUMENT_UPDATED",
        document_id=db_doc.id,
        status_before=status_before,
        status_after=status_after,
        performed_by="user",
        details={"updated_fields": list(doc_in.dict(exclude_unset=True).keys())}
    )

    return db_doc

def approve_document(db: Session, doc_id: int) -> Optional[Document]:
    """Approve document data (human review completion)."""
    db_doc = get_document(db, doc_id)
    if not db_doc:
        return None

    status_before = db_doc.status.value if hasattr(db_doc.status, "value") else db_doc.status
    db_doc.status = DocumentWorkflowStatus.approved
    db_doc.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_doc)

    create_audit_log(
        db=db,
        action="DOCUMENT_APPROVED",
        document_id=db_doc.id,
        status_before=status_before,
        status_after="approved",
        performed_by="user"
    )
    return db_doc

def reject_document(db: Session, doc_id: int) -> Optional[Document]:
    """Reject document data (human review completion)."""
    db_doc = get_document(db, doc_id)
    if not db_doc:
        return None

    status_before = db_doc.status.value if hasattr(db_doc.status, "value") else db_doc.status
    db_doc.status = DocumentWorkflowStatus.rejected
    db_doc.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_doc)

    create_audit_log(
        db=db,
        action="DOCUMENT_REJECTED",
        document_id=db_doc.id,
        status_before=status_before,
        status_after="rejected",
        performed_by="user"
    )
    return db_doc

def get_dashboard_statistics(db: Session) -> Dict[str, Any]:
    """Calculate aggregate dashboard statistics."""
    total_docs = db.query(Document).count()
    
    # Calculate counts per status
    status_counts = db.query(Document.status, func.count(Document.id)).group_by(Document.status).all()
    status_map = {status.value if hasattr(status, "value") else status: count for status, count in status_counts}
    
    # Calculate type distribution
    type_counts = db.query(DocumentType.name, func.count(Document.id))\
        .join(Document, Document.document_type_id == DocumentType.id)\
        .group_by(DocumentType.name).all()
    type_map = {name: count for name, count in type_counts}

    # Average confidence calculation
    avg_conf = db.query(func.avg(Document.confidence_score)).scalar() or 0.0

    # Review queue rate
    pending_review = status_map.get("pending_review", 0)
    rejected = status_map.get("rejected", 0)

    return {
        "total_documents": total_docs,
        "status_distribution": status_map,
        "document_type_distribution": type_map,
        "average_confidence": round(float(avg_conf), 4),
        "review_queue_count": pending_review,
        "rejected_count": rejected
    }
