"""Unit tests for dynamic document validation rules engine."""

from app.validation.pipeline import validate_document

def test_validation_passes_valid_data() -> None:
    data = {
        "invoice_number": "INV-9901",
        "total_amount": 1500.0,
        "vendor_name": "Global Tech Services"
    }
    rules = {
        "required": ["invoice_number", "total_amount", "vendor_name"]
    }
    result = validate_document(data, rules)
    assert result["passed"] is True
    assert len(result["errors"]) == 0

def test_validation_fails_missing_required() -> None:
    data = {
        "invoice_number": "INV-9901",
        # total_amount is missing
        "vendor_name": "Global Tech Services"
    }
    rules = {
        "required": ["invoice_number", "total_amount"]
    }
    result = validate_document(data, rules)
    assert result["passed"] is False
    assert len(result["errors"]) == 1
    assert result["errors"][0]["field"] == "total_amount"

def test_validation_regex_pattern() -> None:
    data = {
        "passport_number": "A1234567B",
        "full_name": "John Doe"
    }
    rules = {
        "required": ["passport_number"],
        "patterns": {
            # Alpha character followed by 7 digits and one optional letter
            "passport_number": "^[A-Z]\\d{7}[A-Z]$"
        }
    }
    # Valid pattern match
    result = validate_document(data, rules)
    assert result["passed"] is True

    # Invalid pattern match
    data["passport_number"] = "1234567"
    result = validate_document(data, rules)
    assert result["passed"] is False
    assert len(result["errors"]) == 1
    assert "does not match pattern" in result["errors"][0]["message"]
