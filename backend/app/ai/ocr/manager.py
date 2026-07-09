import logging
import os
from typing import Union, Tuple
from fastapi import HTTPException

from app.ai.ocr.models import OCRResult

logger = logging.getLogger("ap_automation.ocr_manager")

class OCRManager:
    """
    Orchestrates OCR extraction, routing to the correct provider and handling fallbacks/retries.
    """
    
    def __init__(self):
        if os.getenv("USE_LIGHTWEIGHT_OCR", "False").lower() != "true":
            from app.ai.ocr.providers.rapidocr_provider import RapidOCRProvider
            from app.ai.ocr.providers.docling_provider import DoclingProvider
            self.rapid_ocr = RapidOCRProvider.get_instance()
            self.docling = DoclingProvider.get_instance()
        
    def _execute_with_retry(self, provider, method_name: str, payload: Union[bytes, str], max_retries: int = 2) -> OCRResult:
        """Executes an OCR provider method with a basic retry loop to handle transient faults."""
        last_exception = None
        for attempt in range(1, max_retries + 1):
            try:
                method = getattr(provider, method_name)
                result = method(payload)
                if not result.text.strip():
                    raise ValueError(f"{provider.provider_name} returned empty text.")
                return result
            except Exception as e:
                last_exception = e
                logger.warning(f"Attempt {attempt} failed for {provider.provider_name}.{method_name}: {e}")
                
        logger.error(f"All {max_retries} attempts failed for {provider.provider_name}.")
        raise last_exception or Exception(f"{provider.provider_name} failed unexpectedly.")

    def process_document(self, file_bytes: bytes, filename: str) -> Tuple[OCRResult, str]:
        """
        Process a document (PDF or Image) with robust routing and fallbacks.
        Returns:
            Tuple[OCRResult, str]: The extracted result and the source_type
        """
        ext = os.path.splitext(filename)[1].lower()
        source_type = "pdf_upload" if ext == ".pdf" else "image_upload"
        
        if os.getenv("USE_LIGHTWEIGHT_OCR", "False").lower() == "true":
            from app.ai.ocr.providers.lightweight_provider import LightweightOCRProvider
            logger.info("Routing document to LightweightOCRProvider...")
            provider = LightweightOCRProvider.get_instance()
            if source_type == "pdf_upload":
                return self._execute_with_retry(provider, "extract_text_from_pdf", file_bytes, max_retries=1), source_type
            else:
                return self._execute_with_retry(provider, "extract_text_from_image", file_bytes, max_retries=1), source_type

        # Standard OCR Flow (Heavy local models)
        if source_type == "pdf_upload":
            try:
                logger.info("Routing PDF to DoclingProvider...")
                return self._execute_with_retry(self.docling, "extract_text_from_pdf", file_bytes, max_retries=1), source_type
            except Exception as docling_err:
                logger.warning(f"Docling PDF extraction failed: {docling_err}. Falling back to RapidOCRProvider...")
                try:
                    return self._execute_with_retry(self.rapid_ocr, "extract_text_from_pdf", file_bytes, max_retries=2), source_type
                except Exception as rapid_err:
                    logger.error(f"Fallback RapidOCR PDF extraction failed: {rapid_err}")
                    raise HTTPException(status_code=500, detail="PDF OCR failed completely on all providers.")
        else:
            try:
                logger.info("Routing Image to RapidOCRProvider...")
                return self._execute_with_retry(self.rapid_ocr, "extract_text_from_image", file_bytes, max_retries=2), source_type
            except Exception as rapid_err:
                logger.error(f"RapidOCR Image extraction failed: {rapid_err}")
                raise HTTPException(status_code=500, detail="Image OCR failed completely.")

