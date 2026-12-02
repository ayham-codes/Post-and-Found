"""Train and evaluate the MarketMind Engagement Predictor.

Input data : ml/data/dataset_Facebook.csv (UCI "Facebook metrics", Moro et al. 2016)
Outputs    : ml/models/engagement_model.joblib   (best pipeline + metadata)
             ml/reports/engagement_metrics.json  (all experiment numbers)
             ml/reports/figures/*.png            (EDA, confusion matrix, ROC, importances)

Task: given only information that is known BEFORE a post is published
(post type, content category, month, weekday, hour, paid boost), predict whether
the post will achieve a HIGH engagement rate, where
    engagement rate (by reach) = Total Interactions / Lifetime Post Total Reach
and HIGH means >= the training-split median. A rate (not a raw count) is used so the
prediction transfers to pages of different sizes; alternatives are compared in the report.

Run:  python ml/train_engagement.py
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    RocCurveDisplay,
    accuracy_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "dataset_Facebook.csv"
MODEL_OUT = ROOT / "models" / "engagement_model.joblib"
REPORT_OUT = ROOT / "reports" / "engagement_metrics.json"
FIG = ROOT / "reports" / "figures"
SEED = 42

CATEGORICAL = ["Type", "Category"]
NUMERIC = ["Post Month", "Post Weekday", "Post Hour", "Paid"]
FEATURES = CATEGORICAL + NUMERIC


def cyclical(X: pd.DataFrame) -> np.ndarray:
    """Encode month/weekday/hour as sin/cos so 23:00 is close to 00:00."""
    X = X.astype(float)
    out = [
        np.sin(2 * np.pi * X["Post Month"] / 12), np.cos(2 * np.pi * X["Post Month"] / 12),
        np.sin(2 * np.pi * X["Post Weekday"] / 7), np.cos(2 * np.pi * X["Post Weekday"] / 7),
        np.sin(2 * np.pi * X["Post Hour"] / 24), np.cos(2 * np.pi * X["Post Hour"] / 24),
        X["Paid"],
    ]
    return np.column_stack(out)


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA, sep=";")
    raw_rows = len(df)
    df = df.dropna(subset=FEATURES + ["Total Interactions"]).copy()
    df["Category"] = df["Category"].astype(int).astype(str)
    df["Paid"] = df["Paid"].astype(int)
    df = df[df["Lifetime Post Total Reach"] > 0]
    df["engagement_rate"] = df["Total Interactions"] / df["Lifetime Post Total Reach"]
    print(f"Loaded {raw_rows} rows, {len(df)} after dropping rows with missing values")
    return df


def build_models() -> dict[str, Pipeline]:
    onehot = OneHotEncoder(handle_unknown="ignore")
    lin_pre = ColumnTransformer([
        ("cat", onehot, CATEGORICAL),
        ("cyc", Pipeline([("cyc", FunctionTransformer(cyclical)), ("sc", StandardScaler())]), NUMERIC),
    ])
    tree_pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("num", "passthrough", NUMERIC),
    ])
    return {
        "Majority baseline": Pipeline([("pre", tree_pre), ("clf", DummyClassifier(strategy="most_frequent"))]),
        "Logistic Regression": Pipeline([("pre", lin_pre), ("clf", LogisticRegression(max_iter=2000, C=1.0))]),
        "Random Forest": Pipeline([("pre", tree_pre), ("clf", RandomForestClassifier(
            n_estimators=400, max_depth=6, min_samples_leaf=5, random_state=SEED))]),
        "Gradient Boosting": Pipeline([("pre", tree_pre), ("clf", GradientBoostingClassifier(
            n_estimators=200, max_depth=2, learning_rate=0.05, subsample=0.8, random_state=SEED))]),
    }


def eda(df: pd.DataFrame, threshold: float) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(14, 3.8))
    df["engagement_rate"].clip(upper=df["engagement_rate"].quantile(0.97)).hist(bins=40, ax=axes[0], color="#4C6EF5")
    axes[0].axvline(threshold, color="#E8590C", ls="--", label=f"median = {threshold:.3f}")
    axes[0].set_title("Engagement rate per post (clipped at p97)")
    axes[0].legend()
    df.groupby("Type")["engagement_rate"].median().sort_values().plot.barh(ax=axes[1], color="#4C6EF5")
    axes[1].set_title("Median engagement rate by post type")
    df.groupby("Post Hour")["high"].mean().plot(ax=axes[2], marker="o", color="#4C6EF5")
    axes[2].set_title("Share of high-engagement posts by hour")
    axes[2].set_ylim(0, 1)
    for a in axes:
        a.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG / "eda_engagement.png", dpi=200)
    plt.close(fig)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    df = load()
    X = df[FEATURES]
    y_raw = df["engagement_rate"].values

    X_tr, X_te, yr_tr, yr_te = train_test_split(X, y_raw, test_size=0.2, random_state=SEED)
    threshold = float(np.median(yr_tr))           # label threshold from TRAIN split only (no leakage)
    y_tr = (yr_tr >= threshold).astype(int)
    y_te = (yr_te >= threshold).astype(int)
    df["high"] = (df["engagement_rate"] >= threshold).astype(int)
    eda(df, threshold)

    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=SEED)
    scoring = {"accuracy": "accuracy", "precision": "precision", "recall": "recall", "f1": "f1", "roc_auc": "roc_auc"}
    results: dict[str, dict] = {}
    models = build_models()
    for name, pipe in models.items():
        cvres = cross_validate(pipe, X_tr, y_tr, cv=cv, scoring=scoring)
        results[name] = {m: {"mean": float(np.mean(cvres[f"test_{m}"])), "std": float(np.std(cvres[f"test_{m}"]))}
                         for m in scoring}
        print(f"{name:22s} CV F1={results[name]['f1']['mean']:.3f}±{results[name]['f1']['std']:.3f} "
              f"AUC={results[name]['roc_auc']['mean']:.3f}")

    candidates = {k: v for k, v in results.items() if k != "Majority baseline"}
    best_name = max(candidates, key=lambda k: candidates[k]["roc_auc"]["mean"])
    best = models[best_name].fit(X_tr, y_tr)

    t0 = time.perf_counter()
    proba = best.predict_proba(X_te)[:, 1]
    latency_ms = (time.perf_counter() - t0) * 1000 / len(X_te)
    pred = (proba >= 0.5).astype(int)
    test = {
        "accuracy": accuracy_score(y_te, pred), "precision": precision_score(y_te, pred),
        "recall": recall_score(y_te, pred), "f1": f1_score(y_te, pred), "roc_auc": roc_auc_score(y_te, proba),
        "n_test": int(len(y_te)), "positives_in_test": int(y_te.sum()),
        "latency_ms_per_post": latency_ms,
    }
    print(f"\nBest = {best_name}; held-out test: " + ", ".join(f"{k}={v:.3f}" for k, v in test.items() if isinstance(v, float)))
    print(classification_report(y_te, pred, target_names=["low", "high"]))

    # Ablation: how much does the paid boost alone explain?
    ablation = {}
    for drop in ["Paid", "Type", "Post Hour"]:
        feats = [f for f in FEATURES if f != drop]
        cat = [c for c in CATEGORICAL if c in feats]
        num = [n for n in NUMERIC if n in feats]
        pipe = Pipeline([("pre", ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), cat), ("num", "passthrough", num)])),
                         ("clf", models[best_name].named_steps["clf"].__class__(**models[best_name].named_steps["clf"].get_params()))])
        auc = cross_validate(pipe, X_tr[feats], y_tr, cv=cv, scoring="roc_auc")["test_score"]
        ablation[f"without {drop}"] = float(np.mean(auc))

    # Target-definition experiment (why engagement RATE was chosen)
    alt_targets = {
        "Total interactions (count)": df.loc[X_tr.index, "Total Interactions"],
        "Lifetime engaged users (count)": df.loc[X_tr.index, "Lifetime Engaged Users"],
        "Lifetime post reach (count)": df.loc[X_tr.index, "Lifetime Post Total Reach"],
        "Engaged users / reach (rate)": df.loc[X_tr.index, "Lifetime Engaged Users"] / df.loc[X_tr.index, "Lifetime Post Total Reach"],
        "Interactions / reach (rate, chosen)": df.loc[X_tr.index, "engagement_rate"],
    }
    target_study = {}
    for tname, t in alt_targets.items():
        yt = (t >= t.median()).astype(int)
        target_study[tname] = float(np.mean(cross_val_score(models[best_name], X_tr, yt, cv=cv, scoring="roc_auc")))
    print("Target study:", json.dumps(target_study, indent=1))

    # Figures
    fig, ax = plt.subplots(figsize=(4.2, 3.8))
    ConfusionMatrixDisplay.from_predictions(y_te, pred, display_labels=["low", "high"], cmap="Blues", ax=ax, colorbar=False)
    ax.set_title(f"{best_name} – test confusion matrix")
    fig.tight_layout(); fig.savefig(FIG / "confusion_matrix.png", dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(4.6, 4))
    for name in candidates:
        m = models[name].fit(X_tr, y_tr)
        RocCurveDisplay.from_predictions(y_te, m.predict_proba(X_te)[:, 1], name=name, ax=ax)
    ax.plot([0, 1], [0, 1], "k--", lw=0.8)
    ax.set_title("ROC curves on held-out test set")
    fig.tight_layout(); fig.savefig(FIG / "roc_curves.png", dpi=200); plt.close(fig)
    best = models[best_name].fit(X_tr, y_tr)  # refit (loop above refit others)

    imp = permutation_importance(best, X_te, y_te, scoring="roc_auc", n_repeats=30, random_state=SEED)
    importances = dict(sorted(zip(FEATURES, map(float, imp.importances_mean)), key=lambda t: -t[1]))
    fig, ax = plt.subplots(figsize=(5.2, 3))
    ax.barh(list(importances)[::-1], list(importances.values())[::-1], color="#4C6EF5")
    ax.set_xlabel("Mean drop in ROC-AUC when feature is shuffled")
    ax.set_title("Permutation feature importance")
    ax.grid(alpha=0.3); fig.tight_layout(); fig.savefig(FIG / "feature_importance.png", dpi=200); plt.close(fig)

    # Model comparison chart
    fig, ax = plt.subplots(figsize=(7, 3.4))
    names = list(results)
    w = 0.2
    for i, metric in enumerate(["accuracy", "f1", "roc_auc"]):
        ax.bar(np.arange(len(names)) + i * w, [results[n][metric]["mean"] for n in names], w,
               yerr=[results[n][metric]["std"] for n in names], label=metric, capsize=3)
    ax.set_xticks(np.arange(len(names)) + w, names, fontsize=8)
    ax.set_ylim(0, 1); ax.legend(fontsize=8); ax.grid(axis="y", alpha=0.3)
    ax.set_title("Repeated 5-fold CV (3 repeats, mean ± std), training split")
    fig.tight_layout(); fig.savefig(FIG / "model_comparison.png", dpi=200); plt.close(fig)

    # Final model is refit on ALL data for deployment (threshold kept from train split).
    final = models[best_name].fit(X, (y_raw >= threshold).astype(int))
    meta = {
        "model_name": best_name, "threshold_engagement_rate": threshold, "target": "engagement rate by reach = interactions / reach", "features": FEATURES,
        "trained_rows": int(len(df)), "test_metrics": test, "dataset": "UCI Facebook metrics (Moro et al., 2016)",
        "category_labels": {"1": "Action (offers/contests)", "2": "Product (direct ad)", "3": "Inspiration (brand content)"},
        "base_rate_high": float((y_raw >= threshold).mean()),
    }
    MODEL_OUT.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"pipeline": final, "meta": meta}, MODEL_OUT)

    report = {
        "dataset": {"rows_raw": 500, "median_rate_by_type": {k: float(v) for k, v in df.groupby("Type")["engagement_rate"].median().items()}, "rows_used": int(len(df)), "train": int(len(X_tr)), "test": int(len(X_te)),
                    "threshold": threshold, "class_balance_train_high": float(y_tr.mean())},
        "cross_validation": results, "best_model": best_name, "test": test,
        "permutation_importance_auc": importances, "ablation_cv_auc": ablation, "target_study_cv_auc": target_study,
    }
    REPORT_OUT.write_text(json.dumps(report, indent=2))
    print(json.dumps({"importances": importances, "ablation": ablation}, indent=2))
    print(f"Saved model to {MODEL_OUT}")


if __name__ == "__main__":
    main()
