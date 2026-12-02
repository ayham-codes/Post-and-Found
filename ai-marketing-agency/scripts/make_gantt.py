"""Draws the project Gantt chart (Appendix A / Charter) → docs/diagrams/gantt.png."""
from datetime import date, timedelta
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

START = date(2026, 9, 6)  # Sunday of week 1
W = lambda n: START + timedelta(weeks=n - 1)
# (task, first week, last week, phase, deliverable)
TASKS = [
    ("Team formation, charter, risk & ethics", 1, 2, "Plan", "D1"),
    ("Problem research & SME interviews", 2, 3, "Plan", "D2"),
    ("Phase 1 report", 3, 4, "Plan", "D2"),
    ("Literature & competitor survey", 3, 5, "Analysis", "D3"),
    ("Requirements, use cases, architecture", 5, 7, "Analysis", "D4"),
    ("Dataset, EDA & model experiments", 6, 8, "AI", "D5"),
    ("AI design dossier", 7, 8, "AI", "D5"),
    ("Methodology & implementation plan", 8, 9, "Build", "D6"),
    ("Backend + database", 8, 11, "Build", "D7"),
    ("Frontend (SPA, RTL)", 9, 12, "Build", "D7"),
    ("AI integration (LLM, predictor, planner)", 9, 12, "Build", "D7"),
    ("Testing, benchmarks, evaluation", 11, 13, "Build", "D7"),
    ("Weekly logs, risk & change log", 1, 14, "Manage", "D8"),
    ("Final thesis", 12, 14, "Deliver", "D9"),
    ("User / admin manual", 13, 13, "Deliver", "D10"),
    ("Pitch deck & poster", 13, 14, "Deliver", "D11–D12"),
    ("Defense rehearsal & live demo", 14, 15, "Deliver", "D13"),
]
COLORS = {"Plan": "#4C78A8", "Analysis": "#72B7B2", "AI": "#E45756", "Build": "#F58518", "Manage": "#9D9DA1", "Deliver": "#54A24B"}


def main(out=Path(__file__).resolve().parents[1] / "docs/diagrams/gantt.png"):
    fig, ax = plt.subplots(figsize=(11, 6.4))
    for i, (name, a, b, ph, d) in enumerate(TASKS):
        s, e = W(a), W(b) + timedelta(days=7)
        ax.barh(i, (e - s).days, left=mdates.date2num(s), color=COLORS[ph], height=0.62, edgecolor="white")
        ax.text(mdates.date2num(e) + 1, i, d, va="center", fontsize=8, color="#333")
    ax.set_yticks(range(len(TASKS)), [t[0] for t in TASKS], fontsize=9)
    ax.invert_yaxis()
    ticks = [W(n) for n in range(1, 17)]
    ax.set_xticks([mdates.date2num(t) for t in ticks], [f"W{n}\n{t:%d %b}" for n, t in enumerate(ticks, 1)], fontsize=7.5)
    ax.set_xlim(mdates.date2num(W(1)) - 1, mdates.date2num(W(16)) + 4)
    ax.grid(axis="x", color="#e5e5e5"); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in COLORS.values()]
    ax.legend(handles, COLORS.keys(), ncol=6, loc="upper center", bbox_to_anchor=(0.45, -0.1), frameon=False, fontsize=9)
    ax.set_title("MarketMind — GRAD 1 project schedule (weeks 1–15, Sep–Dec 2026)", fontsize=12, loc="left")
    fig.tight_layout(); fig.savefig(out, dpi=200); print(out)


if __name__ == "__main__":
    main()
