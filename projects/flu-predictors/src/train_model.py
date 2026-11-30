"""Train the final models on ALL training data and write predictions for the test set.

Usage (from the project folder, with the virtual environment active):
    python src/train_model.py

The model type and parameters per target are read from `reports/model_results.json`
(written by notebook 06, key "chosen"); without that file a default gradient boosting model is used.

Output (both are ignored by Git):
    models/<target>.joblib            fitted Pipeline (preprocessing + model)
    data/processed/submission.csv     probabilities in the DrivenData submission format
"""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.cleaning import rare_levels, tidy_text          # noqa: E402
from src.features import prepare                         # noqa: E402
from src.modeling import TARGETS, make_pipeline         # noqa: E402

DEFAULT = {"model": "hgb", "params": {}}


def chosen_models() -> dict:
    path = ROOT / "reports" / "model_results.json"
    if path.exists():
        return json.loads(path.read_text())["chosen"]
    return {t: DEFAULT for t in TARGETS}


def main() -> None:
    train_x = pd.read_csv(ROOT / "data" / "training_set_features.csv")
    train_y = pd.read_csv(ROOT / "data" / "training_set_labels.csv")
    test_x = pd.read_csv(ROOT / "data" / "test_set_features.csv")
    template = pd.read_csv(ROOT / "data" / "submission_format.csv")

    raw = train_x.merge(train_y, on="respondent_id", validate="one_to_one")
    keep = rare_levels(tidy_text(raw))                    # job codes learned from TRAIN only
    features_train = prepare(raw, keep)
    features_test = prepare(test_x, keep)
    assert list(features_train.columns) == list(features_test.columns)

    (ROOT / "models").mkdir(exist_ok=True)
    (ROOT / "data" / "processed").mkdir(parents=True, exist_ok=True)

    submission = pd.DataFrame({"respondent_id": test_x["respondent_id"]})
    for target, spec in chosen_models().items():
        pipe = make_pipeline(spec["model"], features_train, **spec["params"])
        pipe.fit(features_train, raw[target])
        joblib.dump(pipe, ROOT / "models" / f"{target}.joblib")
        submission[target] = pipe.predict_proba(features_test)[:, 1]
        print(f"{target}: trained {spec['model']} {spec['params']}")

    # same rows and the same order as the template
    submission = template[["respondent_id"]].merge(submission, on="respondent_id", how="left")
    assert submission[TARGETS].notna().all().all() and len(submission) == len(template)
    out = ROOT / "data" / "processed" / "submission.csv"
    submission.to_csv(out, index=False)
    print("saved", out)


if __name__ == "__main__":
    main()
