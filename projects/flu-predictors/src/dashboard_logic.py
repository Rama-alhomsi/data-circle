"""Logic behind the Streamlit dashboard (Sprint 3, ticket 3.5). No Streamlit code here, so it can be tested alone."""
import json
from pathlib import Path

import pandas as pd

from src.cleaning import rare_levels, tidy_text
from src.features import prepare
from src.modeling import TARGETS, make_pipeline

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"

NAMES = {"h1n1_vaccine": "H1N1 shot", "seasonal_vaccine": "Seasonal flu shot"}
SUFFIX = {"h1n1_vaccine": "h1n1", "seasonal_vaccine": "seas"}
AGE_GROUPS = ["18 - 34 Years", "35 - 44 Years", "45 - 54 Years", "55 - 64 Years", "65+ Years"]


def load_report(name: str) -> dict:
    return json.loads((REPORTS / name).read_text())


def load_raw() -> pd.DataFrame:
    return pd.read_csv(ROOT / "data" / "training_set_features.csv").merge(
        pd.read_csv(ROOT / "data" / "training_set_labels.csv"), on="respondent_id", validate="one_to_one")


def typical_person(raw: pd.DataFrame) -> pd.DataFrame:
    """One row with the median (numbers) or most common value (text) of every survey question."""
    feats = raw.drop(columns=["respondent_id", *TARGETS])
    row = {c: (feats[c].median() if pd.api.types.is_numeric_dtype(feats[c]) else feats[c].mode().iloc[0])
           for c in feats.columns}
    return pd.DataFrame([row])


def train_models(raw: pd.DataFrame) -> dict:
    """One tuned boosting model per vaccine, trained on all labelled people (as in train_model.py)."""
    chosen = load_report("model_results.json")["chosen"]
    keep = rare_levels(tidy_text(raw))
    X = prepare(raw, keep)
    models = {t: make_pipeline("hgb", X, **chosen[t]["params"]).fit(X, raw[t]) for t in TARGETS}
    return {"keep": keep, "models": models, "base": typical_person(raw)}


def predict(bundle: dict, target: str, doctor: int, effective: int, risk: int, age_group: str) -> float:
    """Chance (0-1) for a person who answers like the typical respondent except for these four answers."""
    s = SUFFIX[target]
    row = bundle["base"].copy()
    row[f"doctor_recc_{'h1n1' if s == 'h1n1' else 'seasonal'}"] = float(doctor)
    row[f"opinion_{s}_vacc_effective"] = float(effective)
    row[f"opinion_{s}_risk"] = float(risk)
    row["age_group"] = age_group
    X = prepare(row, bundle["keep"])
    return float(bundle["models"][target].predict_proba(X)[0, 1])
