# Modelling decisions (Sprint 2)

**Team:** Rama Alhomsi and Uyazi Dube · Notebooks `04`, `05`, `06` · Code: `src/features.py`, `src/modeling.py`, `src/train_model.py`
Every number comes from stratified 5-fold cross-validation on the 26,707 training respondents (seed 42), scored with ROC AUC. The full experiment log is `reports/model_results.json`.

## 1. Results in one table
| Model | H1N1 AUC | Seasonal AUC | Mean | After tuning (H1N1 / seasonal) |
|---|---|---|---|---|
| Logistic regression | 0.8619 | 0.8549 | 0.8584 | 0.8622 / 0.8549 |
| Random forest | 0.8640 | 0.8567 | 0.8604 | 0.8633 / 0.8570 |
| **Gradient boosting (HistGB)** | **0.8708** | **0.8626** | **0.8667** | **0.8717 / 0.8628** |

**Chosen:** gradient boosting for both vaccines. **Mean ROC AUC 0.867** (H1N1 0.872, seasonal 0.863; fold-to-fold spread about 0.003 to 0.004).

## 2. What each decision was and why
| Decision | Reason |
|---|---|
| **ROC AUC** as the main metric | It is the competition metric and it does not depend on the class imbalance or on a threshold. Accuracy is misleading for H1N1 (predicting "no" for everyone is already 79 % accurate) |
| **One model per vaccine** | The vaccines depend on different things (age and perceived effectiveness for seasonal flu, the doctor's recommendation for H1N1) |
| **Do not use one vaccine as a feature for the other** | For a new person we would not know the other vaccine; it would be leakage |
| **Everything that learns from data lives in the Pipeline** | Median filling, scaling and one-hot levels are re-learned in each CV fold, so validation folds never influence preprocessing |
| **Missing-value flags** | They are the one step that clearly paid off: raw data to cleaned data with flags raised the H1N1 AUC of logistic regression from 0.834 to 0.862 |
| **Engineered features kept, but we do not claim they improve accuracy** | They changed the AUC by less than 0.001. We keep them because one "risk perception" number is easier to explain in Sprint 3 than several columns |
| **Stratified 5-fold CV, fixed seed** | Keeps the class ratio in every fold; results are reproducible |
| **Light tuning** (12 and 6 random-search samples) | Tuning gained at most 0.001 AUC over the defaults, so a bigger search would not change the picture |

## 3. Evidence about the features (ablation, 5-fold ROC AUC)
| Input | Logistic regression H1N1 / seasonal | Gradient boosting H1N1 / seasonal |
|---|---|---|
| Raw data, missing text as its own category, no flags | 0.8342 / 0.8535 | 0.8408 / 0.8599 |
| Cleaned + missing-value flags | 0.8615 / 0.8543 | 0.8703 / 0.8632 |
| + engineered features | 0.8619 / 0.8549 | 0.8708 / 0.8626 |

The gain from flags is concentrated in **H1N1** (people who skip the insurance or doctor questions behave differently). For seasonal flu the three variants are within noise of each other.

## 4. Why scikit-learn gradient boosting and not XGBoost?
**What we did and did not do.** We used `HistGradientBoostingClassifier` from scikit-learn. We did **not** run XGBoost, so we have no measurement and we do **not** claim that XGBoost would be worse. The choice is practical:

1. **Same family of algorithm.** Both build many small decision trees, each one correcting the previous. scikit-learn's version is histogram-based, the same idea as LightGBM. On a table of about 27,000 rows, differences between implementations are usually small.
2. **No extra dependency.** The course names Python with pandas and scikit-learn as the required tools. XGBoost is an additional package that can need extra setup on some computers (on macOS it may need an OpenMP library), which would make it harder for a teammate or a mentor to reproduce our results with `pip install -r requirements.txt`.
3. **Its special features are not needed.** XGBoost can handle missing values and categories internally. We already handle them explicitly (flags and one-hot encoding), which is also easier to explain.
4. **Little room to gain.** Tuning moved the AUC by less than 0.001, and logistic regression is only about 0.008 to 0.009 behind. That suggests the limit comes from what a survey can reveal, not from the algorithm. A different implementation is unlikely to change the result much, but only a test can show it.

**When it would make sense to add it**
- **Sprint 3, SHAP explanations.** SHAP's fast tree explainer is built for XGBoost and LightGBM, and we are not sure it supports scikit-learn's `HistGradientBoostingClassifier`. Check this first; otherwise use permutation importance (already in scikit-learn) or add XGBoost for this one purpose.
- **Ticket 2.11 (optional):** an ensemble or a comparison.

**Rule for adding it:** only if it beats HistGB by more than the fold-to-fold spread (about 0.003 AUC) in the same 5-fold CV.

**How to try it** (we could not run this in our environment, so test it before relying on it):
```bash
pip install xgboost        # on macOS you may also need: brew install libomp
```
```python
# in src/modeling.py, inside make_estimator
if name == "xgb":
    from xgboost import XGBClassifier
    base = dict(n_estimators=400, learning_rate=0.03, max_depth=4, subsample=0.8,
                colsample_bytree=0.8, min_child_weight=5, reg_lambda=5,
                tree_method="hist", eval_metric="auc", random_state=SEED, n_jobs=-1)
    return XGBClassifier(**{**base, **params})
```
Then add `"XGBoost": "xgb"` to `MODELS` in notebook 05 and compare. Add `xgboost` to `requirements.txt` only if you keep it.

## 5. Evaluation beyond ROC AUC (out-of-fold predictions of the chosen models)
| Vaccine | Threshold | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|
| H1N1 | 0.5 | 0.857 | 0.733 | 0.511 | 0.602 |
| H1N1 | 0.30 (best F1) | 0.835 | 0.597 | 0.693 | 0.641 |
| Seasonal | 0.5 | 0.786 | 0.777 | 0.758 | 0.767 |
| Seasonal | 0.38 (best F1) | 0.778 | 0.726 | 0.839 | 0.779 |

- **H1N1:** at threshold 0.5 the model misses almost half of the vaccinated people (recall 0.51). A threshold of 0.30 finds 69 % of them but wrongly flags more people (precision 0.60). The right threshold depends on the purpose: a campaign that wants to reach likely vaccinees prefers high recall.
- **Seasonal:** the classes are balanced, so accuracy (about 0.79) is meaningful.

## 6. Limitations
- Tuning used 3-fold CV and evaluation used 5-fold CV on the same data, so scores are slightly optimistic. The honest test is the DrivenData test set (ticket 2.11).
- The data is self-reported survey data from 2009 to 2010. High scores do not mean the model explains *why* people vaccinate: opinions can be a result of vaccination, and a doctor's recommendation can depend on age and health.
- Sprint 3 will look at feature importance to relate the model back to H1 to H6.

## Credits
The first comparison of logistic regression, random forest and gradient boosting was done by Uyazi Dube. Rama Alhomsi added the engineered features, tuning, evaluation, the 80/20 hold-out check and the final models.

## Single 80/20 hold-out check
`src/holdout_check.py` trains on 80 % of the people (21,365) and tests on the hidden 20 % (5,342), stratified by target, with everything learned from the 80 % only. ROC AUC on the hidden 20 %:

| Model | H1N1 | Seasonal |
|---|---|---|
| Logistic regression | 0.8544 | 0.8573 |
| Random forest | 0.8577 | 0.8585 |
| HistGradientBoosting | 0.8645 | 0.8641 |
| HistGradientBoosting, tuned (chosen) | 0.8656 | 0.8655 |

These agree with the 5-fold cross-validation (0.872 and 0.863). At threshold 0.50 the H1N1 model finds 573 of the 1,135 people who got the shot (recall 0.51, precision 0.71); at 0.30 it finds 775 (recall 0.68, precision 0.58). Full numbers: `reports/holdout_results.json`.
