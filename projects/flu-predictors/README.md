# Flu Predictors: Predicting Vaccination Patterns

> Team: **Rama Alhomsi** & **Uyazi Dube** · ReDI School, Data Circle · Mentor: **Ecem**

## 1. Objective
Predict whether respondents of the 2009 National H1N1 Flu Survey (NHFS, CDC) received the **H1N1 vaccine** and the **seasonal flu vaccine**, and find out which factors are associated with the decision, so vaccination campaigns can be targeted better.

- Task: two binary classification targets (`h1n1_vaccine`, `seasonal_vaccine`)
- Metric: mean ROC AUC over both targets
- Source: [DrivenData: Flu Shot Learning](https://www.drivendata.org/competitions/66/flu-shot-learning/)

## 2. Repository structure
```
├── data/            # data_dictionary.md, processed_data_dictionary.md (download the CSV files from DrivenData; they are git-ignored)
├── notebooks/       # numbered notebooks, one per step
├── reports/         # eda_report.md, cleaning_changes.md, modelling_decisions.md, insights.md, limitations_and_recommendations.md, result files (.json) and figures/
├── src/             # reusable code: cleaning, features, hypothesis tests, modelling, training, importance, insights
├── dashboard/       # Streamlit app (app.py)
├── requirements.txt
├── workflow.md      # plan, tickets, retrospectives, decision log
└── README.md
```

| Notebook | Content |
|---|---|
| `01_exploratory_data_analysis_rama` | Distributions and vaccination rates by group |
| `02_data_cleaning_rama_uyazi` | Cleaning decisions and the cleaned tables |
| `03_hypothesis_testing_rama` | Tests of H1 to H6 with effect sizes |
| `04_feature_engineering_rama` | Engineered features and their effect |
| `05_baseline_models_rama` | Logistic regression, random forest, gradient boosting |
| `06_tuning_and_evaluation_rama` | Tuning, metrics, ROC curves, experiment log |

## 3. Setup
```bash
git clone https://github.com/<user>/data-circle.git
cd data-circle/projects/flu-predictors
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
Download the four CSV files from DrivenData into `data/`: `training_set_features.csv`, `training_set_labels.csv`, `test_set_features.csv`, `submission_format.csv`.

## 4. How to reproduce
1. Run the notebooks in numeric order (`01` to `06`). Notebook 06 takes a few minutes up to about 15 minutes.
   Optional: `python src/holdout_check.py` runs the 80/20 hold-out check and writes `reports/holdout_results.json`.
2. Train the final models and write predictions:
   ```bash
   python src/train_model.py
   ```
   This creates `models/*.joblib` and `data/processed/submission.csv` (both git-ignored).
3. Sprint 3 analyses (about 2 and 3 minutes): `python src/importance.py` writes `reports/feature_importance.json` and the charts in `reports/figures/`; `python src/insights.py` writes `reports/insights.json`.
4. Dashboard (needs the two training CSV files in `data/`; the first load trains the final models, about 10 seconds):
   ```bash
   streamlit run dashboard/app.py
   ```
   Tabs: Overview (scores and cut-offs), What matters most, Vaccination by answer, Try it, Limits.

   | Overview | What matters most |
   |---|---|
   | ![Overview](reports/figures/dashboard_overview.png) | ![What matters most](reports/figures/dashboard_what_matters.png) |

   | Vaccination by answer | Try it |
   |---|---|
   | ![Vaccination by answer](reports/figures/dashboard_by_answer.png) | ![Try it](reports/figures/dashboard_try_it.png) |

   ![Limits](reports/figures/dashboard_limits.png)

## 5. Key findings
| Sprint | Summary |
|---|---|
| 1: EDA | About 21 % got the H1N1 vaccine and 47 % the seasonal one. A **doctor's recommendation** is the strongest factor for H1N1 (+40 percentage points), followed by perceived risk and perceived vaccine effectiveness. **Age** matters a lot for seasonal flu (28 % at 18-34, 67 % at 65+) but little for H1N1. Skipped questions carry information (missing insurance answer: 11 % vs 30 % H1N1 uptake). Details: `reports/eda_report.md` |
| 2: Modelling | Gradient boosting is best: **mean ROC AUC 0.867** (H1N1 0.872, seasonal 0.863, 5-fold CV). Logistic regression is only about 0.008 to 0.009 behind. On a single 80/20 hold-out split the tuned model scores 0.866 for both targets (`reports/holdout_results.json`). Missing-value flags helped; engineered scores changed the AUC by less than 0.001. Details: `reports/modelling_decisions.md` |
| 3: Insights | The three model types agree on what matters. For **H1N1**: the doctor's recommendation, the belief that the vaccine works and perceived risk. For **seasonal flu**: perceived risk, belief that the vaccine works, then age and the doctor's recommendation. A recommendation goes with 53 % uptake for H1N1 (14 % without) and 73 % for seasonal flu (35 % without). Answers work together: a boosting model that cannot combine them scores about 0.02 lower. A blank insurance answer is the biggest single H1N1 signal, a survey pattern and not a cause. Details: `reports/insights.md`; limits, ethics and recommendations: `reports/limitations_and_recommendations.md` |

## 6. Ethics and data use
Per CDC guidelines the data is used for statistical analysis only; we do not try to identify individuals or link the data with other identifiable datasets. The data is self-reported and old (2009 to 2010), missing answers are not random, and the model finds associations, not causes. Do not use it to make decisions about individuals.

## 7. Contributors
| Name | Focus |
|---|---|
| Rama Alhomsi | Project lead: EDA, hypothesis tests, cleaning, feature engineering, modelling, tuning, evaluation, feature importance, insights, dashboard, recommendations |
| Uyazi Dube | Sprint 1 with Rama (cleaning notebook, merged into `src/cleaning.py`); Sprint 2: baseline comparison of logistic regression, random forest and gradient boosting |

## 8. License
The code and documentation are released under the [MIT License](../../LICENSE). The data is not part of this repository: the CDC survey data comes from [DrivenData](https://www.drivendata.org/competitions/66/flu-shot-learning/) and stays under its own terms of use.
