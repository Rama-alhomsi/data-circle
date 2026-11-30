"""Flu Predictors dashboard (Sprint 3, ticket 3.5).

Run from the project folder (virtual environment active):
    streamlit run dashboard/app.py

It shows results that are already saved in reports/ and trains the two final models once (about 10 seconds)
for the small "try it" demo. It needs data/training_set_features.csv and data/training_set_labels.csv.
"""
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.dashboard_logic import (AGE_GROUPS, NAMES, TARGETS, load_raw, load_report,  # noqa: E402
                                 predict, train_models)

st.set_page_config(page_title="Flu Predictors", layout="wide")

LABELS = {
    "doctor_recc_h1n1": "Doctor recommended H1N1 shot",
    "doctor_recc_seasonal": "Doctor recommended seasonal shot",
    "opinion_h1n1_vacc_effective": "Believes H1N1 vaccine works",
    "opinion_seas_vacc_effective": "Believes seasonal vaccine works",
    "opinion_h1n1_risk": "Perceived H1N1 risk",
    "opinion_seas_risk": "Perceived seasonal flu risk",
    "opinion_h1n1_sick_from_vacc": "Worry: H1N1 vaccine makes you sick",
    "opinion_seas_sick_from_vacc": "Worry: seasonal vaccine makes you sick",
    "health_insurance_missing": "Insurance question left blank",
    "health_insurance": "Has health insurance",
    "age_group_ord": "Age group",
    "doctor_x_risk_h1n1": "Doctor advice x risk (H1N1)",
    "doctor_x_risk_seasonal": "Doctor advice x risk (seasonal)",
    "employment_industry": "Industry",
    "n_missing_answers": "Number of blank answers",
    "preventive_behavior_score": "Preventive behaviours",
    "h1n1_risk_perception": "Risk perception (H1N1)",
    "seasonal_risk_perception": "Risk perception (seasonal)",
    "priority_group": "Priority group",
    "health_worker": "Health worker",
    "education_ord": "Education",
    "sex": "Sex",
    "race": "Race",
}


def nice(name: str) -> str:
    return LABELS.get(name, name.replace("_", " "))


@st.cache_data
def reports():
    return {n: load_report(n) for n in ["holdout_results.json", "feature_importance.json", "insights.json"]}


@st.cache_resource(show_spinner="Training the two final models (about 10 seconds)...")
def bundle():
    return train_models(load_raw())


R = reports()
HOLD = R["holdout_results.json"]

st.title("Flu Predictors")
st.caption("Who gets a flu shot? A 2009 US survey, two models, one question: which answers go with vaccination?")

tab_over, tab_drive, tab_rates, tab_try, tab_limits = st.tabs(
    ["Overview", "What matters most", "Vaccination by answer", "Try it", "Limits"])

with tab_over:
    st.subheader("How well does the model do?")
    st.write("The model learned from 80 % of the people and was tested on the 20 % it never saw. "
             "The score (ROC AUC) is the chance that the model ranks a person who got the shot above one who did not: "
             "0.5 is a coin flip, 1.0 is perfect.")
    cols = st.columns(2)
    for col, t in zip(cols, TARGETS):
        col.metric(NAMES[t], f"{HOLD[t]['roc_auc']['hgb_tuned']:.3f}")
        scores = pd.DataFrame({"Model": ["Scorecard", "Forest", "Boosting", "Boosting (tuned)"],
                               "Score": [HOLD[t]["roc_auc"][k] for k in ["logreg", "rf", "hgb", "hgb_tuned"]]})
        fig = px.bar(scores, x="Model", y="Score", range_y=[0.5, 1.0], text="Score")
        col.plotly_chart(fig)
    st.subheader("How many vaccinees do we catch? It depends on the cut-off")
    pick = st.radio("Vaccine", [NAMES[t] for t in TARGETS], horizontal=True)
    t = [k for k, v in NAMES.items() if v == pick][0]
    c1, c2 = st.columns(2)
    for col, key, title in [(c1, "threshold_0.50", "Cautious (cut-off 0.50)"), (c2, "threshold_0.30", "Wider net (cut-off 0.30)")]:
        m = HOLD[t][key]
        col.markdown(f"**{title}**")
        col.write(f"Spotted {m['TP']:,} of {m['TP'] + m['FN']:,} people who got the shot "
                  f"({m['recall']:.0%}). False alarms: {m['FP']:,}.")

with tab_drive:
    st.subheader("Which answers does the model rely on?")
    st.write("We shuffled one answer at a time and measured how much the score drops. A bigger drop means the model needs that answer.")
    pick = st.radio("Vaccine ", [NAMES[t] for t in TARGETS], horizontal=True, key="drive")
    t = [k for k, v in NAMES.items() if v == pick][0]
    top = pd.DataFrame(R["feature_importance.json"][t]["top"])
    top["Answer"] = top["feature"].map(nice)
    fig = px.bar(top.iloc[::-1], x="auc_drop", y="Answer", orientation="h", error_x="spread",
                 labels={"auc_drop": "Drop in score when shuffled"})
    st.plotly_chart(fig)
    st.info("Leaving the insurance question blank is a survey pattern, not a cause. These are links, not proven causes.")

with tab_rates:
    st.subheader("Share of people who got the shot, by answer")
    pick = st.radio("Vaccine  ", [NAMES[t] for t in TARGETS], horizontal=True, key="rates")
    t = [k for k, v in NAMES.items() if v == pick][0]
    rates = R["insights.json"][t]["rates"]
    feat = st.selectbox("Answer", list(rates), format_func=nice)
    df = pd.DataFrame([{"Answer": k, "Share vaccinated": v[0], "People": v[1]} for k, v in rates[feat].items()])
    fig = px.bar(df, x="Answer", y="Share vaccinated", hover_data=["People"], range_y=[0, 1])
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig)
    st.caption("1 to 5 scales: 1 is the lowest, 5 the highest. 'nan' means the question was left blank. Computed on the 80 % training part.")

with tab_try:
    st.subheader("Try it: a typical person with four answers changed")
    st.write("Everything else is set to the typical answer of the survey. The result is the model's estimate for a "
             "group of people who answer like this. It is not a verdict about any one person.")
    pick = st.radio("Vaccine   ", [NAMES[t] for t in TARGETS], horizontal=True, key="try")
    t = [k for k, v in NAMES.items() if v == pick][0]
    c1, c2 = st.columns(2)
    doctor = c1.radio("Doctor recommended the shot?", [0, 1], format_func=lambda x: "Yes" if x else "No", horizontal=True)
    age = c1.selectbox("Age group", AGE_GROUPS)
    eff = c2.slider("Believes the vaccine works (1 = not at all, 5 = very much)", 1, 5, 4)
    risk = c2.slider("Thinks the illness is a risk to them (1 = low, 5 = high)", 1, 5, 2)
    p = predict(bundle(), t, doctor, eff, risk, age)
    st.metric("Estimated chance of getting the shot", f"{p:.0%}")
    st.progress(min(max(p, 0.0), 1.0))

with tab_limits:
    st.subheader("What this cannot tell us")
    st.markdown("""
- Scores come from our own hidden 20 %. The official DrivenData score is not known yet.
- One self-reported survey from 2009 to 2010. It may not carry over to other years or places.
- Links, not causes. A doctor's advice goes with vaccination, but people who already wanted the shot may also be the ones who got advice.
- Use predictions to decide whom to **inform or support**, never whom to exclude.
- Details and recommendations: `reports/limitations_and_recommendations.md`.
""")
