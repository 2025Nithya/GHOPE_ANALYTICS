import streamlit as st
import pandas as pd

from db import get_engine
import analytics as ac

engine = get_engine()

#1.Load Data

df_diag = pd.read_sql("SELECT * FROM vw_Clinical_TopDiagnoses", engine)
df_patients = pd.read_sql("SELECT * FROM vw_Clinical_DailyPatients", engine)

#2. UI
st.title("Clinical Dashboard")

#3.Diagnoses Section
st.subheader("Top Diagnoses")

diagnosis_filter = st.selectbox(
    "Choose Diagnosis",
    df_diag["Diagnosis"].unique()
)

filtered = df_diag[df_diag["Diagnosis"] == diagnosis_filter]

st.bar_chart(filtered.set_index("Diagnosis")["Count"])

#4. Trend
st.subheader("Daily Patient Trends")

df_patients["Date"] = pd.to_datetime(df_patients["Date"])
df_patients = df_patients.sort_values("Date")

st.line_chart(df_patients.set_index("Date")["PatientCount"])