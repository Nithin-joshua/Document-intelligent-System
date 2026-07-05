"""AI document classification and extraction service with provider fallback logic."""

import os
import json
import httpx
import logging
from fastapi import HTTPException
from app.utils.retry import retry_async

logger = logging.getLogger("document_intelligence.extraction_service")

def clean_json_string(raw_response: str) -> str:
    """Removes LLM markdown code blocks (e.g. ```json ... ```) to extract raw JSON."""
    cleaned = raw_response.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("```", 1)[-1]
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:]
        if cleaned.endswith("```"):
            cleaned = cleaned.rsplit("```", 1)[0]
    return cleaned.strip()

@retry_async(retries=2, delay=1.0, backoff=2.0, exceptions=(httpx.HTTPError,))
async def _call_groq(client: httpx.AsyncClient, final_prompt: str, api_key: str) -> str:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        "messages": [{"role": "user", "content": final_prompt}],
        "temperature": 0.0,
        "response_format": {"type": "json_object"}
    }
    url = os.getenv("GROQ_API_URL", "https://api.groq.com/openai/v1/chat/completions")
    response = await client.post(url, headers=headers, json=payload, timeout=30.0)
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]

@retry_async(retries=2, delay=1.0, backoff=2.0, exceptions=(httpx.HTTPError,))
async def _call_gemini(client: httpx.AsyncClient, final_prompt: str, api_key: str) -> str:
    model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    base_url = os.getenv("GEMINI_API_URL", "https://generativelanguage.googleapis.com/v1beta/models/")
    url = f"{base_url}{model}:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": final_prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.0}
    }
    response = await client.post(url, headers=headers, json=payload, timeout=30.0)
    response.raise_for_status()
    data = response.json()
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError) as e:
        if "promptFeedback" in data:
            raise httpx.HTTPError(f"Gemini prompt blocked: {data['promptFeedback']}")
        raise httpx.HTTPError(f"Unexpected response structure from Gemini API: {data}")

@retry_async(retries=2, delay=1.0, backoff=2.0, exceptions=(httpx.HTTPError,))
async def _call_nvidia(client: httpx.AsyncClient, final_prompt: str, api_key: str) -> str:
    model = os.getenv("NVIDIA_MODEL", "deepseek-ai/deepseek-v3")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": final_prompt}],
        "temperature": 0.0,
        "max_tokens": 4096,
        "response_format": {"type": "json_object"}
    }
    url = os.getenv("NVIDIA_API_URL", "https://integrate.api.nvidia.com/v1/chat/completions")
    response = await client.post(url, headers=headers, json=payload, timeout=30.0)
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]

@retry_async(retries=2, delay=1.0, backoff=2.0, exceptions=(httpx.HTTPError,))
async def _call_huggingface(client: httpx.AsyncClient, final_prompt: str, api_key: str) -> str:
    model = os.getenv("HF_MODEL", "meta-llama/Llama-3.3-70B-Instruct")
    base_url = os.getenv("HF_API_URL", "https://router.huggingface.co/v1/")
    url = f"{base_url.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": final_prompt}],
        "temperature": 0.1,
        "max_tokens": 4096
    }
    payload_json = {**payload, "response_format": {"type": "json_object"}}
    try:
        response = await client.post(url, headers=headers, json=payload_json, timeout=30.0)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 400:
            response = await client.post(url, headers=headers, json=payload, timeout=30.0)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        raise e

async def _call_active_provider(final_prompt: str) -> str:
    """Invokes the active LLM provider in fallback order."""
    api_keys = {
        "groq": os.getenv("GROQ_API_KEY"),
        "gemini": os.getenv("GEMINI_API_KEY"),
        "nvidia": os.getenv("NVIDIA_API_KEY"),
        "huggingface": os.getenv("HF_TOKEN")
    }
    api_keys = {k: v.strip() for k, v in api_keys.items() if v and v.strip()}

    default_order = ["groq", "nvidia", "gemini", "huggingface"]
    custom_order_str = os.getenv("LLM_PROVIDER_ORDER")
    if custom_order_str:
        order = [p.strip().lower() for p in custom_order_str.split(",")]
        order = [p for p in order if p in default_order]
    else:
        order = default_order

    enabled_providers = [p for p in order if p in api_keys]
    if not enabled_providers:
        raise HTTPException(
            status_code=500,
            detail="No LLM provider API keys are configured."
        )

    errors = []
    async with httpx.AsyncClient() as client:
        for provider in enabled_providers:
            api_key = api_keys[provider]
            logger.info(f"Using provider: {provider.upper()}")
            try:
                if provider == "groq":
                    return await _call_groq(client, final_prompt, api_key)
                elif provider == "gemini":
                    return await _call_gemini(client, final_prompt, api_key)
                elif provider == "nvidia":
                    return await _call_nvidia(client, final_prompt, api_key)
                elif provider == "huggingface":
                    return await _call_huggingface(client, final_prompt, api_key)
            except Exception as e:
                err_msg = f"{provider.upper()} provider error: {str(e)}"
                logger.warning(err_msg)
                errors.append(err_msg)

    raise HTTPException(
        status_code=500,
        detail="All configured LLM providers failed: " + "; ".join(errors)
    )

async def classify_document_type(ocr_text: str, available_types: list[str]) -> str:
    """
    Purpose:
        Classify document based on OCR text into one of the available type codes.
    """
    types_list = ", ".join(available_types)
    prompt = (
        f"Analyze the following OCR text and classify it into one of these types: [{types_list}].\n"
        f"Return a JSON object containing exactly one key 'class' with the value matching the code name.\n"
        f"OCR Text:\n{ocr_text[:3000]}"
    )
    try:
        raw_res = await _call_active_provider(prompt)
        cleaned = clean_json_string(raw_res)
        data = json.loads(cleaned)
        cls_val = str(data.get("class", "")).strip().lower()
        if cls_val in available_types:
            return cls_val
    except Exception as e:
        logger.warning("Auto-classification failed: %s", str(e))
    # Fallback to the first available type
    return available_types[0] if available_types else "invoice"

async def extract_document_fields(ocr_text: str, prompt_template: str) -> dict:
    """
    Purpose:
        Normalizes OCR text using dynamic type prompt instructions to structured JSON.
    """
    safe_ocr_text = ocr_text.replace("\\", "/")
    final_prompt = prompt_template.replace("{OCR_TEXT}", safe_ocr_text).replace("{ocr_text}", safe_ocr_text)

    try:
        raw_res = await _call_active_provider(final_prompt)
        cleaned = clean_json_string(raw_res)
        return json.loads(cleaned)
    except Exception as e:
        logger.error("AI dynamic extraction failed: %s", str(e))
        raise HTTPException(status_code=500, detail=f"LLM Extraction failed: {str(e)}")
