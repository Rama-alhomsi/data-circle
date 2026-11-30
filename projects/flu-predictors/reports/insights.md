# Sprint 3 insights (tickets 3.2 and 3.3)

All numbers come from the hidden 20 % (model trained on the 80 % only). Script: `src/insights.py`;
raw results: `reports/insights.json`. Importance of single questions: `reports/feature_importance.json`.
These are links in the data, not proven causes.

## 1. Do the three models agree? (3.3)
Yes. Logistic regression, random forest and boosting put almost the same questions in their top 8.

| | Top questions in all three models |
|---|---|
| H1N1 shot | doctor's recommendation, belief that the vaccine works, perceived H1N1 risk, whether the insurance question was left blank |
| Seasonal flu shot | belief that the vaccine works, perceived flu risk, age group, doctor's recommendation |

The order changes a little from model to model; the set does not. That makes the finding more trustworthy than
a result from one model alone.

## 2. Non-linearity and interactions (3.2)
Vaccination rates in the 80 %, by answer (share who got the shot):

| Question | Low answer | High answer |
|---|---|---|
| H1N1: doctor recommended it | no: 14 % | yes: 53 % |
| H1N1: believes vaccine works (1 to 5) | 1: 5 % | 5: 41 % |
| H1N1: perceived risk (1 to 5) | 1: 9 % | 5: 51 % |
| Seasonal: doctor recommended it | no: 35 % | yes: 73 % |
| Seasonal: believes vaccine works (1 to 5) | 1: 16 % | 5: 71 % |
| Seasonal: age group (youngest to oldest) | 29 % | 67 % |

- The rise is not a straight line for H1N1. Rates stay low from 1 to 3 or 4 and then jump at 5 (belief 4: 18 %, belief 5: 41 %). A simple scorecard cannot draw that.
- Doctor and risk work together. For seasonal flu, people with a recommendation and the highest risk score vaccinate at 87 %, against 36 % with neither.
- Test with boosting set to not combine questions: score 0.846 (H1N1) and 0.851 (seasonal), against 0.866 and 0.866 for the chosen model. The drop is 0.015 to 0.020, clearly more than the normal wobble of about 0.004. Combinations matter, and the engineered doctor-times-risk column captures a large part of them.
- SHAP is not installed in our environment, so we used permutation importance and plain rates instead; they answer the same question in a way that is easier to explain.

## 3. Back to the hypotheses (3.3)
| Hypothesis | What the models show |
|---|---|
| H1 Beliefs matter | Supported. Belief that the vaccine works is in the top 3 for both vaccines. |
| H2 Demographics are key | Partly. Age matters a lot for the seasonal shot, much less for H1N1. Sex and education are small. |
| H3 Preventive behaviours | Weak. They appear only low in the lists. |
| H4 Risk perception | Supported. Top 4 for both vaccines. |
| H5 Vaccines correlated | Supported. The seasonal doctor recommendation also helps predict the H1N1 shot. |
| H6 Doctor and insurance | Doctor: strongly supported. Insurance: the answer itself matters little; leaving the question blank matters (see below). |

## 4. A result to handle with care
For H1N1, the biggest single driver is whether the insurance question was left blank: 30 % of people who
answered it were vaccinated, against 11 % of those who skipped it. This is a survey pattern, not a reason to
ask about insurance. It matches the Sprint 1 decision to keep missing answers as information.
