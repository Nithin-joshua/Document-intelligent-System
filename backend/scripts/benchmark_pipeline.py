import os
import time
import json
import asyncio
from pathlib import Path

# Adjust Python path so we can import from the 'app' module
import sys
sys.path.append(str(Path(__file__).parent.parent))

from app.ai.services.ocr_service import extract_text_from_file_pipeline
from app.ai.services.extraction_service import normalize_invoice

BASE_DIR = Path(__file__).parent.parent
IMAGES_DIR = BASE_DIR / "tests" / "benchmark_dataset" / "images"
GT_DIR = BASE_DIR / "tests" / "benchmark_dataset" / "ground_truth"

def evaluate_accuracy(gt, ext, prefix=""):
    """
    Recursively compares Ground Truth against Extracted JSON.
    Returns: (total_fields, correct_fields, list_of_errors)
    """
    total = 0
    correct = 0
    errors = []
    
    if isinstance(gt, dict) and isinstance(ext, dict):
        for k, v in gt.items():
            if k == "confidence": # Ignore the confidence scoring block
                continue
            if v is None:
                continue # Skip fields that are empty in Ground Truth
                
            path = f"{prefix}.{k}" if prefix else k
            
            if isinstance(v, (dict, list)):
                t, c, e = evaluate_accuracy(v, ext.get(k, type(v)()), path)
                total += t
                correct += c
                errors.extend(e)
            else:
                total += 1
                ext_val = ext.get(k)
                # STRICT COMPARISON
                if str(v).strip() == str(ext_val).strip() if ext_val is not None else False:
                    correct += 1
                else:
                    errors.append(f"Mismatch at '{path}': Expected '{v}', Got '{ext_val}'")
                    
    elif isinstance(gt, list) and isinstance(ext, list):
        # Compare line items sequentially
        for i, (gt_item, ext_item) in enumerate(zip(gt, ext)):
            path = f"{prefix}[{i}]"
            t, c, e = evaluate_accuracy(gt_item, ext_item, path)
            total += t
            correct += c
            errors.extend(e)
            
    return total, correct, errors


async def benchmark_single_invoice(image_path: Path):
    print(f"\n--- Processing: {image_path.name} ---")
    
    # Read the file into memory exactly like an API upload
    with open(image_path, "rb") as f:
        file_bytes = f.read()

    # 1. OCR Phase
    start_ocr = time.perf_counter()
    # Note: Our pipeline expects bytes and filename
    ocr_result = await asyncio.to_thread(
        extract_text_from_file_pipeline, file_bytes, image_path.name
    )
    ocr_latency = time.perf_counter() - start_ocr
    
    raw_text = ocr_result["raw_text"]
    print(f"[Timing] OCR completed in {ocr_latency:.2f} seconds")

    if not raw_text.strip():
        print("ERROR: OCR returned no text.")
        return

    # 2. AI Extraction Phase
    start_ai = time.perf_counter()
    extracted_json = await normalize_invoice(raw_text)
    ai_latency = time.perf_counter() - start_ai
    
    print(f"[Timing] AI Extraction completed in {ai_latency:.2f} seconds")
    
    # Return latencies and the result for Phase 3 (Evaluation)
    return {
        "filename": image_path.name,
        "ocr_latency": ocr_latency,
        "ai_latency": ai_latency,
        "extracted_data": extracted_json
    }

async def main():
    if not IMAGES_DIR.exists():
        print(f"Directory not found: {IMAGES_DIR}")
        return

    total_ocr_latency = 0
    total_ai_latency = 0
    processed_count = 0

    print("==========================================")
    print("STARTING BENCHMARK PIPELINE")
    print("==========================================")

    for filename in os.listdir(IMAGES_DIR):
        if filename.startswith("."):
            continue
            
        image_path = IMAGES_DIR / filename
        gt_path = GT_DIR / f"{os.path.splitext(filename)[0]}.json"
        
        if not gt_path.exists():
            print(f"Skipping {filename}: No Ground Truth JSON found.")
            continue
            
        with open(gt_path, "r", encoding="utf-8") as f:
            ground_truth = json.load(f)
            
        # Run the extraction pipeline
        result = await benchmark_single_invoice(image_path)
        if not result:
            continue
            
        extracted_data = result["extracted_data"].get("invoice_data", result["extracted_data"])
        
        # Evaluate Accuracy
        print("\n--- Evaluation Results ---")
        total, correct, errors = evaluate_accuracy(ground_truth, extracted_data)
        
        accuracy = (correct / total * 100) if total > 0 else 0
        print(f"Field-Level Accuracy: {accuracy:.2f}% ({correct}/{total} fields correct)")
        
        if errors:
            print("Errors:")
            for e in errors:
                print(f"  - {e}")
                
        # Accumulate metrics
        total_ocr_latency += result["ocr_latency"]
        total_ai_latency += result["ai_latency"]
        processed_count += 1

    if processed_count > 0:
        print("\n==========================================")
        print("FINAL BENCHMARK REPORT")
        print("==========================================")
        print(f"Total Invoices Processed: {processed_count}")
        print(f"Average OCR Latency: {total_ocr_latency/processed_count:.2f}s")
        print(f"Average AI Latency: {total_ai_latency/processed_count:.2f}s")

if __name__ == "__main__":
    asyncio.run(main())



if __name__ == "__main__":
    # We use asyncio.run because normalize_invoice is an async function
    asyncio.run(main())



