"""Orchestrates file format verification, OCR timing, LLM classification, extraction, validation, and database ingestion."""

import os
import time
import logging
from datetime import datetime
from typing import Dict, Any
import anyio
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.ai.services.ocr_service import extract_text_from_file_pipeline
from app.ai.services.extraction_service import classify_document_type, extract_document_fields
from app.models.document import Document, DocumentWorkflowStatus
from app.models.document_type import DocumentType
from app.schemas.document import DocumentCreate
from app.services.document_service import create_document
from app.services.validation_service import ValidationService
from app.services.audit_log_service import create_audit_log

logger = logging.getLogger("document_intelligence.ingestion_orchestrator")

class IngestionOrchestrator:
    """Orchestration engine for generic document processing."""
    
    @staticmethod
    def validate_file_size_and_type(file_bytes: bytes, filename: str, allowed_extensions=(".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".bmp")):
        MAX_FILE_SIZE = 10 * 1024 * 1024
        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds the maximum limit of {MAX_FILE_SIZE // (1024 * 1024)}MB."
            )
        
        ext = os.path.splitext(filename)[1].lower()
        if ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format. Please upload one of: {', '.join(allowed_extensions)}"
            )

        # Validate magic bytes
        if ext == ".pdf":
            if not file_bytes.startswith(b"%PDF"):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid PDF file signature."
                )
        else:
            is_valid_image = (
                file_bytes.startswith(b"\x89PNG\r\n\x1a\n") or  # PNG
                file_bytes.startswith(b"\xff\xd8\xff") or       # JPEG
                file_bytes.startswith(b"II*\x00") or            # TIFF (little-endian)
                file_bytes.startswith(b"MM\x00*") or            # TIFF (big-endian)
                file_bytes.startswith(b"BM")                    # BMP
            )
            if not is_valid_image:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid Image file signature."
                )

    @classmethod
    async def process_and_persist_document(cls, db: Session, file_bytes: bytes, filename: str) -> dict:
        upload_timestamp = datetime.utcnow()
        total_start = time.perf_counter()
        cls.validate_file_size_and_type(file_bytes, filename)

        ocr_duration_ms = 0.0
        llm_duration_ms = 0.0

        try:
            # 1. OCR Phase
            ocr_start = time.perf_counter()
            ocr_res = await anyio.to_thread.run_sync(
                extract_text_from_file_pipeline, file_bytes, filename
            )
            ocr_duration_ms = (time.perf_counter() - ocr_start) * 1000

            raw_text = ocr_res["raw_text"]
            source_type = ocr_res["source_type"]

            if not raw_text.strip():
                raise HTTPException(
                    status_code=400,
                    detail="Could not extract any readable text from the file."
                )

            # 2. Document Classification
            db_types = db.query(DocumentType).all()
            available_codes = [dt.code for dt in db_types]
            
            if not available_codes:
                raise HTTPException(
                    status_code=500,
                    detail="No DocumentTypes seeded. Please configure document types before processing."
                )

            type_code = await classify_document_type(raw_text, available_codes)
            doc_type = next((dt for dt in db_types if dt.code == type_code), db_types[0])

            # 3. LLM Extraction Phase using Prompt Template from selected type
            llm_start = time.perf_counter()
            llm_res = await extract_document_fields(raw_text, doc_type.prompt_template)
            llm_duration_ms = (time.perf_counter() - llm_start) * 1000

            # Extract dynamic confidence and payload
            extracted_fields = {k: v for k, v in llm_res.items() if k != "confidence"}
            confidence_data = llm_res.get("confidence", {})

            if not confidence_data:
                confidence_data = {k: 0.9 for k in extracted_fields.keys()}

            # Calculate average confidence
            conf_scores = [v for v in confidence_data.values() if isinstance(v, (int, float))]
            avg_confidence = sum(conf_scores) / len(conf_scores) if conf_scores else 1.0

            # 4. Validation Engine Execution
            validation_res = ValidationService.validate(extracted_fields, doc_type.validation_rules or {})

            # 5. Determine Workflow status
            # If confidence is lower than a threshold, route to review
            conf_threshold = float(os.getenv("CONFIDENCE_THRESHOLD", "0.80"))
            
            if avg_confidence < conf_threshold:
                status = DocumentWorkflowStatus.pending_review
            elif not validation_res["passed"]:
                status = DocumentWorkflowStatus.validation_failed
            else:
                status = DocumentWorkflowStatus.validation_passed

            # 6. Create Document Record
            doc_create = DocumentCreate(
                filename=filename,
                document_type_id=doc_type.id,
                status=status,
                confidence_score=avg_confidence,
                raw_ocr_text=raw_text,
                extracted_json=extracted_fields,
                confidence_json=confidence_data,
                validation_results=validation_res,
                source_type=source_type
            )

            db_doc = await anyio.to_thread.run_sync(
                create_document, db, doc_create
            )

            total_duration_ms = (time.perf_counter() - total_start) * 1000

            # Audit trail
            create_audit_log(
                db=db,
                action="OCR_EXTRACTION",
                document_id=db_doc.id,
                status_before=None,
                status_after=db_doc.status.value if hasattr(db_doc.status, "value") else db_doc.status,
                performed_by="system",
                details={
                    "upload_timestamp": upload_timestamp.isoformat(),
                    "ocr_duration_ms": ocr_duration_ms,
                    "llm_duration_ms": llm_duration_ms,
                    "total_duration_ms": total_duration_ms,
                    "document_type_classified": doc_type.name,
                    "extraction_status": "SUCCESS"
                }
            )

            return {
                "document_id": db_doc.id,
                "document_type": doc_type.name,
                "extracted_data": extracted_fields,
                "validation_result": validation_res,
                "confidence": confidence_data,
                "document": db_doc
            }

        except Exception as e:
            total_duration_ms = (time.perf_counter() - total_start) * 1000
            logger.error(f"Document ingestion pipeline failed: {str(e)}")
            db.rollback()
            create_audit_log(
                db=db,
                action="OCR_EXTRACTION",
                document_id=None,
                performed_by="system",
                details={
                    "upload_timestamp": upload_timestamp.isoformat(),
                    "ocr_duration_ms": ocr_duration_ms,
                    "llm_duration_ms": llm_duration_ms,
                    "total_duration_ms": total_duration_ms,
                    "extraction_status": "FAILED",
                    "error_detail": str(e)
                }
            )
            if isinstance(e, HTTPException):
                raise e
            raise HTTPException(
                status_code=500,
                detail=f"Document ingestion pipeline failed: {str(e)}"
            )
