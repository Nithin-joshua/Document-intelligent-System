"""Document schemas for Pydantic serialization."""

from typing import Dict, Any, Optional, List
from datetime import datetime
from pydantic import BaseModel
from app.models.document import DocumentWorkflowStatus
from app.schemas.document_type import DocumentType

class DocumentBase(BaseModel):
    filename: str
    document_type_id: Optional[int] = None
    status: DocumentWorkflowStatus = DocumentWorkflowStatus.uploaded
    source_type: str = "upload"

class DocumentCreate(DocumentBase):
    confidence_score: Optional[float] = None
    raw_ocr_text: Optional[str] = None
    extracted_json: Optional[Dict[str, Any]] = None
    confidence_json: Optional[Dict[str, Any]] = None
    validation_results: Optional[Dict[str, Any]] = None

class DocumentUpdate(BaseModel):
    status: Optional[DocumentWorkflowStatus] = None
    extracted_json: Optional[Dict[str, Any]] = None
    validation_results: Optional[Dict[str, Any]] = None

class DocumentOut(DocumentBase):
    id: int
    confidence_score: Optional[float] = None
    raw_ocr_text: Optional[str] = None
    extracted_json: Optional[Dict[str, Any]] = None
    confidence_json: Optional[Dict[str, Any]] = None
    validation_results: Optional[Dict[str, Any]] = None
    processed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    document_type: Optional[DocumentType] = None

    class Config:
        orm_mode = True
        use_enum_values = True
