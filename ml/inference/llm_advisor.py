"""Hybrid LLM + verified knowledge-base advisor for KrishiSathi."""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

from ml.inference.advisories import get_disease_advisory


def _call_gemini(prompt: str, model_name: str = "gemini-2.5-flash") -> Optional[str]:
    """Call Gemini API if GEMINI_API_KEY is configured; return None on fallback."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        text = getattr(response, "text", None)
        return text.strip() if text else None
    except Exception:
        return None


def generate_hybrid_advisory(
    class_name: str,
    confidence: float,
    language: str = "en",
    use_llm: bool = True,
    question: Optional[str] = None,
) -> Dict[str, Any]:
    """Return verified advisory enriched with Gemini LLM guidance when available."""
    base = get_disease_advisory(class_name, language=language)
    lang_label = "Hindi (simple Devanagari)" if base["language"] == "hi" else "simple English"

    if not use_llm:
        return {**base, "llm_advice": None}

    if question:
        prompt = (
            f"You are KrishiSathi, a helpful agricultural assistant for Indian farmers.\n"
            f"Detected leaf condition: {base['display_name']} (confidence: {confidence:.1%}).\n"
            f"Verified base guidance: {base['summary']} Actions: {'; '.join(base['actions'])}.\n"
            f"Farmer's question: {question}\n"
            f"Reply in {lang_label} in 3-4 clear, practical sentences. "
            f"Do not invent exact chemical dosages; advise consulting a local agri-expert for dosage."
        )
    else:
        prompt = (
            f"You are KrishiSathi, a helpful agricultural assistant for Indian farmers.\n"
            f"Detected leaf condition: {base['display_name']} (confidence: {confidence:.1%}).\n"
            f"Verified summary: {base['summary']}\n"
            f"Give a short, warm, farmer-friendly explanation and 1-2 practical prevention tips in {lang_label} "
            f"(max 60 words). Do not invent exact chemical dosages."
        )

    llm_text = _call_gemini(prompt)
    if llm_text:
        return {
            **base,
            "llm_advice": llm_text,
            "source": "hybrid_gemini",
        }

    fallback_note = (
        "नोट: ऊपर दी गई सलाह हमारे सत्यापित कृषि ज्ञान आधार (Verified Knowledge Base) से है।"
        if base["language"] == "hi"
        else "Note: Showing verified offline advisory (configure GEMINI_API_KEY for live AI Q&A)."
    )
    return {
        **base,
        "llm_advice": fallback_note if question else None,
        "source": "verified_kb_fallback",
    }
