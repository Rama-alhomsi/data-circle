"""80/20 hold-out check (Sprint 2): train on 80 % of the people, test on the hidden 20 %.

Usage (from the project folder, virtual environment active):
    python src/holdout_check.py

Why: cross-validation (notebook 06) already estimates the score, but a single 80/20 split is
easier to explain. The split is stratified (same share of vaccinated people in both parts) and
everything that is learned from data (job codes to keep, imputation, scaling, encoding) is
learned from the 80 % only.

Output: reports/holdout_results.json
"""
import json
import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.cleaning import rare_levels, tidy_text          # noqa: E402
from src.features import prepare                         # noqa: E402
from src.modeling import SEED, TARGETS, make_pipeline, threshold_metrics   # noqa: E402

MODELS = [("logreg", "logreg", {}), ("rf", "rf", {}), ("hgb", "hgb", {})]


def main() -> None:
    raw = (pd.read_csv(ROOT / "data" / "training_set_features.csv")
           .merge(pd.read_csv(ROOT / "data" / "training_set_labels.csv"),
                  on="respondent_id", validate="one_to_one"))
    chosen = json.loads((ROOT / "reports" / "model_results.json").read_text())["chosen"]
    results = {}
    for target in TARGETS:
        train, test = train_test_split(raw, test_size=0.2, stratify=raw[target], random_state=SEED)
        keep = rare_levels(tidy_text(train))              # learned from the 80 % only
        X_train, X_test = prepare(train, keep), prepare(test, keep)
        y_train, y_test = train[target], test[target]
        out = {"n_train": len(train), "n_test": len(test), "roc_auc": {}}
        specs = MODELS + [("hgb_tuned", "hgb", chosen[target]["params"])]
        for label, kind, params in specs:
            pipe = make_pipeline(kind, X_train, **params).fit(X_train, y_train)
            proba = pipe.predict_proba(X_test)[:, 1]
            out["roc_auc"][label] = round(float(roc_auc_score(y_test, proba)), 4)
            if label == "hgb_tuned":
                out["threshold_0.50"] = {k: round(float(v), 3) if isinstance(v, float) else v
                                         for k, v in threshold_metrics(y_test, proba, 0.5).items()}
                out["threshold_0.30"] = {k: round(float(v), 3) if isinstance(v, float) else v
                                         for k, v in threshold_metrics(y_test, proba, 0.3).items()}
        results[target] = out
        print(target, out["roc_auc"])
    (ROOT / "reports" / "holdout_results.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
