"""Train and evaluate the Logistic Regression attendance-risk model.

    python -m ml.train_model

Outputs
    ml/models/risk_model.joblib   model used by the web application
    ml/outputs/metrics.json       every number quoted in the report
    ml/outputs/*.png              confusion matrix, comparison and other plots

Preprocessing (StandardScaler) sits inside the Pipeline, so it is fitted on the
training folds only: nothing leaks from the test set.
KNN and Decision Tree are trained purely as comparison points.
"""
import json
import warnings
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, classification_report,
                             confusion_matrix, f1_score, log_loss, recall_score, roc_auc_score)
from sklearn.model_selection import (GridSearchCV, StratifiedKFold, cross_val_predict,
                                     train_test_split)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from ml.features import FEATURE_LABELS, FEATURE_NAMES, LABELS, build_features, decide, risk_label
from ml.generate_dataset import DATA_PATH, generate

# scikit-learn 1.10+ announces a rename of C; the behaviour is unchanged
warnings.filterwarnings("ignore", category=FutureWarning)

ROOT = Path(__file__).parent
MODEL_PATH = ROOT / "models" / "risk_model.joblib"
OUT = ROOT / "outputs"
SEED = 42
TARGET_RECALL = 0.85  # objective: catch at least 85% of students who end up short
CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
INK, BLUE, GREY = "#1b2540", "#2f4bd8", "#a9b0c0"


def load_data():
    if not DATA_PATH.exists():
        DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        generate().to_csv(DATA_PATH, index=False)
    df = pd.read_csv(DATA_PATH)
    X = np.array([build_features(r.total_classes, r.classes_held, r.absences, r.required_percentage)
                  for r in df.itertuples()])
    y = df["risk_category"].map(LABELS.index).to_numpy()
    return df, X, y


def scores(y_true, y_pred):
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "macro_f1": f1_score(y_true, y_pred, average="macro", zero_division=0),
        "at_risk_recall": recall_score(y_true, y_pred, labels=[2], average="macro", zero_division=0),
    }


def apply_rule(probs, at_risk_t, safe_t):
    return np.array([decide(p, at_risk_t, safe_t) for p in probs])


def choose_thresholds(model, X, y):
    """Pick decision thresholds from out-of-fold predictions on TRAINING data.

    Among threshold pairs reaching the At Risk recall target (with a 1 point
    safety margin), keep the one with the best macro F1.
    """
    probs = cross_val_predict(model, X, y, cv=CV, method="predict_proba")
    best = None
    for at_risk_t in np.arange(0.15, 0.51, 0.01):
        for safe_t in np.arange(0.40, 0.81, 0.01):
            s = scores(y, apply_rule(probs, at_risk_t, safe_t))
            if s["at_risk_recall"] >= TARGET_RECALL + 0.01 and (best is None or s["macro_f1"] > best[0]):
                best = (s["macro_f1"], round(float(at_risk_t), 2), round(float(safe_t), 2))
    return best[1], best[2]


def search(estimator, grid, X, y):
    pipe = Pipeline([("scale", StandardScaler()), ("clf", estimator)])
    gs = GridSearchCV(pipe, grid, scoring="neg_log_loss", cv=CV)
    gs.fit(X, y)
    return gs


def save_fig(name):
    plt.tight_layout()
    plt.savefig(OUT / name, dpi=180)
    plt.close()


def main():
    OUT.mkdir(exist_ok=True)
    MODEL_PATH.parent.mkdir(exist_ok=True)
    df, X, y = load_data()
    idx = np.arange(len(df))
    X_tr, X_te, y_tr, y_te, _, i_te = train_test_split(
        X, y, idx, test_size=0.20, stratify=y, random_state=SEED)

    lr = search(LogisticRegression(max_iter=5000),
                {"clf__C": [0.01, 0.1, 1, 10, 100]}, X_tr, y_tr)
    knn = search(KNeighborsClassifier(), {"clf__n_neighbors": [5, 15, 31, 51]}, X_tr, y_tr)
    tree = search(DecisionTreeClassifier(random_state=SEED), {"clf__max_depth": [3, 5, 7, 10]}, X_tr, y_tr)

    # Baselines without machine learning
    test_df = df.iloc[i_te]
    rule_pred = [LABELS.index(risk_label(r.attendance_percentage, r.required_percentage))
                 for r in test_df.itertuples()]
    majority_pred = np.full_like(y_te, np.bincount(y_tr).argmax())

    model = lr.best_estimator_
    at_risk_t, safe_t = choose_thresholds(model, X_tr, y_tr)
    probs = model.predict_proba(X_te)
    y_pred = apply_rule(probs, at_risk_t, safe_t)

    results = {
        "Majority class": scores(y_te, majority_pred),
        "Current-percentage rule": scores(y_te, rule_pred),
        "Decision Tree": scores(y_te, tree.predict(X_te)),
        "K-Nearest Neighbors": scores(y_te, knn.predict(X_te)),
        "LR (most probable class)": scores(y_te, model.predict(X_te)),
        "LR + warning threshold": scores(y_te, y_pred),
    }
    for name, gs in [("LR (most probable class)", lr), ("K-Nearest Neighbors", knn), ("Decision Tree", tree)]:
        results[name]["log_loss"] = log_loss(y_te, gs.predict_proba(X_te), labels=[0, 1, 2])
        results[name]["roc_auc"] = roc_auc_score(y_te, gs.predict_proba(X_te), multi_class="ovr", average="macro")

    # Ablation: what do the three forecast features add over the five basic ones?
    ablation = {}
    for name, n in [("5 basic features", 5), ("8 features (with forecast)", len(FEATURE_NAMES))]:
        m = search(LogisticRegression(max_iter=5000), {"clf__C": [lr.best_params_["clf__C"]]}, X_tr[:, :n], y_tr)
        p = m.predict_proba(X_te[:, :n])
        ablation[name] = {"accuracy": accuracy_score(y_te, p.argmax(axis=1)), "log_loss": log_loss(y_te, p)}

    # Robustness: repeat the split with other seeds
    repeats = []
    for seed in range(10):
        a_tr, a_te, b_tr, b_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=seed)
        m = Pipeline([("scale", StandardScaler()),
                      ("clf", LogisticRegression(C=lr.best_params_["clf__C"], max_iter=5000))]).fit(a_tr, b_tr)
        repeats.append(scores(b_te, apply_rule(m.predict_proba(a_te), at_risk_t, safe_t)))
    repeat_stats = {k: {"mean": float(np.mean([r[k] for r in repeats])),
                        "std": float(np.std([r[k] for r in repeats]))} for k in repeats[0]}

    cm = confusion_matrix(y_te, y_pred)

    progress = test_df["classes_held"].to_numpy() / test_df["total_classes"].to_numpy()
    bands = {}
    for lo, hi, name in [(0, .33, "Early (first third)"), (.33, .66, "Middle"), (.66, 1.01, "Late (last third)")]:
        m = (progress >= lo) & (progress < hi)
        bands[name] = {"n": int(m.sum()),
                       "logistic_regression": accuracy_score(y_te[m], y_pred[m]),
                       "current_percentage_rule": accuracy_score(y_te[m], np.array(rule_pred)[m]),
                       "lr_at_risk_recall": scores(y_te[m], y_pred[m])["at_risk_recall"],
                       "rule_at_risk_recall": scores(y_te[m], np.array(rule_pred)[m])["at_risk_recall"]}

    coefs = model.named_steps["clf"].coef_
    metrics = {
        "rows": len(df), "train_rows": len(y_tr), "test_rows": len(y_te),
        "class_counts": df["risk_category"].value_counts().to_dict(),
        "best_params": {k.replace("clf__", ""): v for k, v in lr.best_params_.items()},
        "knn_params": {k.replace("clf__", ""): v for k, v in knn.best_params_.items()},
        "tree_params": {k.replace("clf__", ""): v for k, v in tree.best_params_.items()},
        "models": results,
        "thresholds": {"at_risk": at_risk_t, "safe": safe_t, "target_recall": TARGET_RECALL},
        "ablation": ablation, "repeated_splits": repeat_stats,
        "per_class": classification_report(y_te, y_pred, target_names=LABELS, output_dict=True),
        "confusion_matrix": cm.tolist(),
        "accuracy_by_progress": bands,
        "coefficients": {LABELS[i]: dict(zip(FEATURE_NAMES, map(float, coefs[i]))) for i in range(3)},
        "sklearn_version": sklearn.__version__,
    }
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
    joblib.dump({"model": model, "features": FEATURE_NAMES, "labels": LABELS,
                 "sklearn_version": sklearn.__version__,
                 "at_risk_threshold": at_risk_t, "safe_threshold": safe_t,
                 **results["LR + warning threshold"]}, MODEL_PATH)

    # ---- plots -------------------------------------------------------------
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK,
                         "axes.spines.top": False, "axes.spines.right": False})

    ConfusionMatrixDisplay(cm, display_labels=LABELS).plot(cmap="Blues", colorbar=False)
    plt.title("Logistic Regression: confusion matrix (test set)")
    save_fig("confusion_matrix.png")

    names = list(results)
    fig, ax = plt.subplots(figsize=(8, 5))
    h = 0.27
    for k, (key, label, color) in enumerate([("accuracy", "Accuracy", GREY), ("macro_f1", "Macro F1", BLUE),
                                             ("at_risk_recall", "At Risk recall", INK)]):
        bars = ax.barh(np.arange(len(names)) + (k - 1) * h, [results[n][key] for n in names],
                       h - 0.02, label=label, color=color)
        ax.bar_label(bars, fmt="%.2f", fontsize=8, padding=2)
    ax.set_yticks(range(len(names)), names)
    ax.set_xlim(0, 1.08)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=3, frameon=False)
    save_fig("model_comparison.png")

    counts = df["risk_category"].value_counts().reindex(LABELS)
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.bar_label(ax.bar(LABELS, counts.values, color=BLUE, width=0.55))
    ax.set_ylabel("Rows")
    ax.set_title("Class distribution of the synthetic dataset")
    save_fig("class_distribution.png")

    fig, ax = plt.subplots(figsize=(7, 3.6))
    x = np.arange(len(bands))
    for off, key, label, color in [(-0.19, "rule_at_risk_recall", "Current-percentage rule", GREY),
                                   (0.19, "lr_at_risk_recall", "Logistic Regression", BLUE)]:
        ax.bar_label(ax.bar(x + off, [b[key] for b in bands.values()], 0.36, label=label, color=color), fmt="%.2f")
    ax.set_xticks(x, list(bands))
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("At Risk recall (test set)")
    ax.legend(loc="upper left", frameon=False, ncol=2)
    save_fig("accuracy_by_progress.png")

    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True, sharex=True)
    for i, ax in enumerate(axes):
        ax.barh([FEATURE_LABELS[f] for f in FEATURE_NAMES], coefs[i], color=BLUE)
        ax.axvline(0, color=INK, linewidth=0.8)
        ax.set_title(LABELS[i])
    axes[0].invert_yaxis()
    save_fig("coefficients.png")

    print(f"Best LR parameters: {metrics['best_params']}  thresholds: {metrics['thresholds']}")
    print(json.dumps({"ablation": ablation, "repeats": repeat_stats}, indent=1))
    print(pd.DataFrame(results).T.round(3).to_string())
    print(classification_report(y_te, y_pred, target_names=LABELS))
    print(cm)
    print(json.dumps(bands, indent=1))
    print(f"Model saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()
