# services/dashboard_service.py

import pandas as pd
from db import get_engine
import analytics as ac


# ---------- Data Fetch ----------
def load_data():
    engine = get_engine()
    df_diag = pd.read_sql("SELECT * FROM vw_Clinical_TopDiagnoses", engine)
    df_patients = pd.read_sql("SELECT * FROM vw_Clinical_DailyPatients", engine)

    # Gender distribution
    df_gender = pd.read_sql("""
        SELECT ri.Description AS Gender, COUNT(*) AS PatientCount
        FROM Clinical.Patient p
        JOIN Utility.ReferenceItem ri ON p.GenderId = ri.Id
        WHERE ri.ReferenceId = '5DC5E7E1-D14A-4DA4-8C35-FB755DC2F310'
        GROUP BY ri.Description
    """, engine)

    # Severity distribution
    df_severity = pd.read_sql("""
    SELECT ri.Description AS Severity, COUNT(*) AS DiagnosisCount
    FROM Clinical.Diagnosis d
    JOIN Utility.ReferenceItem ri ON d.SeverityId = ri.Id
    WHERE ri.ReferenceId = 'E80C8351-962E-44D7-87B5-7B9FDD68B9E6'
    GROUP BY ri.Description
""", engine)


    # Age distribution
    df_age = pd.read_sql("""
        SELECT Age, COUNT(*) AS PatientCount
        FROM Clinical.Patient
        GROUP BY Age
    """, engine)

    return df_diag, df_patients, df_gender, df_age, df_severity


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
    df_diag, df_patients, df_gender, df_age, df_severity = load_data()

    # Calculate critical cases from severity distribution
    critical_count = int(
        df_severity[df_severity["Severity"].str.lower() == "critical"]["DiagnosisCount"].sum()
    )

    return {
        "summary": get_summary(df_patients),
        "top_diagnoses": get_top_diagnoses(df_diag),
        "daily_trends": get_daily_trends(df_patients),
        "forecast": get_forecast(df_patients),
        "gender_split": ac.gender_split(df_gender).to_dict(orient="records"),
        "age_distribution": ac.age_distribution(df_age).to_dict(orient="records"),
        "severity_distribution": df_severity.to_dict(orient="records"),
        "critical_cases": critical_count,
        "recent_registrations": ac.recent_registrations(df_patients),
        "full_history_visits": ac.full_history_visits(df_patients),
    }

