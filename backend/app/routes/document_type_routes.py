"""API endpoints for managing DocumentTypes config profiles."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.document_type import DocumentType as DB_DocumentType
from app.schemas.document_type import DocumentType, DocumentTypeCreate, DocumentTypeUpdate
from app.auth.dependencies import require_admin
from app.models.user import User

router = APIRouter(prefix="/document-types", tags=["Document Types"])

@router.get("/", response_model=List[DocumentType])
def list_document_types(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Retrieve list of all registered document extraction types."""
    return db.query(DB_DocumentType).all()

@router.get("/{type_id}", response_model=DocumentType)
def get_document_type(
    type_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get extraction and validation configuration for a specific document type."""
    dtype = db.query(DB_DocumentType).filter(DB_DocumentType.id == type_id).first()
    if not dtype:
        raise HTTPException(status_code=404, detail="DocumentType not found")
    return dtype

@router.post("/", response_model=DocumentType)
def create_document_type(
    doc_type: DocumentTypeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Register a new document extraction template profile."""
    existing = db.query(DB_DocumentType).filter(DB_DocumentType.code == doc_type.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Document type with this code already exists")
    
    db_type = DB_DocumentType(
        name=doc_type.name,
        code=doc_type.code,
        description=doc_type.description,
        prompt_template=doc_type.prompt_template,
        schema_json=doc_type.schema_json,
        validation_rules=doc_type.validation_rules
    )
    db.add(db_type)
    db.commit()
    db.refresh(db_type)
    return db_type

@router.put("/{type_id}", response_model=DocumentType)
def update_document_type(
    type_id: int,
    doc_type: DocumentTypeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update prompt template or validation rules configuration for a document type."""
    db_type = db.query(DB_DocumentType).filter(DB_DocumentType.id == type_id).first()
    if not db_type:
        raise HTTPException(status_code=404, detail="DocumentType not found")

    update_data = doc_type.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_type, key, value)

    db.commit()
    db.refresh(db_type)
    return db_type

@router.delete("/{type_id}")
def delete_document_type(
    type_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete a document type profile."""
    db_type = db.query(DB_DocumentType).filter(DB_DocumentType.id == type_id).first()
    if not db_type:
        raise HTTPException(status_code=404, detail="DocumentType not found")
    db.delete(db_type)
    db.commit()
    return {"message": "DocumentType deleted successfully"}
