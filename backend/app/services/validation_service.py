"""Validation service wrapper for dynamic document rules checks."""

from app.validation.pipeline import validate_document

class ValidationService:
    """Service wrapper to execute dynamic rule checks on document payloads."""
    
    @staticmethod
    def validate(extracted_data: dict, validation_rules: dict) -> dict:
        """Run validation rules profile against the extracted JSON data."""
        return validate_document(extracted_data, validation_rules)
