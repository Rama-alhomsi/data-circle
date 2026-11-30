# Processed Data Dictionary (modelling dataset)

Produced by `src/cleaning.py` (`clean`) and `src/features.py` (`add_features`, `prepare`).
Input: the raw survey table. Output: 52 feature columns (no id, no targets).

## Columns added or changed by cleaning
| Column | Derived from | Transformation | Why |
|---|---|---|---|
| `<col>_missing` (10 columns) | `health_insurance`, `doctor_recc_h1n1`, `doctor_recc_seasonal`, `income_poverty`, `employment_status`, `education`, `marital_status`, `rent_or_own`, `household_adults`, `household_children` | 1 if the answer was missing, else 0 | Skipping a question is related to vaccination (e.g. insurance: 11 % vs 30 % H1N1 uptake) |
| `n_missing_answers` | all features except job columns | Count of skipped answers | People who skip nothing vaccinate far more often |
| `age_group_ord` | `age_group` | 0 (18-34) to 4 (65+) | Keeps the order |
| `education_ord` | `education` | 0 (< 12 years) to 3 (college graduate) | Keeps the order |
| `income_ord` | `income_poverty` | 0 (below poverty) to 2 (> $75,000) | Keeps the order |
| `employment_industry`, `employment_occupation` | same | `Not employed` for non-workers, `Missing` otherwise, codes with < 100 people become `Other` | Question does not apply to non-workers; tiny groups are unreliable |
| text columns | same | Whitespace stripped, gaps become `Missing` | Consistent labels |

## Engineered features (Sprint 2)
| Column | Formula | Hypothesis |
|---|---|---|
| `preventive_behavior_score` | Sum of the 7 `behavioral_*` columns (0 to 7) | H3 |
| `h1n1_risk_perception` | Mean of (`opinion_h1n1_risk` - 1) / 4 and `h1n1_concern` / 3 | H4 |
| `seasonal_risk_perception` | (`opinion_seas_risk` - 1) / 4 | H4 |
| `doctor_x_risk_h1n1` | `doctor_recc_h1n1` x `h1n1_risk_perception` | H1, H6 |
| `doctor_x_risk_seasonal` | `doctor_recc_seasonal` x `seasonal_risk_perception` | H1, H6 |
| `priority_group` | 1 if chronic condition, health worker, contact with child under 6 months, or age 65+ | H2, H6 |

## Dropped from the model input
`respondent_id`, the two targets, and the text versions of `age_group`, `education` and `income_poverty` (replaced by the `_ord` columns).

## Missing numeric values
Filled inside the scikit-learn Pipeline with the **median of the training folds** (for 0/1 and ordinal columns this is the most frequent value). Text columns are one-hot encoded, with levels seen fewer than 20 times grouped together.
