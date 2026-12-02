"""AI Content Studio: bilingual (Arabic/English) social-media copy generation.

Two generators share one output schema:
  * "claude"   – Anthropic Claude via the Messages API with a JSON-schema constrained output
                 (used when ANTHROPIC_API_KEY or another Anthropic credential is configured);
  * "template" – deterministic bilingual templates, used offline / in tests / if the API fails.
Every result is passed through guardrails.check() by the caller.
"""
from __future__ import annotations

import json
import logging
import os
import random
import re

log = logging.getLogger("marketmind.content")

MODEL = os.environ.get("MARKETMIND_LLM_MODEL", "claude-opus-5-5")

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "caption_en": {"type": "string"},
        "caption_ar": {"type": "string"},
        "hashtags": {"type": "array", "items": {"type": "string"}},
        "call_to_action": {"type": "string"},
        "image_prompt": {"type": "string"},
        "rationale": {"type": "string"},
    },
    "required": ["caption_en", "caption_ar", "hashtags", "call_to_action", "image_prompt", "rationale"],
    "additionalProperties": False,
}

SYSTEM_PROMPT = """You are the senior copywriter of MarketMind, a virtual marketing agency for small and medium
businesses in Egypt. Write one social-media post for the brand described by the user.

Rules:
- caption_ar must be natural Egyptian-friendly Modern Standard Arabic (light Egyptian colloquial is fine);
  caption_en must be natural English. They convey the same message; do not translate word-for-word.
- Match the brand tone exactly. Keep each caption within the platform's typical length (Instagram/Facebook:
  40-120 words; X: under 240 characters).
- 3 to 8 hashtags, each starting with '#', no spaces, mixing Arabic and English where relevant.
- Never invent facts: no prices, discounts, awards, statistics, or guarantees that are not in the brief.
  Never claim medical, financial, or "100%"/"guaranteed" results.
- image_prompt: one sentence describing a photo/visual the owner can shoot or generate.
- rationale: one sentence explaining the creative choice for the business owner.
Return only the JSON object."""


def _has_credentials() -> bool:
    if os.environ.get("MARKETMIND_DISABLE_LLM") == "1":
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"))


def _brief(brand: dict, req: dict) -> str:
    return (
        f"Brand: {brand['name']} ({brand['industry']}, {brand.get('location', 'Egypt')})\n"
        f"Description: {brand['description']}\n"
        f"Target audience: {brand['target_audience']}\n"
        f"Tone of voice: {brand['tone']}\n"
        f"Platform: {req['platform']}\nPost format: {req['post_type']}\n"
        f"Objective: {req['objective']}\nTopic / offer details: {req['topic']}"
        f"{(' / ' + req['topic_ar']) if req.get('topic_ar') else ''}\n"
        f"Extra instructions: {req.get('extra') or 'none'}"
    )


def _generate_claude(brand: dict, req: dict) -> dict:
    import anthropic  # imported lazily so the offline mode has no hard dependency on network access

    client = anthropic.Anthropic()
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": _brief(brand, req)}],
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": OUTPUT_SCHEMA}},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",  # if a safety classifier declines, the API retries on a fallback model
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Model declined the request")
    text = next(b.text for b in response.content if b.type == "text")
    data = json.loads(text)
    data["hashtags"] = [h if h.startswith("#") else f"#{h}" for h in data["hashtags"]]
    return data


# ---------------------------------------------------------------- template generator
TEMPLATES = {
    "promotion": {
        "en": ["Something special is waiting for you at {name}! {topic}. Don't miss it — {aud} deserve the best.",
               "{name} has news for you: {topic}. Limited time only, so plan your visit today!"],
        "ar": ["في حاجة مميزة مستنياك في {name}! {topic_ar}. ماتفوتش الفرصة.",
               "{name} عنده ليك خبر حلو: {topic_ar}. لفترة محدودة، خطط لزيارتك النهارده!"],
        "cta_en": "Send us a message to book now", "cta_ar": "ابعتلنا رسالة واحجز دلوقتي",
    },
    "product": {
        "en": ["Meet {topic} from {name} — made for {aud}. Crafted with care, ready for you.",
               "Discover {topic} at {name}. Quality you can see, made for {aud}."],
        "ar": ["اتعرف على {topic_ar} من {name} — معمول مخصوص ليك. بعناية وجودة.",
               "اكتشف {topic_ar} في {name}. جودة تقدر تشوفها بنفسك."],
        "cta_en": "Tap the link to order", "cta_ar": "اضغط على اللينك واطلب",
    },
    "awareness": {
        "en": ["At {name}, we believe in {topic}. That's why {aud} keep coming back.",
               "Behind every day at {name} there's a story: {topic}. Thank you for being part of it."],
        "ar": ["في {name} بنؤمن بـ {topic_ar}. وده السبب إن عملاءنا بيرجعولنا دايمًا.",
               "ورا كل يوم في {name} في حكاية: {topic_ar}. شكرًا إنك جزء منها."],
        "cta_en": "Follow us for more", "cta_ar": "تابعنا عشان تشوف أكتر",
    },
}


# Used when the owner gives no Arabic topic, so the Arabic caption never mixes scripts mid-sentence.
GENERIC_AR = {"promotion": "عرض خاص لفترة محدودة", "product": "منتجنا الجديد", "awareness": "الجودة والاهتمام بكل تفصيلة"}


def _tag(word: str) -> str:
    return "#" + re.sub(r"[^\w؀-ۿ]", "", word.title().replace(" ", ""))


def _generate_template(brand: dict, req: dict, seed: int | None = None) -> dict:
    rnd = random.Random(seed if seed is not None else hash((brand["name"], req["topic"])))
    t = TEMPLATES[req["objective"]]
    aud = brand["target_audience"].split(",")[0].strip().lower() or "our customers"
    topic = req["topic"].strip().rstrip(".")
    has_ar = bool(re.search(r"[\u0600-\u06FF]", req.get("topic_ar") or ""))
    fill = {"name": brand["name"], "topic": topic, "aud": aud,
            "topic_ar": req["topic_ar"].strip().rstrip(".") if has_ar else GENERIC_AR[req["objective"]]}
    cap_en = rnd.choice(t["en"]).format(**fill) + f" {t['cta_en']}."
    cap_ar = rnd.choice(t["ar"]).format(**fill) + f" {t['cta_ar']}."
    words = [brand["name"], brand["industry"], brand.get("location", "Egypt")] + \
            [w for w in re.findall(r"[A-Za-z]{4,}", topic)][:2]
    tags = list(dict.fromkeys(_tag(w) for w in words if w))[:6] + ["#مصر"]
    return {
        "caption_en": cap_en, "caption_ar": cap_ar, "hashtags": tags,
        "call_to_action": t["cta_en"],
        "image_prompt": f"Bright, natural-light {req['post_type'].lower()} of {topic} at {brand['name']}, "
                        f"styled for {req['platform']}",
        "rationale": f"Template for a '{req['objective']}' objective using the brand name and audience; "
                     f"edit freely before publishing.",
    }


def generate(brand: dict, req: dict) -> dict:
    """Return content dict + 'generator' field ('claude' or 'template')."""
    if _has_credentials():
        try:
            out = _generate_claude(brand, req)
            out["generator"] = "claude"
            return out
        except Exception as exc:  # network, auth, refusal, schema → degrade gracefully
            log.warning("LLM generation failed, using template fallback: %s", exc)
    out = _generate_template(brand, req)
    out["generator"] = "template"
    return out
