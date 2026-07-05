"""Dynamic validation pipeline for checking general document schemas and patterns."""

import re
from typing import Dict, Any, List

def validate_document(extracted_data: Dict[str, Any], validation_rules: Dict[str, Any]) -> Dict[str, Any]:
    """
    Purpose:
        Validates extracted document data against a dynamic configuration rule profile.
    Inputs:
        - extracted_data (dict): Key-value pairs extracted by LLM.
        - validation_rules (dict): Dictionary defining required fields, formats, regexes.
    Outputs:
        - dict: {"passed": bool, "errors": [{"field": str, "message": str}]}
    """
    errors = []
    
    if not validation_rules:
        return {"passed": True, "errors": []}

    # 1. Required Fields Check
    required_fields = validation_rules.get("required", [])
    for field in required_fields:
        val = extracted_data.get(field)
        if val is None or str(val).strip() == "":
            errors.append({
                "field": field,
                "message": f"Required field '{field}' is missing or empty."
            })

    # 2. Regex Pattern Checks
    patterns = validation_rules.get("patterns", {})
    for field, pattern in patterns.items():
        val = extracted_data.get(field)
        if val is not None and str(val).strip() != "":
            try:
                if not re.match(pattern, str(val)):
                    errors.append({
                        "field": field,
                        "message": f"Field '{field}' with value '{val}' does not match pattern '{pattern}'."
                    })
            except Exception as e:
                errors.append({
                    "field": field,
                    "message": f"Invalid validation regex pattern for field '{field}': {str(e)}"
                })

    # 3. Numeric Bounds Check (optional addition)
    bounds = validation_rules.get("bounds", {})
    for field, rule in bounds.items():
        val = extracted_data.get(field)
        if val is not None:
            try:
                num_val = float(val)
                min_val = rule.get("min")
                max_val = rule.get("max")
                if min_val is not None and num_val < min_val:
                    errors.append({
                        "field": field,
                        "message": f"Field '{field}' value {num_val} is below minimum bound of {min_val}."
                    })
                if max_val is not None and num_val > max_val:
                    errors.append({
                        "field": field,
                        "message": f"Field '{field}' value {num_val} exceeds maximum bound of {max_val}."
                    })
            except (ValueError, TypeError):
                errors.append({
                    "field": field,
                    "message": f"Field '{field}' must be a numeric value."
                })

    return {
        "passed": len(errors) == 0,
        "errors": errors
    }
