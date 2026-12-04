"""Hybrid LLM + Vision + verified knowledge-base advisor for KrishiSathi."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

from PIL import Image

from ml.inference.advisories import get_disease_advisory


def _get_gemini_api_key() -> Optional[str]:
    """Read GEMINI_API_KEY from environment or local .env file."""
    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key.strip()
    env_path = Path(".env")
    if env_path.is_file():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("GEMINI_API_KEY=") and not line.startswith("#"):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def _call_gemini(
    prompt: str,
    image: Optional[Image.Image] = None,
    model_name: str = "gemini-3.5-flash-lite",
) -> Optional[str]:
    """Call Gemini API (text or vision) if GEMINI_API_KEY is configured."""
    api_key = _get_gemini_api_key()
    if not api_key:
        return None
    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        contents: Any = [prompt, image] if image is not None else prompt
        response = client.models.generate_content(model=model_name, contents=contents)
        text = getattr(response, "text", None)
        return text.strip() if text else None
    except Exception:
        return None


def analyze_uncertain_leaf(
    image: Image.Image,
    language: str = "en",
    use_llm: bool = True,
) -> Dict[str, Any]:
    """Analyze any crop/plant leaf using Gemini Vision when local CNN is uncertain."""
    lang = "hi" if language == "hi" else "en"
    lang_label = "simple Hindi (Devanagari)" if lang == "hi" else "simple English"

    if use_llm:
        prompt = (
            f"You are KrishiSathi, an agricultural plant doctor for Indian farmers.\n"
            f"Examine this image carefully. First identify which plant/crop leaf it is "
            f"(or if it is not a plant leaf). Then diagnose any visible disease/pest/deficiency, "
            f"explain WHY it happened, give 2-3 immediate actions, and 2 future prevention tips.\n"
            f"Reply ONLY as valid JSON with keys: display_name, is_healthy (boolean), "
            f"summary, why_it_happened, actions (list of strings), prevention (list of strings).\n"
            f"Write all text values in {lang_label}. Do not invent exact chemical dosages."
        )
        raw = _call_gemini(prompt, image=image)
        if raw:
            cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            try:
                parsed = json.loads(cleaned)
                return {
                    "display_name": str(parsed.get("display_name", "Leaf Analysis")),
                    "is_healthy": bool(parsed.get("is_healthy", False)),
                    "summary": str(parsed.get("summary", "")),
                    "why_it_happened": str(parsed.get("why_it_happened", "")),
                    "actions": list(parsed.get("actions", [])),
                    "prevention": list(parsed.get("prevention", [])),
                    "language": lang,
                    "source": "gemini_vision",
                    "llm_advice": None,
                }
            except (json.JSONDecodeError, TypeError, ValueError):
                pass

    if lang == "hi":
        return {
            "display_name": "अनिश्चित / अन्य फसल की पत्ती (Low Confidence)",
            "is_healthy": False,
            "summary": "ऑफलाइन मॉडल इस फोटो को लेकर निश्चित नहीं है। यह टमाटर, आलू या शिमला मिर्च से अलग फसल की पत्ती हो सकती है।",
            "why_it_happened": "हमारा लोकल MobileNetV2 मॉडल 18 फसलों की 70 रोग श्रेणियों पर प्रशिक्षित है।",
            "actions": [
                "किसी भी फसल की पत्ती की पहचान के लिए GEMINI_API_KEY सेट करके लाइव Vision AI चालू करें।",
                "यदि यह आलू/टमाटर/शिमला मिर्च है, तो साफ रोशनी में पत्ती की नजदीकी फोटो अपलोड करें।",
            ],
            "prevention": [
                "सटीक पहचान के लिए पत्ती को सादे बैकग्राउंड पर रखकर स्पष्ट फोटो लें।",
            ],
            "language": lang,
            "source": "low_confidence_guard",
            "llm_advice": None,
        }

    return {
        "display_name": "Uncertain / Unsupported Crop Leaf",
        "is_healthy": False,
        "summary": "Local model confidence is low. This image may be a different plant species or an unclear photo.",
        "why_it_happened": "The offline MobileNetV2 model is trained on 70 disease classes across 18 crops.",
        "actions": [
            "Set GEMINI_API_KEY to enable universal Gemini Vision analysis for any plant or crop leaf.",
            "If this is Potato, Tomato, or Bell Pepper, upload a clear close-up photo in good lighting.",
        ],
        "prevention": [
            "Capture a sharp, well-lit close-up of a single leaf against a plain background.",
        ],
        "language": lang,
        "source": "low_confidence_guard",
        "llm_advice": None,
    }


def analyze_uncertain_soil(
    image: Image.Image,
    language: str = "en",
    use_llm: bool = True,
) -> Dict[str, Any]:
    """Analyze any soil photo using Vision AI when local soil model is uncertain."""
    lang = "hi" if language == "hi" else "en"
    lang_label = "simple Hindi (Devanagari)" if lang == "hi" else "simple English"

    if use_llm:
        prompt = (
            f"You are KrishiSathi, an Indian soil and agronomy expert.\n"
            f"Examine this soil image and identify the Indian soil type "
            f"(e.g., Alluvial, Black/Regur, Red, Laterite, Clay, Sandy/Desert, Peaty, Yellow).\n"
            f"Reply ONLY as valid JSON with keys: display_name, summary, recommended_crops, "
            f"actions (2 practical soil improvement tips), prevention (2 long-term soil care tips).\n"
            f"Write all text values in {lang_label}."
        )
        raw = _call_gemini(prompt, image=image)
        if raw:
            cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            try:
                parsed = json.loads(cleaned)
                raw_crops = parsed.get("recommended_crops", "")
                crops = (
                    ", ".join(str(c) for c in raw_crops)
                    if isinstance(raw_crops, list)
                    else str(raw_crops)
                )
                return {
                    "display_name": str(parsed.get("display_name", "Soil Analysis")),
                    "is_healthy": True,
                    "summary": str(parsed.get("summary", "")),
                    "why_it_happened": crops,
                    "recommended_crops": crops,
                    "actions": list(parsed.get("actions", [])),
                    "prevention": list(parsed.get("prevention", [])),
                    "language": lang,
                    "source": "gemini_vision",
                    "llm_advice": None,
                }
            except (json.JSONDecodeError, TypeError, ValueError):
                pass

    if lang == "hi":
        return {
            "display_name": "अनिश्चित मिट्टी प्रकार (Low Confidence)",
            "is_healthy": True,
            "summary": "ऑफलाइन मिट्टी मॉडल इस फोटो को लेकर पूरी तरह निश्चित नहीं है।",
            "why_it_happened": "उपयुक्त फसलें: सही फसल चुनने के लिए साफ रोशनी में मिट्टी की नजदीकी फोटो लें।",
            "recommended_crops": "स्पष्ट फोटो आवश्यक",
            "actions": ["नजदीकी कृषि केंद्र से मिट्टी का pH और NPK परीक्षण कराएं।"],
            "prevention": ["हर सीजन जैविक खाद मिलाएं और फसल चक्र अपनाएं।"],
            "language": lang,
            "source": "low_confidence_soil_guard",
            "llm_advice": None,
        }

    return {
        "display_name": "Uncertain Soil Type (Low Confidence)",
        "is_healthy": True,
        "summary": "Local soil model confidence is low on this image.",
        "why_it_happened": "Best Crops: Capture a clear, well-lit close-up of bare soil for accurate classification.",
        "recommended_crops": "Clear soil photo needed",
        "actions": ["Test soil pH and NPK at your nearest Soil Testing Lab."],
        "prevention": ["Add organic compost every season and practice crop rotation."],
        "language": lang,
        "source": "low_confidence_soil_guard",
        "llm_advice": None,
    }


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
            f"Summary: {base['summary']}\n"
            f"Why it happened: {base['why_it_happened']}\n"
            f"Farmer's question: {question}\n"
            f"Reply in {lang_label} in 3-4 clear, practical sentences. "
            f"Do not invent exact chemical dosages; advise consulting a local agri-expert for dosage."
        )
    else:
        prompt = (
            f"You are KrishiSathi, a helpful agricultural assistant for Indian farmers.\n"
            f"Detected leaf condition: {base['display_name']} (confidence: {confidence:.1%}).\n"
            f"Summary: {base['summary']}\n"
            f"Give 1 short, practical farmer tip in {lang_label} (max 45 words). "
            f"Do not invent exact chemical dosages."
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
