"""Smart Scheduler: ranks (weekday, hour) slots with the Engagement Predictor."""
from __future__ import annotations

from datetime import date, datetime, timedelta

from . import engagement

# Reasonable publishing window for an Egyptian audience (08:00-23:00 local time).
DEFAULT_HOURS = list(range(8, 24))


def best_slots(post_type: str, objective: str, month: int, paid: bool = False, top_k: int = 3,
               hours: list[int] | None = None) -> list[dict]:
    hours = hours or DEFAULT_HOURS
    grid = [dict(post_type=post_type, objective=objective, month=month, weekday=d, hour=h, paid=paid)
            for d in range(1, 8) for h in hours]
    probs = engagement.predict_many(grid)
    ranked = sorted(zip(grid, probs), key=lambda t: -t[1])
    out, used_days = [], set()
    for g, p in ranked:  # diversify: at most one slot per weekday in the top-k
        if g["weekday"] in used_days:
            continue
        used_days.add(g["weekday"])
        out.append({"weekday": g["weekday"], "weekday_name": engagement.WEEKDAYS[g["weekday"]],
                    "hour": g["hour"], "probability_high": round(p, 3), "label": engagement.label(p)})
        if len(out) == top_k:
            break
    return out


def weekday_index(d: date) -> int:
    """Dataset convention 1=Sunday ... 7=Saturday."""
    return (d.isoweekday() % 7) + 1


def slots_for_campaign(start: date, weeks: int, posts_per_week: int, post_types: list[str], objectives: list[str],
                       paid_flags: list[bool]) -> list[dict]:
    """Assign each planned post a concrete datetime: best predicted hour on distinct days of each week."""
    plan = []
    i = 0
    for w in range(weeks):
        week_start = start + timedelta(days=7 * w)
        days = [week_start + timedelta(days=k) for k in range(7)]
        taken: set[date] = set()
        for _ in range(posts_per_week):
            pt, obj, paid = post_types[i % len(post_types)], objectives[i % len(objectives)], paid_flags[i % len(paid_flags)]
            cands = [dict(post_type=pt, objective=obj, month=d.month, weekday=weekday_index(d), hour=h, paid=paid, _d=d)
                     for d in days if d not in taken for h in DEFAULT_HOURS]
            probs = engagement.predict_many(cands)
            c, p = max(zip(cands, probs), key=lambda t: t[1])
            taken.add(c["_d"])
            plan.append({"index": i, "datetime": datetime(c["_d"].year, c["_d"].month, c["_d"].day, c["hour"]).isoformat(),
                         "post_type": pt, "objective": obj, "paid": paid, "probability_high": round(p, 3)})
            i += 1
    return sorted(plan, key=lambda x: x["datetime"])
