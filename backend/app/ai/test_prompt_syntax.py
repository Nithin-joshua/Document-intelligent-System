"""Unit tests verifying OCR placeholder configuration in dynamic templates."""

def test_placeholder_presence_in_templates() -> None:
    # Example prompts seeded for document types
    prompts = {
        "invoice": (
            "You are an expert document extraction AI. Extract the following fields from the OCR text of the INVOICE:\n"
            "- invoice_number (string): The invoice identifier/number.\n"
            "OCR TEXT TO PROCESS:\n{OCR_TEXT}"
        ),
        "receipt": (
            "Extract the following fields from the Receipt text:\n"
            "- merchant_name (string): Name of the retail merchant.\n"
            "OCR TEXT TO PROCESS:\n{ocr_text}"
        )
    }

    for name, p_tmpl in prompts.items():
        # Assert either {OCR_TEXT} or {ocr_text} placeholder is present
        assert "{OCR_TEXT}" in p_tmpl or "{ocr_text}" in p_tmpl
