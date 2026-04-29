import pandas as pd


#1.Top Diagnoses Logic
def top_diagnoses(df):
    return df.groupby("Diagnosis")["Count"].sum().reset_index().sort_values(
        "Count", ascending=False
    )


#2. Daily Patient Trend
def daily_trends(df):
    df["Date"] = pd.to_datetime(df["Date"])
    return df.groupby("Date")["PatientCount"].sum().reset_index()