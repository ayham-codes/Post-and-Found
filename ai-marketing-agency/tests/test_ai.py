"""Unit tests for AI modules (offline)."""
from datetime import date

from app.ai import campaign_planner, content_studio, engagement, guardrails, scheduler

BRAND = {"name": "Nile Threads", "industry": "Fashion", "description": "Egyptian cotton streetwear brand.",
         "target_audience": "University students, young professionals", "tone": "Bold, youthful",
         "languages": "ar,en", "location": "Alexandria, Egypt"}


def test_template_generator_is_deterministic_and_bilingual():
    req = {"platform": "instagram", "post_type": "Photo", "objective": "product", "topic": "linen summer shirts"}
    a, b = content_studio.generate(BRAND, req), content_studio.generate(BRAND, req)
    assert a == b and a["generator"] == "template"
    assert guardrails.check(a["caption_en"], a["caption_ar"], a["hashtags"], "instagram", ["ar", "en"]) == []


def test_guardrails_detect_arabic_and_english_claims():
    flags = guardrails.check("Best in Egypt, risk-free!", "منتج مضمون", ["#ok"], "facebook", ["ar", "en"])
    assert sum(f["code"] == "RISKY_CLAIM" for f in flags) >= 2


def test_guardrails_length_limit_x():
    flags = guardrails.check("a" * 300, "ب" * 10, ["#x"], "x", ["ar", "en"])
    assert any(f["code"] == "TOO_LONG" for f in flags)


def test_prediction_monotone_tips():
    r = engagement.predict("Link", "product", 7, 3, 12, False)
    for t in r["tips"]:
        assert t["new_probability"] > r["probability_high"]


def test_weekday_convention():
    assert scheduler.weekday_index(date(2026, 12, 6)) == 1  # Sunday
    assert scheduler.weekday_index(date(2026, 12, 5)) == 7  # Saturday


def test_content_mix_matches_objective():
    seq = campaign_planner._objective_sequence("awareness", 10)
    assert seq.count("awareness") == 6 and len(seq) == 10
