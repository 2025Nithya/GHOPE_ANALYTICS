import streamlit as st
import pandas as pd

from services.dashboard_service import get_dashboard_data

data = get_dashboard_data()

st.title("Clinical Dashboard")

# ---------- KPIs ----------
stats = data["summary"]

col1, col2, col3 = st.columns(3)
col1.metric("Total Patients", stats["total"])
col2.metric("Avg / Day", round(stats["avg"], 2))
col3.metric("Peak Day", stats["max"])

# ---------- Diagnoses ----------
st.subheader("Top Diagnoses")

df_diag = pd.DataFrame(data["top_diagnoses"])
st.bar_chart(df_diag.set_index("Diagnosis")["Count"])

# ---------- Trends ----------
st.subheader("Daily Patient Trends")

df_trend = pd.DataFrame(data["daily_trends"])
st.line_chart(df_trend.set_index("Date")["PatientCount"])

# ---------- Forecast ----------
st.subheader("Forecast")

df_forecast = pd.DataFrame(data["forecast"])
st.line_chart(df_forecast.set_index("Date")[["PatientCount", "Forecast"]])