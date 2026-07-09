"""API endpoints for managing and uploading documents."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.document import DocumentOut, DocumentUpdate
from app.services.ingestion_orchestrator import IngestionOrchestrator
from app.services import document_service
from app.auth.dependencies import require_viewer, require_reviewer
from app.models.user import User

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.get("/", response_model=List[DocumentOut])
def list_documents(
    status: Optional[str] = None,
    document_type_id: Optional[int] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_viewer)
):
    """Retrieve list of all processed documents."""
    return document_service.get_documents(db, status=status, document_type_id=document_type_id, limit=limit, offset=offset)

@router.get("/statistics")
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_viewer)
):
    """Fetch aggregated metadata statistics for the platform dashboard."""
    return document_service.get_dashboard_statistics(db)

@router.get("/{doc_id}", response_model=DocumentOut)
def get_document_details(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_viewer)
):
    """Fetch details of a single document by ID."""
    doc = document_service.get_document(db, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """
    Upload a document (PDF, PNG, JPG) to trigger classification, OCR,
    extraction, schema-matching validation, and storage.
    """
    file_bytes = await file.read()
    result = await IngestionOrchestrator.process_and_persist_document(
        db=db,
        file_bytes=file_bytes,
        filename=file.filename
    )
    return {
        "message": "Document processed successfully",
        "document_id": result["document_id"],
        "document_type": result["document_type"],
        "extracted_data": result["extracted_data"],
        "validation_result": result["validation_result"]
    }

@router.put("/{doc_id}", response_model=DocumentOut)
def update_document_fields(
    doc_id: int,
    doc_in: DocumentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """Update extracted field values or validation results manually."""
    doc = document_service.update_document(db, doc_id, doc_in)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

@router.post("/{doc_id}/approve", response_model=DocumentOut)
def approve_document_review(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """Mark a document as approved (completing reviewer checklist)."""
    doc = document_service.approve_document(db, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

@router.post("/{doc_id}/reject", response_model=DocumentOut)
def reject_document_review(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """Mark a document as rejected."""
    doc = document_service.reject_document(db, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc
