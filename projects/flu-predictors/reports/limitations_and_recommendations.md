# Limits, ethics and recommendations (Sprint 3, tickets 3.4 and 3.6)

Evidence: `reports/insights.md`, `reports/feature_importance.json`, `reports/holdout_results.json`.

## 1. What the model and the data cannot tell us (3.4)
| Limit | What it means |
|---|---|
| Scores come from our own hidden 20 % | We have not seen the official DrivenData test score yet. Our 20 % is a fair estimate, not the final result. |
| One survey, 2009 to 2010 | Answers are self-reported and may be inexact. Results may not carry over to other years or countries. |
| Links, not causes | A doctor's recommendation goes with vaccination (H1N1: 53 % with it, 14 % without), but people who already wanted the shot may also be the ones who got a recommendation. |
| Blank answers carry information | Leaving the insurance question blank is the biggest single signal for H1N1 (30 % answered and vaccinated, 11 % skipped). This is a survey pattern; it is not something to act on. |
| Scores are close | Logistic regression, forest and boosting are within about 0.01 AUC of each other, so no model is dramatically better. XGBoost was not tested. |
| A cut-off is a choice | The same model catches 51 % of real H1N1 vaccinees at cut-off 0.50 and 68 % at 0.30, with more false alarms. Which is right depends on the cost of an extra message or visit. |

## 2. Bias and ethics (3.4)
- The model uses personal answers such as age, sex, race, education, income and job. It must not be used to refuse care, to deny a service, or to treat groups differently in a harmful way.
- Using predictions to decide whom to **inform or support** is different from using them to decide whom to **exclude**. We recommend only the first.
- A model learned from past behaviour repeats past patterns. If some groups were reached less in 2009, the model may expect less from them, and a campaign built on it could widen the gap.
- Predictions are probabilities for groups, not facts about one person. They should not be shown to an individual as a verdict.
- The data are anonymous. Any real use would still need data protection checks and a clear purpose.

## 3. Recommendations for public-health teams (3.6)
These follow from what the models rely on. They are ideas to test, not proven results.

1. **Make the doctor's recommendation routine.** It is among the strongest signals for both vaccines (seasonal: 73 % with a recommendation, 35 % without). Give clinics simple reminders and short scripts, so every eligible patient hears it.
2. **Explain clearly that the vaccine works.** Belief in effectiveness is a top driver for both vaccines. For H1N1, vaccination jumps only at the highest belief level (18 % at level 4, 41 % at level 5), so messages should aim to move people from "probably" to "sure".
3. **Explain the personal risk honestly.** Perceived risk is a top-four driver. Use plain facts about who gets seriously ill, and avoid scare tactics.
4. **Reach younger adults for the seasonal shot.** Uptake rises from 29 % in the youngest group to 67 % in the oldest. Younger adults are the largest gap.
5. **Match the effort to the cost.** A cheap text message can use a wide net (more false alarms), a home visit needs a cautious cut-off.
6. **Test before scaling.** Run a small pilot with a comparison group, because our results show links, not causes.
