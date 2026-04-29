import streamlit as st
import pandas as pd

from db import get_engine
import analytics as ac   # ✅ correct import

engine = get_engine()

# Load data
df_diag = pd.read_sql("SELECT * FROM vw_Clinical_TopDiagnoses", engine)
df_patients = pd.read_sql("SELECT * FROM vw_Clinical_DailyPatients", engine)

st.title("Clinical Dashboard")

# ---------- KPIs ----------
stats = ac.patient_stats(df_patients)

col1, col2, col3 = st.columns(3)
col1.metric("Total Patients", stats["total"])
col2.metric("Avg / Day", round(stats["avg"], 2))
col3.metric("Peak Day", stats["max"])

# ---------- Diagnoses ----------
st.subheader("Top Diagnoses")

top_diag = ac.top_diagnoses(df_diag)
st.bar_chart(top_diag.set_index("Diagnosis")["Count"])

# ---------- Trends ----------
st.subheader("Daily Patient Trends")

trend = ac.daily_trends(df_patients)
st.line_chart(trend.set_index("Date")["PatientCount"])

# ---------- Forecast ----------
st.subheader("Forecast")

forecast_df = ac.forecast(trend)
st.line_chart(forecast_df.set_index("Date")[["PatientCount", "Forecast"]])