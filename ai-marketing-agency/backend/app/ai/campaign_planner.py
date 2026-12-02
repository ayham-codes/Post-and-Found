"""Campaign Planner: builds a multi-week content calendar.

Pipeline: objective → content-mix (pillars) → post formats → Smart Scheduler slots →
Content Studio captions → guardrail flags → paid-boost budget split.
"""
from __future__ import annotations

from datetime import date

from . import content_studio, guardrails, scheduler

# Share of posts per pillar for each campaign objective (sums to 1).
CONTENT_MIX = {
    "promotion": {"promotion": 0.5, "product": 0.3, "awareness": 0.2},
    "product":   {"promotion": 0.2, "product": 0.6, "awareness": 0.2},
    "awareness": {"promotion": 0.1, "product": 0.3, "awareness": 0.6},
}
FORMAT_ROTATION = ["Photo", "Video", "Photo", "Status", "Photo", "Link"]
PILLAR_TOPICS = {
    "promotion": "a limited-time offer on {focus}",
    "product": "our {focus}",
    "awareness": "the story and values behind {brand}",
}


def _objective_sequence(objective: str, n: int) -> list[str]:
    mix = CONTENT_MIX[objective]
    counts = {k: round(v * n) for k, v in mix.items()}
    while sum(counts.values()) != n:  # fix rounding
        k = max(mix, key=mix.get)
        counts[k] += 1 if sum(counts.values()) < n else -1
    seq: list[str] = []
    while len(seq) < n:  # interleave pillars instead of grouping them
        for k in sorted(counts, key=lambda k: -mix[k]):
            if counts[k] > 0:
                seq.append(k)
                counts[k] -= 1
    return seq[:n]


def plan(brand: dict, name: str, objective: str, start: date, weeks: int, posts_per_week: int,
         budget_egp: float, focus: str, platform: str = "facebook") -> dict:
    n = weeks * posts_per_week
    objectives = _objective_sequence(objective, n)
    formats = [FORMAT_ROTATION[i % len(FORMAT_ROTATION)] for i in range(n)]
    # Paid boosts go to the pillar that matches the campaign objective (max 1 per week).
    paid = [False] * n
    boosted = 0
    for i, o in enumerate(objectives):
        if budget_egp > 0 and o == objective and boosted < weeks:
            paid[i] = True
            boosted += 1
    slots = scheduler.slots_for_campaign(start, weeks, posts_per_week, formats, objectives, paid)
    per_boost = round(budget_egp / boosted, 2) if boosted else 0.0
    langs = brand.get("languages", "ar,en").split(",")
    posts = []
    for s in slots:
        topic = PILLAR_TOPICS[s["objective"]].format(focus=focus, brand=brand["name"])
        req = {"platform": platform, "post_type": s["post_type"], "objective": s["objective"], "topic": topic}
        c = content_studio.generate(brand, req)
        flags = guardrails.check(c["caption_en"], c["caption_ar"], c["hashtags"], platform, langs)
        posts.append({**s, **req, **c, "guardrail_flags": flags,
                      "boost_budget_egp": per_boost if s["paid"] else 0.0})
    avg = sum(p["probability_high"] for p in posts) / max(len(posts), 1)
    return {
        "name": name, "objective": objective, "weeks": weeks, "posts_per_week": posts_per_week,
        "budget_egp": budget_egp, "platform": platform, "focus": focus,
        "summary": {
            "total_posts": n, "boosted_posts": boosted, "boost_budget_per_post_egp": per_boost,
            "avg_probability_high": round(avg, 3),
            "content_mix": {k: objectives.count(k) for k in CONTENT_MIX[objective]},
        },
        "posts": posts,
    }
