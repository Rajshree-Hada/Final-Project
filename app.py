import json
import joblib
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="Hours worked: how far can we see?", layout="wide")
st.title("Hours worked per worker: a five-year forecast for rich countries")
st.markdown("What the next five years of annual hours per worker could look like for a chosen country, "
            "with an honest range, for analysts planning pensions, taxes and working-time policy.")

@st.cache_resource
def load():
    return (joblib.load("model.pkl"), json.load(open("app_numbers.json")),
            pd.read_csv("latest_features.csv").set_index("countrycode"),
            pd.read_csv("hours_history.csv"))

model, nums, latest, history = load()

# ---- Inputs
st.sidebar.header("Scenario")
country = st.sidebar.selectbox("Country (ISO code)", sorted(latest.index),
                               index=sorted(latest.index).index("USA") if "USA" in latest.index else 0)
start = latest.loc[country]
hours_now = st.sidebar.slider("Hours per worker now", 1000, 3200, int(round(start["avh"])), 10)
hours_chg = st.sidebar.slider("Change in hours over the last 5 years", -300, 150, int(round(start["avh_change_5y"])), 5)
gdp_growth = st.sidebar.slider("GDP per person growth over the last 5 years (log points)", -0.20, 0.60,
                               float(round(start["gdp_growth_5y"], 2)), 0.01)
st.sidebar.caption(f"Held at the latest value for {country}: log GDP per person {start['log_gdp_pc']:.2f}, "
                   f"top 1% income share {start['top1_share']:.1%}. Latest data year: {int(start['last_year'])}.")

# ---- Prediction: the model predicts the change in hours, so add it to today's hours
row = {c: 0.0 for c in nums["columns"]}
row.update({"avh": hours_now, "avh_change_5y": hours_chg, "log_gdp_pc": start["log_gdp_pc"],
            "gdp_growth_5y": gdp_growth, "top1_share": start["top1_share"]})
if f"countrycode_{country}" in row:
    row[f"countrycode_{country}"] = 1.0
X = pd.DataFrame([row])[nums["columns"]]

change = float(model.predict(X)[0])
pred = hours_now + change
lo, hi = pred + nums["err_lo"], pred + nums["err_hi"]
target_year = int(start["last_year"]) + nums["horizon"]

c1, c2, c3 = st.columns(3)
c1.metric(f"Forecast hours in {target_year}", f"{pred:,.0f}", f"{change:+.0f} vs now")
c2.metric(f"{nums['level']:.0%} interval", f"{lo:,.0f} to {hi:,.0f}")
c3.metric("Keynes's 15-hour week", f"{nums['keynes_hours']:,}")
st.caption(f"The interval is the middle 90% of the errors the model made on held-out years; on other held-out rows it "
           f"covered {nums['measured_coverage']:.0%}. The model's typical miss was {nums['test_rmse']:.0f} hours, against "
           f"{nums['naive_rmse']:.0f} for simply assuming no change, so treat the forecast as a range, not a number. "
           "It shows typical error, not uncertainty in the model itself, and it cannot anticipate a shock like 2020.")

# ---- Chart that moves with the inputs: history, the forecast and its band, and Keynes
h = history[history["countrycode"] == country].sort_values("year")
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(h["year"], h["avh"], color="steelblue", lw=2, label=f"{country}: actual hours")
ax.errorbar([target_year], [pred], yerr=[[pred - lo], [hi - pred]], fmt="o", color="firebrick",
            capsize=6, label=f"forecast {target_year} with 90% interval")
ax.plot([int(start["last_year"]), target_year], [hours_now, pred], ls=":", color="firebrick")
ax.axhline(nums["keynes_hours"], ls="--", color="black", label="Keynes: 15-hour week")
ax.set_ylim(500, max(h["avh"].max(), hi) + 150)
ax.set_xlabel("year")
ax.set_ylabel("annual hours per worker")
ax.legend(loc="lower left")
st.pyplot(fig)
