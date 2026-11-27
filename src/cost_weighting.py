"""Cost-optimised class weighting for a rare, important class (e.g. Syariah-relevant reviews).

Instead of maximising accuracy, choose the class weight that minimises the expected error cost
    cost = FP_COST * FP + FN_COST * FN
measured out-of-fold. The same costs are used for every candidate, so the ranking is comparable.

The demo uses SYNTHETIC data (sklearn make_classification) only to show the mechanism;
real weight curves need the human-annotated pilot (see README, Status).
"""
import json
from pathlib import Path
import numpy as np
from sklearn.datasets import make_classification
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.svm import LinearSVC
from sklearn.metrics import confusion_matrix

FP_COST, FN_COST = 1.0, 5.0             # e.g. missing a halal-compliance complaint costs 5x a false alarm
WEIGHTS = [1, 1.5, 2, 3, 5, 8, 12, 20]  # same grid as the project's weight sweep

def sweep(X, y, seed=101):
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    rows = []
    for w in WEIGHTS:
        clf = LinearSVC(C=1.0, class_weight={0: 1.0, 1: float(w)}, max_iter=5000)
        pred = cross_val_predict(clf, X, y, cv=cv)
        tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
        rows.append({"weight_rare_class": w, "FP": int(fp), "FN": int(fn),
                     "recall": round(float(tp / (tp + fn)), 3), "precision": round(float(tp / max(tp + fp, 1)), 3),
                     "cost_per_item": round(float((FP_COST * fp + FN_COST * fn) / len(y)), 4)})
    return rows

if __name__ == "__main__":
    X, y = make_classification(n_samples=3000, n_features=40, n_informative=8,
                               weights=[0.95, 0.05], class_sep=0.8, random_state=101)
    rows = sweep(X, y)
    best = min(rows, key=lambda r: r["cost_per_item"])
    for r in rows: print(r)
    print("lowest-cost weight (synthetic demo):", best["weight_rare_class"])
    out = Path(__file__).resolve().parents[1] / "outputs" / "demo_weight_sweep_synthetic.json"
    out.write_text(json.dumps({"FP_COST": FP_COST, "FN_COST": FN_COST, "rows": rows, "best": best}, indent=2))
