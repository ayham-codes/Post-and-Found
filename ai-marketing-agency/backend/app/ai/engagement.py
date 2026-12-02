"""Engagement Predictor: loads the trained pipeline and explains its predictions.

Explanations are counterfactual ("what single change would raise the chance most?"),
which business owners can act on directly, instead of opaque feature weights.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

MODEL_PATH = Path(os.environ.get(
    "MARKETMIND_MODEL_PATH",
    Path(__file__).resolve().parents[3] / "ml" / "models" / "engagement_model.joblib",
))

POST_TYPES = ["Photo", "Video", "Link", "Status"]
OBJECTIVE_TO_CATEGORY = {"promotion": "1", "product": "2", "awareness": "3"}
CATEGORY_NAMES = {"1": "promotion / offer", "2": "product showcase", "3": "brand awareness / inspiration"}
WEEKDAYS = {1: "Sunday", 2: "Monday", 3: "Tuesday", 4: "Wednesday", 5: "Thursday", 6: "Friday", 7: "Saturday"}


@lru_cache(maxsize=1)
def _load():
    bundle = joblib.load(MODEL_PATH)
    return bundle["pipeline"], bundle["meta"]


def model_info() -> dict:
    _, meta = _load()
    return meta


def _frame(rows: list[dict]) -> pd.DataFrame:
    return pd.DataFrame([{
        "Type": r["post_type"], "Category": OBJECTIVE_TO_CATEGORY[r["objective"]],
        "Post Month": int(r["month"]), "Post Weekday": int(r["weekday"]),
        "Post Hour": int(r["hour"]), "Paid": int(bool(r.get("paid", False))),
    } for r in rows])


def predict_many(rows: list[dict]) -> list[float]:
    pipe, _ = _load()
    return [float(p) for p in pipe.predict_proba(_frame(rows))[:, 1]]


def label(prob: float) -> str:
    if prob >= 0.65:
        return "High"
    if prob >= 0.45:
        return "Medium"
    return "Low"


def predict(post_type: str, objective: str, month: int, weekday: int, hour: int, paid: bool = False) -> dict:
    """Return probability of high engagement rate plus actionable counterfactual tips."""
    if post_type not in POST_TYPES:
        raise ValueError(f"post_type must be one of {POST_TYPES}")
    if objective not in OBJECTIVE_TO_CATEGORY:
        raise ValueError(f"objective must be one of {list(OBJECTIVE_TO_CATEGORY)}")
    if not (1 <= month <= 12 and 1 <= weekday <= 7 and 0 <= hour <= 23):
        raise ValueError("month 1-12, weekday 1-7, hour 0-23")
    base = dict(post_type=post_type, objective=objective, month=month, weekday=weekday, hour=hour, paid=paid)

    # Counterfactuals: change ONE controllable attribute at a time.
    options: list[tuple[str, dict]] = []
    options += [(f"publish as a {t} post", {**base, "post_type": t}) for t in POST_TYPES if t != post_type]
    options += [(f"publish at {h:02d}:00", {**base, "hour": h}) for h in range(24) if h != hour]
    options += [(f"publish on {WEEKDAYS[d]}", {**base, "weekday": d}) for d in range(1, 8) if d != weekday]
    options.append(("turn paid boosting " + ("off" if paid else "on"), {**base, "paid": not paid}))
    probs = predict_many([base] + [o[1] for o in options])
    p0, alts = probs[0], probs[1:]

    best_per_kind: dict[str, tuple[str, float]] = {}
    for (text, _), p in zip(options, alts):
        kind = text.split(" ")[1] if text.startswith("publish") else "paid"
        kind = {"as": "type", "at": "hour", "on": "weekday"}.get(kind, kind)
        if kind not in best_per_kind or p > best_per_kind[kind][1]:
            best_per_kind[kind] = (text, p)
    tips = [
        {"change": text, "new_probability": round(p, 3), "uplift": round(p - p0, 3)}
        for text, p in sorted(best_per_kind.values(), key=lambda t: -t[1]) if p - p0 >= 0.02
    ]
    return {
        "probability_high": round(p0, 3),
        "label": label(p0),
        "explanation": (
            f"A {post_type.lower()} post for {CATEGORY_NAMES[OBJECTIVE_TO_CATEGORY[objective]]} published on "
            f"{WEEKDAYS[weekday]} at {hour:02d}:00{' with paid boost' if paid else ''} has an estimated "
            f"{p0:.0%} chance of an above-median engagement rate."
        ),
        "tips": tips[:3],
        "disclaimer": "Estimate learned from historical Facebook brand-page data; use as guidance, not a guarantee.",
    }
