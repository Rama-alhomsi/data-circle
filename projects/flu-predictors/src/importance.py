"""Feature importance (Sprint 3, ticket 3.1).

Usage (from the project folder, virtual environment active):
    python src/importance.py

Question answered: which survey answers does the chosen model rely on?

Method: permutation importance on the hidden 20 %. For one question at a time we shuffle the
answers of the hidden people (so that question carries no information), and measure how much
the ROC AUC drops. A big drop means the model needs that question. Repeated 10 times; the
spread shows how stable the result is. The model is trained on the 80 % only, as in
holdout_check.py, so nothing is measured on data the model has seen.

Output: reports/feature_importance.json, reports/figures/importance_<target>.png
"""
import json
import sys
from pathlib import Path

import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.cleaning import rare_levels, tidy_text          # noqa: E402
from src.features import prepare                         # noqa: E402
from src.modeling import SEED, TARGETS, make_pipeline   # noqa: E402

TOP = 12


def main() -> None:
    raw = (pd.read_csv(ROOT / "data" / "training_set_features.csv")
           .merge(pd.read_csv(ROOT / "data" / "training_set_labels.csv"),
                  on="respondent_id", validate="one_to_one"))
    chosen = json.loads((ROOT / "reports" / "model_results.json").read_text())["chosen"]
    (ROOT / "reports" / "figures").mkdir(exist_ok=True)
    results = {}
    for target in TARGETS:
        train, test = train_test_split(raw, test_size=0.2, stratify=raw[target], random_state=SEED)
        keep = rare_levels(tidy_text(train))
        X_train, X_test = prepare(train, keep), prepare(test, keep)
        pipe = make_pipeline("hgb", X_train, **chosen[target]["params"]).fit(X_train, train[target])
        r = permutation_importance(pipe, X_test, test[target], scoring="roc_auc",
                                   n_repeats=10, random_state=SEED, n_jobs=-1)
        table = (pd.DataFrame({"feature": X_test.columns, "auc_drop": r.importances_mean,
                               "spread": r.importances_std})
                 .sort_values("auc_drop", ascending=False).reset_index(drop=True))
        results[target] = {"top": table.head(TOP).round(4).to_dict("records"),
                           "all": table.round(4).to_dict("records")}
        print(f"\n{target}\n", table.head(TOP).round(4).to_string(index=False))
        _plot(table.head(TOP), target)
    (ROOT / "reports" / "feature_importance.json").write_text(json.dumps(results, indent=2))


def _plot(top: pd.DataFrame, target: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 5))
    top = top.iloc[::-1]
    ax.barh(top["feature"], top["auc_drop"], xerr=top["spread"], color="#2b6cb0")
    ax.set_xlabel("Drop in ROC AUC when the answers are shuffled")
    ax.set_title(f"What the model relies on: {target}")
    fig.tight_layout()
    fig.savefig(ROOT / "reports" / "figures" / f"importance_{target}.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
