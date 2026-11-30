"""Insights across models, non-linearity and interactions (Sprint 3, tickets 3.2 and 3.3).

Usage (from the project folder, virtual environment active):
    python src/insights.py

Three questions, all answered on the hidden 20 % (model trained on the 80 % only):
1. Do the three models agree on which questions matter?  (permutation importance, top 8 each)
2. Does the model need interactions?  Boosting with interactions switched off ("additive")
   versus the chosen boosting model. If the scores are equal, the answers act mostly on their own.
3. How does the vaccination rate change with each top answer?  (plain rates in the 80 %)

Output: reports/insights.json
"""
import json
import sys
from pathlib import Path

import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.cleaning import rare_levels, tidy_text          # noqa: E402
from src.features import prepare                         # noqa: E402
from src.modeling import SEED, TARGETS, make_pipeline   # noqa: E402


def main() -> None:
    raw = (pd.read_csv(ROOT / "data" / "training_set_features.csv")
           .merge(pd.read_csv(ROOT / "data" / "training_set_labels.csv"),
                  on="respondent_id", validate="one_to_one"))
    chosen = json.loads((ROOT / "reports" / "model_results.json").read_text())["chosen"]
    out = {}
    for target in TARGETS:
        train, test = train_test_split(raw, test_size=0.2, stratify=raw[target], random_state=SEED)
        keep = rare_levels(tidy_text(train))
        X_train, X_test = prepare(train, keep), prepare(test, keep)
        y_train, y_test = train[target], test[target]
        params = chosen[target]["params"]
        res = {"top8": {}, "auc": {}, "rates": {}}

        fitted = {}
        for label, kind, p in [("logreg", "logreg", {}), ("rf", "rf", {}), ("hgb", "hgb", params)]:
            fitted[label] = make_pipeline(kind, X_train, **p).fit(X_train, y_train)
            r = permutation_importance(fitted[label], X_test, y_test, scoring="roc_auc",
                                       n_repeats=5, random_state=SEED, n_jobs=-1)
            s = pd.Series(r.importances_mean, index=X_test.columns).sort_values(ascending=False)
            res["top8"][label] = [[k, round(float(v), 4)] for k, v in s.head(8).items()]

        add = make_pipeline("hgb", X_train, **params, interaction_cst="no_interactions").fit(X_train, y_train)
        res["auc"]["hgb_full"] = round(float(roc_auc_score(y_test, fitted["hgb"].predict_proba(X_test)[:, 1])), 4)
        res["auc"]["hgb_additive"] = round(float(roc_auc_score(y_test, add.predict_proba(X_test)[:, 1])), 4)

        for feat, _ in res["top8"]["hgb"][:6]:
            col = X_train[feat]
            if pd.api.types.is_numeric_dtype(col) and col.nunique() > 8:
                col = pd.qcut(col, 4, duplicates="drop").astype(str)
            g = y_train.groupby(col.astype(str), dropna=False).agg(["mean", "size"])
            res["rates"][feat] = {str(k): [round(float(m), 3), int(n)] for k, (m, n) in g.iterrows()}
        out[target] = res
        print(target, res["auc"])
        for m, rows in res["top8"].items():
            print(" ", m, [k for k, _ in rows])
    (ROOT / "reports" / "insights.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
