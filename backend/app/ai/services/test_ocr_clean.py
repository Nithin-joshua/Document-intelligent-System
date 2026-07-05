from app.ai.services.ocr_service import clean_ocr_text

def test_clean_ocr_text() -> None:
    """
    Purpose:
        Verify that clean_ocr_text correctly strips whitespaces, removes
        non-printable ASCII artifacts, filters out symbol-only borders,
        and collapses excessive blank lines.
    Inputs:
        - None
    Outputs:
        - None
    """
    dirty_text = (
        "  Invoice Header  \r\n"
        "=====================\n"
        "Line Item 1\n"
        "\n"
        "\n"
        "\n"
        "Line Item 2\x00\x02\n"
        "---------------------\n"
        "Footer Info  \n"
    )
    
    expected_clean_text = (
        "Invoice Header\n"
        "Line Item 1\n"
        "\n"
        "Line Item 2\n"
        "Footer Info"
    )
    
    result = clean_ocr_text(dirty_text)
    
    assert result == expected_clean_text, f"Cleaning failed! Got:\n{repr(result)}"
    print("SUCCESS: OCR Text Cleaning unit test passed.")

if __name__ == "__main__":
    test_clean_ocr_text()
