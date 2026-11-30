"""Feature engineering for the Flu Predictors project (Sprint 2).

Every feature below is motivated by a result of the hypothesis tests (notebook 03):

* behaviours (H3)         -> one summed score instead of seven weak columns
* risk perception (H4)    -> perceived risk + concern combined on a 0-1 scale
* doctor x risk (H1/H6)   -> a recommendation matters most for people who feel at risk
* priority group          -> health workers, chronic conditions, young-child contact, age 65+

The functions use no information from the target and no statistics learned from the data, so they
can be applied to the training and test sets alike.
"""
import pandas as pd

from src.cleaning import clean

BEHAVIOR_COLS = [
    "behavioral_antiviral_meds", "behavioral_avoidance", "behavioral_face_mask",
    "behavioral_wash_hands", "behavioral_large_gatherings", "behavioral_outside_home",
    "behavioral_touch_face",
]
ENGINEERED = [
    "preventive_behavior_score", "h1n1_risk_perception", "seasonal_risk_perception",
    "doctor_x_risk_h1n1", "doctor_x_risk_seasonal", "priority_group",
]
# Text versions of ordinal columns: replaced by the numeric *_ord columns made in cleaning.py
REDUNDANT_TEXT_COLS = ["age_group", "education", "income_poverty"]


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add the engineered features to a cleaned table (numbers may still be empty)."""
    out = df.copy()

    # H3: number of preventive behaviours (0-7)
    out["preventive_behavior_score"] = out[BEHAVIOR_COLS].sum(axis=1)

    # H4: perceived risk on a 0-1 scale (concern is 0-3, risk opinion is 1-5)
    risk_h1n1 = (out["opinion_h1n1_risk"] - 1) / 4
    concern = out["h1n1_concern"] / 3
    out["h1n1_risk_perception"] = pd.concat([risk_h1n1, concern], axis=1).mean(axis=1)
    out["seasonal_risk_perception"] = (out["opinion_seas_risk"] - 1) / 4

    # H1/H6: the doctor's recommendation combined with the feeling of being at risk
    out["doctor_x_risk_h1n1"] = out["doctor_recc_h1n1"] * out["h1n1_risk_perception"]
    out["doctor_x_risk_seasonal"] = out["doctor_recc_seasonal"] * out["seasonal_risk_perception"]

    # People who belong to a group that health authorities prioritise
    priority = (
        (out["chronic_med_condition"].fillna(0) == 1)
        | (out["health_worker"].fillna(0) == 1)
        | (out["child_under_6_months"].fillna(0) == 1)
        | (out["age_group_ord"] == 4)
    )
    out["priority_group"] = priority.astype("int8")
    return out


def prepare(df: pd.DataFrame, keep: dict) -> pd.DataFrame:
    """Raw survey table -> model-ready feature table (cleaning + features, no target columns)."""
    out = add_features(clean(df, keep))
    drop = [c for c in ["respondent_id", "h1n1_vaccine", "seasonal_vaccine", *REDUNDANT_TEXT_COLS]
            if c in out.columns]
    return out.drop(columns=drop)
