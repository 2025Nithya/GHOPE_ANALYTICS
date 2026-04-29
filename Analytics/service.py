# services/dashboard_service.py

import pandas as pd
from db import get_engine
import analytics as ac


# ---------- Data Fetch ----------
def load_data():
    engine = get_engine()
    df_diag = pd.read_sql("SELECT * FROM vw_Clinical_TopDiagnoses", engine)
    df_patients = pd.read_sql("SELECT * FROM vw_Clinical_DailyPatients", engine)
    return df_diag, df_patients


# ---------- Individual Components ----------

def get_summary(df_patients):
    stats = ac.patient_stats(df_patients)
    stats["avg"] = round(stats["avg"], 2)
    return stats


def get_top_diagnoses(df_diag):
    df = ac.top_diagnoses(df_diag)
    return df.to_dict(orient="records")


def get_daily_trends(df_patients):
    df = ac.daily_trends(df_patients)
    df = df.sort_values("Date")
    df["Date"] = df["Date"].astype(str)
    return df.to_dict(orient="records")


def get_forecast(df_patients):
    trend = ac.daily_trends(df_patients)
    forecast_df = ac.forecast(trend)

    forecast_df["Forecast"] = forecast_df["Forecast"].fillna(0)
    forecast_df["Date"] = forecast_df["Date"].astype(str)

    return forecast_df.to_dict(orient="records")


# ---------- Main Dashboard ----------
def get_dashboard_data():
    df_diag, df_patients = load_data()

    return {
        "summary": get_summary(df_patients),
        "top_diagnoses": get_top_diagnoses(df_diag),
        "daily_trends": get_daily_trends(df_patients),
        "forecast": get_forecast(df_patients),
    }