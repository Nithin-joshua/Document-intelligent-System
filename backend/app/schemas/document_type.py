"""Document Type schemas for Pydantic serialization."""

from typing import Dict, Any, Optional
from pydantic import BaseModel

class DocumentTypeBase(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    prompt_template: str
    schema_json: Optional[Dict[str, Any]] = None
    validation_rules: Optional[Dict[str, Any]] = None

class DocumentTypeCreate(DocumentTypeBase):
    pass

class DocumentTypeUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    prompt_template: Optional[str] = None
    schema_json: Optional[Dict[str, Any]] = None
    validation_rules: Optional[Dict[str, Any]] = None

class DocumentType(DocumentTypeBase):
    id: int

    class Config:
        orm_mode = True
