import time
import io
import os
import gc
import tempfile
import logging
from typing import Union, List, Tuple
from threading import Lock
import numpy as np

from app.ai.ocr.providers.base import OCRProvider
from app.ai.ocr.models import OCRResult, OCRBlock

logger = logging.getLogger("ap_automation.rapidocr_provider")

class RapidOCRProvider(OCRProvider):
    _instance = None
    _lock = Lock()

    def __init__(self):
        self.max_width = int(os.getenv("MAX_IMAGE_WIDTH", "1500"))
        self.conf_threshold = float(os.getenv("OCR_CONFIDENCE_THRESHOLD", "0.3"))
        self.warm_up()

    @classmethod
    def get_instance(cls) -> "RapidOCRProvider":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @property
    def provider_name(self) -> str:
        return "RapidOCR"

    def warm_up(self) -> None:
        if not hasattr(self, "engine"):
            logger.info("Initializing RapidOCR engine singleton...")
            from rapidocr import RapidOCR
            self.engine = RapidOCR()

    def _resize_image(self, img: np.ndarray) -> np.ndarray:
        import cv2
        h, w = img.shape[:2]
        if w > self.max_width:
            ratio = self.max_width / float(w)
            new_h = int(h * ratio)
            img = cv2.resize(img, (self.max_width, new_h), interpolation=cv2.INTER_AREA)
        return img

    def _clean_text(self, text: str) -> str:
        if not text:
            return ""
        normalized = text.replace("\r\n", "\n").replace("\r", "\n")
        printable_chars = [char for char in normalized if char.isprintable() or char in ("\n", "\t")]
        cleaned = "".join(printable_chars)
        
        lines = cleaned.split("\n")
        cleaned_lines = []
        noise_symbols = {"|", "_", "~", "-", "=", "*", "═", "─", "╪"}
        
        for line in lines:
            stripped_line = line.strip()
            if stripped_line and all(c in noise_symbols or c.isspace() for c in stripped_line):
                continue
            cleaned_lines.append(stripped_line)
            
        final_lines = []
        prev_was_empty = False
        for line in cleaned_lines:
            if not line:
                if not prev_was_empty:
                    final_lines.append("")
                    prev_was_empty = True
            else:
                final_lines.append(line)
                prev_was_empty = False
                
        return "\n".join(final_lines).strip()

    def _process_image_array(self, img_array: np.ndarray) -> Tuple[str, List[OCRBlock], float]:
        img = self._resize_image(img_array)
        ocr_out = self.engine(img)
        
        blocks = []
        
        if ocr_out is None:
            return "", blocks, 0.0

        if hasattr(ocr_out, "txts") and hasattr(ocr_out, "scores"):
            txts = ocr_out.txts or []
            scores = ocr_out.scores or []
            boxes = ocr_out.boxes
            for i, text in enumerate(txts):
                score = float(scores[i]) if i < len(scores) else 1.0
                box = boxes[i] if boxes is not None and i < len(boxes) else None
                if score >= self.conf_threshold:
                    blocks.append(OCRBlock(text=text, box=box, confidence=score))
        elif isinstance(ocr_out, (list, tuple)):
            if len(ocr_out) == 2:
                result, _ = ocr_out
            else:
                result = ocr_out
                
            for line in result:
                if len(line) >= 3:
                    box, text, score = line[0], line[1], float(line[2])
                    if score >= self.conf_threshold:
                        blocks.append(OCRBlock(text=text, box=box, confidence=score))

        raw_text = "\n".join([b.text for b in blocks])
        avg_conf = sum(b.confidence for b in blocks) / len(blocks) if blocks else 0.0
        
        return raw_text, blocks, avg_conf

    def extract_text_from_image(self, image: Union[bytes, np.ndarray]) -> OCRResult:
        start_time = time.perf_counter()
        import cv2
        try:
            if isinstance(image, bytes):
                img_array = np.frombuffer(image, dtype=np.uint8)
                img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
                if img is None:
                    raise ValueError("Could not decode image bytes.")
            else:
                img = image


            raw_text, blocks, avg_conf = self._process_image_array(img)
            cleaned_text = self._clean_text(raw_text)
            
            processing_time = time.perf_counter() - start_time
            return OCRResult(
                text=cleaned_text,
                blocks=blocks,
                confidence=avg_conf,
                provider=self.provider_name,
                processing_time=processing_time,
                page_count=1
            )
        except Exception as e:
            logger.error(f"RapidOCR image extraction failed: {str(e)}")
            raise e

    def extract_text_from_pdf(self, pdf_bytes: bytes) -> OCRResult:
        start_time = time.perf_counter()
        blocks = []
        text_segments = []
        confidences = []
        page_count = 0
        
        try:
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as temp_pdf:
                temp_pdf.write(pdf_bytes)
                temp_pdf_path = temp_pdf.name

            # Process pages sequentially to limit memory footprint
            # pdf2image allows generating images one by one or in batches
            try:
                from pdf2image.pdf2image import pdfinfo_from_path
                from pdf2image import convert_from_bytes
                info = pdfinfo_from_path(temp_pdf_path)
                total_pages = info["Pages"]
                page_count = total_pages
                
                # Process in batches of 1 to keep memory minimal
                for page_num in range(1, total_pages + 1):
                    images = convert_from_bytes(pdf_bytes, first_page=page_num, last_page=page_num)
                    if not images:
                        continue
                    img = images[0]
                    try:

                        open_cv_image = np.array(img)
                        open_cv_image = open_cv_image[:, :, ::-1].copy() # RGB to BGR
                        
                        raw_text, page_blocks, avg_conf = self._process_image_array(open_cv_image)
                        
                        if raw_text.strip():
                            text_segments.append(raw_text)
                            blocks.extend(page_blocks)
                            confidences.append(avg_conf)
                    finally:
                        try:
                            img.close()
                        except:
                            pass
                    
                    # Force GC after each page
                    del images
                    gc.collect()

            finally:
                if os.path.exists(temp_pdf_path):
                    os.remove(temp_pdf_path)
            
            final_text = self._clean_text("\n".join(text_segments))
            overall_conf = sum(confidences) / len(confidences) if confidences else 0.0
            processing_time = time.perf_counter() - start_time

            return OCRResult(
                text=final_text,
                blocks=blocks,
                confidence=overall_conf,
                provider=self.provider_name,
                processing_time=processing_time,
                page_count=page_count
            )
        except Exception as e:
            logger.error(f"RapidOCR PDF extraction failed: {str(e)}")
            raise e
