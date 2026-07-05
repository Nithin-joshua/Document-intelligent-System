"""Populate the database with default DocumentTypes and sample Documents."""

import os
import json
from datetime import datetime
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine, Base
from app.models.document_type import DocumentType
from app.models.document import Document, DocumentWorkflowStatus

def seed_database():
    """Load default document profiles and sample documents."""
    print("Initializing database tables...")
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()
    try:
        # 1. Seed Document Types
        default_types = [
            {
                "name": "Invoice",
                "code": "invoice",
                "description": "Standard invoice containing vendor, taxes, and line items.",
                "prompt_template": (
                    "You are an expert document extraction AI. Extract the following fields from the OCR text of the INVOICE:\n"
                    "- invoice_number (string): The invoice identifier/number.\n"
                    "- invoice_date (string, format YYYY-MM-DD): The date of the invoice.\n"
                    "- vendor_name (string): Name of the selling vendor/merchant.\n"
                    "- total_amount (number): Total value of the invoice.\n"
                    "- currency (string): Currency code (e.g. USD, INR).\n"
                    "Format response as a JSON object matching this schema. Provide an field confidence dict (0.0 to 1.0) under a 'confidence' key."
                ),
                "schema_json": {
                    "type": "object",
                    "properties": {
                        "invoice_number": {"type": "string"},
                        "invoice_date": {"type": "string"},
                        "vendor_name": {"type": "string"},
                        "total_amount": {"type": "number"},
                        "currency": {"type": "string"}
                    }
                },
                "validation_rules": {
                    "required": ["invoice_number", "total_amount", "vendor_name"]
                }
            },
            {
                "name": "Receipt",
                "code": "receipt",
                "description": "Store receipts or transaction bills.",
                "prompt_template": (
                    "Extract the following fields from the Receipt text:\n"
                    "- merchant_name (string): Name of the retail merchant.\n"
                    "- transaction_date (string, format YYYY-MM-DD): Date of transaction.\n"
                    "- total_amount (number): Total transaction amount paid.\n"
                    "Format response as JSON. Provide confidence scores."
                ),
                "schema_json": {
                    "type": "object",
                    "properties": {
                        "merchant_name": {"type": "string"},
                        "transaction_date": {"type": "string"},
                        "total_amount": {"type": "number"}
                    }
                },
                "validation_rules": {
                    "required": ["merchant_name", "total_amount"]
                }
            },
            {
                "name": "Passport",
                "code": "passport",
                "description": "National identity passports.",
                "prompt_template": (
                    "Extract details from the Passport:\n"
                    "- passport_number (string): Number of the passport document.\n"
                    "- full_name (string): Candidate/holder name.\n"
                    "- date_of_birth (string, format YYYY-MM-DD): DOB.\n"
                    "- expiry_date (string, format YYYY-MM-DD): Passport expiry date.\n"
                    "- nationality (string): Nationality of the holder.\n"
                    "Format response as JSON."
                ),
                "schema_json": {
                    "type": "object",
                    "properties": {
                        "passport_number": {"type": "string"},
                        "full_name": {"type": "string"},
                        "date_of_birth": {"type": "string"},
                        "expiry_date": {"type": "string"},
                        "nationality": {"type": "string"}
                    }
                },
                "validation_rules": {
                    "required": ["passport_number", "full_name", "expiry_date"]
                }
            },
            {
                "name": "Resume",
                "code": "resume",
                "description": "Professional candidate CV/resumes.",
                "prompt_template": (
                    "Extract candidate details from the Resume text:\n"
                    "- candidate_name (string): Candidate name.\n"
                    "- email (string): Contact email.\n"
                    "- skills (array of strings): Primary skills.\n"
                    "- experience_years (number): Estimated years of professional experience.\n"
                    "Format response as JSON."
                ),
                "schema_json": {
                    "type": "object",
                    "properties": {
                        "candidate_name": {"type": "string"},
                        "email": {"type": "string"},
                        "skills": {"type": "array", "items": {"type": "string"}},
                        "experience_years": {"type": "number"}
                    }
                },
                "validation_rules": {
                    "required": ["candidate_name", "email"]
                }
            }
        ]

        inserted_types = {}
        for t_info in default_types:
            existing = db.query(DocumentType).filter(DocumentType.code == t_info["code"]).first()
            if not existing:
                dtype = DocumentType(**t_info)
                db.add(dtype)
                db.commit()
                db.refresh(dtype)
                inserted_types[dtype.code] = dtype
                print(f"Seeded document type: {dtype.name}")
            else:
                existing.prompt_template = t_info["prompt_template"]
                existing.schema_json = t_info["schema_json"]
                existing.validation_rules = t_info["validation_rules"]
                db.commit()
                inserted_types[existing.code] = existing
                print(f"Updated document type: {existing.name}")

        # 2. Seed Sample Documents
        sample_docs = [
            {
                "filename": "invoice_10293.pdf",
                "type_code": "invoice",
                "status": DocumentWorkflowStatus.approved,
                "confidence_score": 0.98,
                "raw_ocr_text": "ACME CORP INVOICE\nInvoice #: INV-10293\nDate: 2026-06-15\nVendor: Acme Supplies\nTotal Amount: 450.00 USD",
                "extracted_json": {
                    "invoice_number": "INV-10293",
                    "invoice_date": "2026-06-15",
                    "vendor_name": "Acme Supplies",
                    "total_amount": 450.00,
                    "currency": "USD"
                },
                "confidence_json": {
                    "invoice_number": 0.99,
                    "invoice_date": 0.98,
                    "vendor_name": 0.97,
                    "total_amount": 0.99,
                    "currency": 0.98
                },
                "validation_results": {"passed": True, "errors": []}
            },
            {
                "filename": "starbucks_receipt.jpg",
                "type_code": "receipt",
                "status": DocumentWorkflowStatus.pending_review,
                "confidence_score": 0.72,
                "raw_ocr_text": "STARBUCKS STORE #12093\nDate: 2026-07-01\nTotal Paid: 18.75 USD\nThank you!",
                "extracted_json": {
                    "merchant_name": "Starbucks Store",
                    "transaction_date": "2026-07-01",
                    "total_amount": 18.75
                },
                "confidence_json": {
                    "merchant_name": 0.65,
                    "transaction_date": 0.95,
                    "total_amount": 0.55
                },
                "validation_results": {"passed": True, "errors": []}
            },
            {
                "filename": "john_doe_resume.pdf",
                "type_code": "resume",
                "status": DocumentWorkflowStatus.validation_failed,
                "confidence_score": 0.92,
                "raw_ocr_text": "John Doe\nSoftware Architect\nEmail: (Extracted missing)\nSkills: Python, Go, Docker, Kubernetes\nExperience: 8 years",
                "extracted_json": {
                    "candidate_name": "John Doe",
                    "skills": ["Python", "Go", "Docker", "Kubernetes"],
                    "experience_years": 8
                },
                "confidence_json": {
                    "candidate_name": 0.98,
                    "skills": 0.95,
                    "experience_years": 0.92
                },
                "validation_results": {
                    "passed": False,
                    "errors": [
                        {"field": "email", "message": "Required field 'email' is missing."}
                    ]
                }
            }
        ]

        for s_doc in sample_docs:
            existing = db.query(Document).filter(Document.filename == s_doc["filename"]).first()
            if not existing:
                type_code = s_doc.pop("type_code")
                dtype = inserted_types.get(type_code)
                doc = Document(
                    filename=s_doc["filename"],
                    document_type_id=dtype.id if dtype else None,
                    status=s_doc["status"],
                    confidence_score=s_doc["confidence_score"],
                    raw_ocr_text=s_doc["raw_ocr_text"],
                    extracted_json=s_doc["extracted_json"],
                    confidence_json=s_doc["confidence_json"],
                    validation_results=s_doc["validation_results"],
                    processed_at=datetime.utcnow()
                )
                db.add(doc)
                print(f"Seeded document: {doc.filename}")

        db.commit()
        print("Database seeding completed successfully.")

    except Exception as exc:
        db.rollback()
        print(f"Error during database seeding: {exc}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
