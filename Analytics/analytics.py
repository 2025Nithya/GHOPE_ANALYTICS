import pandas as pd

# 1. Top Diagnoses
def top_diagnoses(df):
    return df.groupby("Diagnosis")["Count"].sum().reset_index().sort_values(
        "Count", ascending=False
    )

# 2. Daily Trends
def daily_trends(df):
    df["Date"] = pd.to_datetime(df["Date"])
    return df.groupby("Date")["PatientCount"].sum().reset_index()

# 3. Patient Stats (KPI)
def patient_stats(df):
    return {
        "total": int(df["PatientCount"].sum()),
        "avg": float(df["PatientCount"].mean()),
        "max": int(df["PatientCount"].max())
    }

# 4. Forecast (Moving Average)
def forecast(df, window=3):
    df = df.copy()
    df["Forecast"] = df["PatientCount"].rolling(window).mean()
    return df