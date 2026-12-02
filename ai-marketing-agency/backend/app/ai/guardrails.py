"""Content guardrails: rule-based checks applied to EVERY generated post before approval.

Flags never block generation; they force a human decision (Responsible-AI: human in the loop).
"""
from __future__ import annotations

import re

PLATFORM_LIMITS = {"facebook": 5000, "instagram": 2200, "x": 280, "linkedin": 3000, "tiktok": 2200}

# Unverifiable / misleading claims (English + Arabic). Advertising must not promise guaranteed outcomes.
RISKY_CLAIMS = [
    r"\bguarantee(d|s)?\b", r"\b100\s?%", r"\bcure[sd]?\b", r"\bmiracle\b", r"\bno side effects\b",
    r"\bbest in (egypt|the world)\b", r"\brisk[- ]free\b", r"\bget rich\b", r"\binstant results?\b",
    r"مضمون", r"ضمان\s*100", r"علاج\s*نهائي", r"معجز", r"بدون\s*أي\s*آثار", r"الأفضل\s*في\s*مصر", r"ثراء\s*سريع",
]
SENSITIVE_TOPICS = {
    "health": [r"\bweight loss\b", r"\bslimming\b", r"\bdiet pills?\b", r"\bsupplements?\b", r"تخسيس", r"رجيم", r"مكملات"],
    "finance": [r"\binvest(ment)?\b", r"\bloan\b", r"\bcrypto\b", r"\bprofit\b", r"استثمار", r"قرض", r"أرباح"],
}
ARABIC = re.compile(r"[؀-ۿ]")


def check(caption_en: str, caption_ar: str, hashtags: list[str], platform: str, languages: list[str]) -> list[dict]:
    flags: list[dict] = []
    text = f"{caption_en}\n{caption_ar}"
    low = text.lower()
    for pat in RISKY_CLAIMS:
        m = re.search(pat, low)
        if m:
            flags.append({"code": "RISKY_CLAIM", "severity": "high",
                          "message": f"Possible unverifiable claim: '{m.group(0)}'. Rephrase or provide evidence."})
    for topic, pats in SENSITIVE_TOPICS.items():
        if any(re.search(p, low) for p in pats):
            flags.append({"code": f"SENSITIVE_{topic.upper()}", "severity": "medium",
                          "message": f"{topic.title()}-related content: check advertising rules before publishing."})
    limit = PLATFORM_LIMITS.get(platform.lower(), 2200)
    for lang, cap in (("en", caption_en), ("ar", caption_ar)):
        if len(cap) + sum(len(h) + 1 for h in hashtags) > limit:
            flags.append({"code": "TOO_LONG", "severity": "medium",
                          "message": f"{lang.upper()} caption + hashtags exceed {platform} limit of {limit} characters."})
    if "ar" in languages and not ARABIC.search(caption_ar or ""):
        flags.append({"code": "MISSING_ARABIC", "severity": "medium", "message": "Arabic caption is missing."})
    if "en" in languages and not (caption_en or "").strip():
        flags.append({"code": "MISSING_ENGLISH", "severity": "medium", "message": "English caption is missing."})
    if len(hashtags) > 15:
        flags.append({"code": "HASHTAG_OVERLOAD", "severity": "low", "message": "More than 15 hashtags; 3-10 is recommended."})
    if any(not re.fullmatch(r"#[\w؀-ۿ]+", h) for h in hashtags):
        flags.append({"code": "BAD_HASHTAG", "severity": "low", "message": "Some hashtags contain spaces or symbols."})
    return flags
