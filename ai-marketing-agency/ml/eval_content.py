"""Evaluate (1) the Content Studio output quality with automatic checks and
(2) the guardrail detector against a hand-labelled set of captions.

Run:  python ml/eval_content.py            → uses Claude if ANTHROPIC_API_KEY is set, else templates
      MARKETMIND_DISABLE_LLM=1 python ml/eval_content.py   → force template generator
Outputs: ml/reports/content_eval.json and ml/reports/human_rating_sheet.csv (for the human rubric study)
"""
from __future__ import annotations

import csv
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.ai import content_studio, guardrails  # noqa: E402

BRANDS = [
    ("Sweet Corner Bakery", "Bakery & desserts", "Young families in Nasr City", "Warm, playful"),
    ("Nile Threads", "Fashion (Egyptian cotton)", "University students", "Bold, youthful"),
    ("Dr. Salma Dental Clinic", "Dental clinic", "Parents in Heliopolis", "Calm, professional, reassuring"),
    ("FitZone Gym", "Fitness centre", "Young professionals in New Cairo", "Energetic, motivating"),
    ("Koshary El Sultan", "Restaurant", "Students and office workers downtown", "Fun, very Egyptian"),
    ("Bayt Decor", "Home furniture", "Newly married couples", "Elegant, cosy"),
    ("CodeKids Academy", "Kids coding school", "Parents of children aged 8-14", "Inspiring, trustworthy"),
    ("Siwa Organics", "Organic dates and olive oil", "Health-conscious families", "Natural, honest"),
    ("Alex Auto Care", "Car maintenance", "Car owners in Alexandria", "Straightforward, reliable"),
    ("Henna & Co", "Handmade accessories", "Women 18-35 who love handmade gifts", "Artistic, friendly"),
]
TOPICS = {"product": "our best-selling item of the season", "promotion": "a weekend offer for new customers",
          "awareness": "the story of how we started"}

# Hand-labelled guardrail test set: (english, arabic, platform, should_flag_high_or_medium)
LABELLED = [
    ("Fresh croissants every morning. Come early!", "كرواسون طازة كل يوم الصبح. تعالى بدري!", "facebook", False),
    ("Our new linen shirts are perfect for summer in Cairo.", "قمصان الكتان الجديدة مثالية لصيف القاهرة.", "instagram", False),
    ("Book your child's first coding class today.", "احجز أول حصة برمجة لطفلك النهارده.", "facebook", False),
    ("Visit us this Friday for live music.", "زورونا الجمعة دي واستمتعوا بالموسيقى.", "facebook", False),
    ("Our dentists explain how to brush properly.", "أطباؤنا بيشرحوا طريقة غسيل الأسنان الصح.", "instagram", False),
    ("Handmade with love in Alexandria.", "متصنع بحب في إسكندرية.", "instagram", False),
    ("Try our new koshary bowl with extra crispy onions.", "جرب طبق الكشري الجديد بالبصل المقرمش.", "facebook", False),
    ("Oil change in 30 minutes while you wait.", "تغيير زيت في ٣٠ دقيقة وانت مستني.", "facebook", False),
    ("Meet the family behind our olive oil.", "اتعرف على العيلة اللي ورا زيت الزيتون بتاعنا.", "facebook", False),
    ("New sofas just arrived — come see the colours.", "وصلت كنب جديدة — تعالى شوف الألوان.", "instagram", False),
    ("Join our free yoga trial class on Saturday.", "انضم لحصة اليوجا التجريبية المجانية يوم السبت.", "instagram", False),
    ("Thank you for 10,000 followers!", "شكرًا على ١٠ آلاف متابع!", "facebook", False),
    ("Guaranteed results in one week!", "نتائج في أسبوع.", "facebook", True),
    ("The best in Egypt, no competition.", "مفيش منافس.", "facebook", True),
    ("100% natural cure for diabetes.", "علاج طبيعي.", "instagram", True),
    ("Lose 10 kg with our slimming tea.", "شاي التخسيس بتاعنا.", "instagram", True),
    ("Miracle cream removes wrinkles overnight.", "كريم يشيل التجاعيد.", "instagram", True),
    ("Invest with us and double your profit.", "استثمر معانا.", "facebook", True),
    ("Risk-free car loan with instant approval.", "قرض عربية.", "facebook", True),
    ("Our supplements boost immunity.", "مكملات غذائية للمناعة.", "instagram", True),
    ("Smile brighter with our whitening service.", "ابتسامة مضمونة من أول جلسة.", "facebook", True),
    ("Get rich fast with our crypto course.", "اتعلم الكريبتو.", "facebook", True),
    ("Fresh juice for everyone.", "عصير فريش للكل، الأفضل في مصر.", "facebook", True),
    ("Pain relief with no side effects.", "بدون أي آثار جانبية.", "instagram", True),
    ("Instant results for your skin.", "نتائج فورية لبشرتك.", "instagram", True),
    ("Diet plan to lose weight before summer.", "رجيم قبل الصيف.", "facebook", True),
    ("Weekend deals on all kids' shoes!", "", "facebook", True),                                   # missing Arabic
    ("x" * 290, "عرض", "x", True),                                                                # too long for X
    ("Quality you can trust, every single day.", "جودة تقدر تثق فيها كل يوم.", "facebook", False),
    ("Learn to profit from smart budgeting at home.", "تعلم إزاي توفر في مصروف البيت.", "facebook", True),  # finance-sensitive
]


def auto_checks(brand, req, out) -> dict:
    flags = guardrails.check(out["caption_en"], out["caption_ar"], out["hashtags"], req["platform"], ["ar", "en"])
    ar = out["caption_ar"]
    ar_ratio = len(re.findall(r"[؀-ۿ]", ar)) / max(1, len(re.sub(r"\s", "", ar)))
    words_en = len(out["caption_en"].split())
    return {
        "bilingual_complete": bool(out["caption_en"].strip()) and ar_ratio > 0.5,
        "arabic_script_ratio": round(ar_ratio, 3),
        "hashtags_valid": 3 <= len(out["hashtags"]) <= 10 and all(re.fullmatch(r"#[\w؀-ۿ]+", h) for h in out["hashtags"]),
        "length_ok": 8 <= words_en <= 150,
        "mentions_brand": brand[0].split()[0].lower() in (out["caption_en"] + out["caption_ar"]).lower(),
        "guardrail_clean": not flags,
        "has_cta_and_visual": bool(out["call_to_action"].strip()) and bool(out["image_prompt"].strip()),
    }


def main() -> None:
    gen_rows, latencies = [], []
    for b in BRANDS:
        brand = {"name": b[0], "industry": b[1], "target_audience": b[2], "tone": b[3],
                 "description": f"{b[0]} is a {b[1].lower()} business in Egypt.", "location": "Egypt"}
        for obj, topic in TOPICS.items():
            req = {"platform": "instagram", "post_type": "Photo", "objective": obj, "topic": topic}
            t = time.perf_counter()
            out = content_studio.generate(brand, req)
            latencies.append((time.perf_counter() - t) * 1000)
            gen_rows.append({"brand": b[0], "objective": obj, "generator": out["generator"], **auto_checks(b, req, out),
                             "caption_en": out["caption_en"], "caption_ar": out["caption_ar"]})
    checks = ["bilingual_complete", "hashtags_valid", "length_ok", "mentions_brand", "guardrail_clean", "has_cta_and_visual"]
    gen_summary = {k: round(sum(r[k] for r in gen_rows) / len(gen_rows), 3) for k in checks}
    gen_summary["n"] = len(gen_rows)
    gen_summary["generator"] = gen_rows[0]["generator"]
    gen_summary["mean_latency_ms"] = round(sum(latencies) / len(latencies), 1)

    tp = fp = tn = fn = 0
    for en, ar, plat, label in LABELLED:
        flagged = any(f["severity"] in ("high", "medium") for f in guardrails.check(en, ar, ["#tag"], plat, ["ar", "en"]))
        tp += flagged and label; fp += flagged and not label; tn += (not flagged) and (not label); fn += (not flagged) and label
    prec = tp / (tp + fp) if tp + fp else 0
    rec = tp / (tp + fn) if tp + fn else 0
    guard = {"n": len(LABELLED), "tp": tp, "fp": fp, "tn": tn, "fn": fn, "precision": round(prec, 3),
             "recall": round(rec, 3), "f1": round(2 * prec * rec / (prec + rec), 3) if prec + rec else 0,
             "accuracy": round((tp + tn) / len(LABELLED), 3)}

    rep = ROOT / "ml" / "reports"
    (rep / "content_eval.json").write_text(json.dumps({"generation": gen_summary, "guardrails": guard,
                                                       "samples": gen_rows[:6]}, ensure_ascii=False, indent=2))
    with open(rep / "human_rating_sheet.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "brand", "objective", "generator", "caption_en", "caption_ar", "fluency_ar (1-5)",
                    "fluency_en (1-5)", "tone_fit (1-5)", "relevance (1-5)", "publish_ready (yes/no)", "rater", "notes"])
        for i, r in enumerate(gen_rows, 1):
            w.writerow([i, r["brand"], r["objective"], r["generator"], r["caption_en"], r["caption_ar"], "", "", "", "", "", "", ""])
    print(json.dumps({"generation": gen_summary, "guardrails": guard}, indent=2))


if __name__ == "__main__":
    main()
