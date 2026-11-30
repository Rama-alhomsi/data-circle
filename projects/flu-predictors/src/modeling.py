"""Model building and evaluation helpers (Sprint 2).

All preprocessing that learns something from the data (filling gaps, scaling, one-hot levels) lives
INSIDE the scikit-learn Pipeline, so cross-validation re-learns it on every training fold and the
validation fold stays untouched (no data leakage).
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TARGETS = ["h1n1_vaccine", "seasonal_vaccine"]
SEED = 42
CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)


def split_columns(X: pd.DataFrame):
    """(numeric columns, categorical text columns) of a prepared feature table."""
    cat = [c for c in X.columns if not pd.api.types.is_numeric_dtype(X[c])]
    num = [c for c in X.columns if c not in cat]
    return num, cat


def make_estimator(name: str, **params):
    if name == "logreg":
        base = dict(C=1.0, max_iter=3000)
        return LogisticRegression(**{**base, **params})
    if name == "rf":
        base = dict(n_estimators=300, min_samples_leaf=5, max_features="sqrt",
                    n_jobs=-1, random_state=SEED)
        return RandomForestClassifier(**{**base, **params})
    if name == "hgb":
        base = dict(learning_rate=0.05, max_iter=300, max_leaf_nodes=15, min_samples_leaf=40,
                    l2_regularization=1.0, early_stopping=True, validation_fraction=0.1,
                    random_state=SEED)
        return HistGradientBoostingClassifier(**{**base, **params})
    raise ValueError(f"unknown model {name!r}")


def make_pipeline(name: str, X: pd.DataFrame, **params) -> Pipeline:
    """Preprocessing + model. Logistic regression gets scaled numbers; trees do not need scaling."""
    num, cat = split_columns(X)
    num_steps = [("impute", SimpleImputer(strategy="median"))]
    if name == "logreg":
        num_steps.append(("scale", StandardScaler()))
    prep = ColumnTransformer([
        ("num", Pipeline(num_steps), num),
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=20), cat),
    ])
    return Pipeline([("prep", prep), ("model", make_estimator(name, **params))])


def oof_proba(pipe: Pipeline, X: pd.DataFrame, y) -> np.ndarray:
    """Out-of-fold probability of the positive class (every row predicted by a model that never saw it)."""
    return cross_val_predict(pipe, X, y, cv=CV, method="predict_proba")[:, 1]


def fold_auc(pipe: Pipeline, X: pd.DataFrame, y) -> np.ndarray:
    """ROC AUC of each CV fold (to report mean and spread)."""
    scores = []
    for tr, va in CV.split(X, y):
        pipe.fit(X.iloc[tr], y.iloc[tr])
        scores.append(roc_auc_score(y.iloc[va], pipe.predict_proba(X.iloc[va])[:, 1]))
    return np.array(scores)


def threshold_metrics(y, proba, threshold: float = 0.5) -> dict:
    """Accuracy, precision, recall, F1 and confusion matrix at one probability threshold."""
    pred = (proba >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
    return {"threshold": round(threshold, 3), "accuracy": accuracy_score(y, pred),
            "precision": precision_score(y, pred, zero_division=0),
            "recall": recall_score(y, pred), "f1": f1_score(y, pred),
            "TN": int(tn), "FP": int(fp), "FN": int(fn), "TP": int(tp)}


def best_f1_threshold(y, proba) -> float:
    """Probability threshold with the best F1 (useful for the imbalanced H1N1 target)."""
    grid = np.linspace(0.1, 0.9, 81)
    return float(grid[int(np.argmax([f1_score(y, proba >= t) for t in grid]))])
