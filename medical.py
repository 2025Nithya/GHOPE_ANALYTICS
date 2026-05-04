import streamlit as st
import pandas as pd
import plotly.express as px

from service import get_dashboard_data

data = get_dashboard_data()

st.title("Clinical Dashboard")

# ---------- KPIs ----------
stats = data["summary"]

col1, col2, col3, col4, col5, col6 = st.columns(6)
col1.metric("Total Patients", stats["total"])
col2.metric("Avg / Day", round(stats["avg"], 2))
col3.metric("Peak Day", stats["max"])
col4.metric("Recent (7 Days)", data["recent_registrations"])
col5.metric("Full History Visits", data["full_history_visits"])
col6.metric("Needs Attention", f"{data['critical_cases']} Critical Cases")

# ---------- Diagnoses ----------
st.subheader("Top Diagnoses")
df_diag = pd.DataFrame(data["top_diagnoses"])
fig_diag = px.bar(df_diag, x="Diagnosis", y="Count", title="Most Common Conditions")
st.plotly_chart(fig_diag, use_container_width=True)

# ---------- Trends ----------
st.subheader("Daily Patient Trends")
df_trend = pd.DataFrame(data["daily_trends"])
fig_trend = px.line(df_trend, x="Date", y="PatientCount", title="Patient Registration Flow")
st.plotly_chart(fig_trend, use_container_width=True)

# ---------- Forecast ----------
st.subheader("Forecast")
df_forecast = pd.DataFrame(data["forecast"])
fig_forecast = px.line(df_forecast, x="Date", y=["PatientCount","Forecast"], title="Patient Forecast")
st.plotly_chart(fig_forecast, use_container_width=True)

# ---------- Gender Split ----------
st.subheader("Gender Demographics")
df_gender = pd.DataFrame(data["gender_split"])
fig_gender = px.pie(df_gender, values="PatientCount", names="Gender", hole=0.4)
st.plotly_chart(fig_gender, use_container_width=True)

# ---------- Age Distribution ----------
st.subheader("Age Distribution")
df_age = pd.DataFrame(data["age_distribution"])
fig_age = px.bar(df_age, x="AgeRange", y="PatientCount", title="Demographic Split by Age Range")
st.plotly_chart(fig_age, use_container_width=True)

# ---------- Severity Distribution ----------
st.subheader("Severity Distribution")
df_severity = pd.DataFrame(data["severity_distribution"])
fig_severity = px.bar(df_severity, x="Severity", y="DiagnosisCount", title="Diagnosis Severity Levels")
st.plotly_chart(fig_severity, use_container_width=True)



