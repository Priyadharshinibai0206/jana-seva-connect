
import json
import re
import logging

from groq import Groq
from flask import current_app


DEPARTMENTS = [
    "Electricity",
    "Water Supply",
    "Roads",
    "Sanitation and Drainage",
    "Garbage Collection",
    "Public Health",
]

KEYWORDS = [
    ("Electricity", "street_light", ["street light", "streetlight", "lamp post", "தெரு விளக்கு"]),
    ("Electricity", "live_wire", ["live wire", "electric wire", "தொங்கும் கம்பி"]),
    ("Electricity", "power_cut", ["no electricity", "power cut", "no power", "current illa", "மின்சாரம் இல்லை"]),
    ("Water Supply", "water_shortage", ["no water", "water shortage", "water supply", "தண்ணீர் வரவில்லை"]),
    ("Water Supply", "water_leak", ["water leak", "pipe leak", "குழாய் உடைப்பு"]),
    ("Roads", "pothole", ["pothole", "road hole", "பள்ளம்"]),
    ("Roads", "road_damage", ["damaged road", "broken road", "road is damaged"]),
    ("Sanitation and Drainage", "drain_blockage", ["drain blocked", "drainage blocked", "blocked drain", "சாக்கடை அடைப்பு"]),
    ("Sanitation and Drainage", "drain_overflow", ["drain overflow", "sewage overflow", "சாக்கடை நீர்"]),
    ("Garbage Collection", "missed_pickup", ["garbage not collected", "waste not collected", "trash not collected", "குப்பை எடுக்கவில்லை"]),
    ("Garbage Collection", "garbage_dump", ["garbage dump", "waste dumped", "குப்பை"]),
    ("Public Health", "mosquito_breeding", ["mosquito", "mosquitoes", "கொசு"]),
    ("Public Health", "public_health_hazard", ["disease", "health hazard", "contamination", "தொற்று"]),
]


def _fallback_analysis(text, language):
    lowered = text.lower()

    department = "Public Health"
    issue_type = "general_public_health"

    for dept, issue, terms in KEYWORDS:
        if any(term in lowered for term in terms):
            department, issue_type = dept, issue
            break

    urgent_terms = [
        "fire", "electrocut", "live wire", "accident", "overflow",
        "மின்சாரம் தாக்க", "தீ", "விபத்து"
    ]

    severity = 5 if any(term in lowered for term in urgent_terms) else 3

    return {
        "department": department,
        "issue_type": issue_type,
        "severity": severity,
        "summary": text[:180],
        "english_translation": (
            text if language in ("en", "english") else None
        ),
        "needs_review": True,
        "ai_used": False,
    }


def _parse_ai_response(content):
    """Safely extract JSON from the AI response."""

    if not content:
        raise ValueError("AI returned an empty response")

    content = content.strip()

    # Remove Markdown code fences if present.
    content = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        content,
        flags=re.IGNORECASE
    ).strip()

    # Find the beginning of the JSON object.
    start = content.find("{")

    if start == -1:
        raise ValueError("No JSON object found in AI response")

    data, _ = json.JSONDecoder().raw_decode(content[start:])

    if not isinstance(data, dict):
        raise ValueError("AI response is not a JSON object")

    return data


def analyze_complaint(text, language="auto"):
    """Use Groq when configured; return fallback analysis on failure."""

    api_key = current_app.config.get("GROQ_API_KEY")
    ai_enabled = current_app.config.get("AI_ENABLED", True)

    print("GROQ KEY LOADED:", bool(api_key))
    print("AI ENABLED:", ai_enabled)
    print("GROQ MODEL:", current_app.config.get("GROQ_TEXT_MODEL"))

    if not api_key or not ai_enabled:
        return _fallback_analysis(text, language)

    try:
        client = Groq(api_key=api_key)

        prompt = f"""
Analyse this municipal complaint.

The resident may use English, Tamil, Tanglish, Hindi, or Hinglish.

Choose exactly one department from:
{", ".join(DEPARTMENTS)}

Return one valid JSON object with these keys:
department, issue_type, severity, summary, english_translation.

Rules:
- severity must be an integer from 1 to 5.
- issue_type must be a short snake_case label.
- summary must be a short English summary.
- english_translation must translate the full complaint into English.
- Do not invent addresses or facts.
- Street lights belong to Electricity.
- Garbage pickup complaints belong to Garbage Collection.
- Drainage and sewage complaints belong to Sanitation and Drainage.
- Health hazards and mosquito complaints belong to Public Health.
- If uncertain, choose the closest department.
- Do not include Markdown or explanations outside the JSON object.

Resident language: {language}

Complaint:
{text}
"""

        result = client.chat.completions.create(
            model=current_app.config["GROQ_TEXT_MODEL"],
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You classify municipal complaints and translate "
                        "them accurately. Return only a valid JSON object."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0.1,
            max_completion_tokens=700,
        )

        content = result.choices[0].message.content
        data = _parse_ai_response(content)

        department = data.get("department")

        if department not in DEPARTMENTS:
            raise ValueError("AI returned an unknown department")

        severity = int(data.get("severity", 3))
        severity = max(1, min(5, severity))

        issue_type = re.sub(
            r"[^a-z0-9_]",
            "",
            str(data.get("issue_type", "general_issue")).lower()
        )

        if not issue_type:
            issue_type = "general_issue"

        translation = str(
            data.get("english_translation") or ""
        ).strip()

        return {
            "department": department,
            "issue_type": issue_type,
            "severity": severity,
            "summary": str(
                data.get("summary") or text[:180]
            )[:500],
            "english_translation": translation or None,
            "needs_review": False,
            "ai_used": True,
        }

    except Exception:
        logging.exception("GROQ COMPLAINT ANALYSIS FAILED")
        return _fallback_analysis(text, language)


def transcribe_audio(audio_file, filename, language="auto"):
    api_key = current_app.config.get("GROQ_API_KEY")

    if not api_key or not current_app.config.get("AI_ENABLED", True):
        raise RuntimeError(
            "Voice transcription is unavailable. Please type your complaint."
        )

    client = Groq(api_key=api_key)

    kwargs = {
        "file": (filename, audio_file.read()),
        "model": current_app.config["GROQ_AUDIO_MODEL"],
        "response_format": "json",
        "temperature": 0.0,
    }

    language_codes = {
        "english": "en",
        "en": "en",
        "tamil": "ta",
        "ta": "ta",
        "hindi": "hi",
        "hi": "hi",
    }

    if language in language_codes:
        kwargs["language"] = language_codes[language]

    result = client.audio.transcriptions.create(**kwargs)

    return result.text
