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
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date")
    df["Forecast"] = df["PatientCount"].rolling(window).mean()
    return df

# 5. Gender Split
def gender_split(df):
    """
    Calculate gender distribution as percentages.
    Expects a 'Gender' column with values like 'Male', 'Female', etc.
    """
    df_counts = df.groupby("Gender")["PatientCount"].sum().reset_index()
    total = df_counts["PatientCount"].sum()
    df_counts["Percentage"] = (df_counts["PatientCount"] / total * 100).round(2)
    return df_counts.sort_values("Percentage", ascending=False)


#6. Age Distribution
def age_distribution(df, bins=None):
    """
    Create age range distribution.
    Expects an 'Age' column with numeric values.
    """
    if bins is None:
        bins = [0, 10, 20, 30, 40, 50, 60, 70, 80, 100]  # default ranges

    labels = [f"{bins[i]}-{bins[i+1]-1}" for i in range(len(bins)-1)]
    df["AgeRange"] = pd.cut(df["Age"], bins=bins, labels=labels, right=False)

    df_counts = df.groupby("AgeRange")["PatientCount"].sum().reset_index()
    return df_counts.sort_values("AgeRange")

#7. Needs Attention
def critical_cases(df):
    """
    Count patients flagged as critical.
    Expects a 'CriticalFlag' column (boolean or 0/1).
    """
    return int(df[df["CriticalFlag"] == 1]["PatientCount"].sum())

#8.Recent Registrations
def recent_registrations(df, days=7):
    """
    Count new patient registrations in the last N days.
    Expects 'Date' column and 'PatientCount'.
    """
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"])
    cutoff = df["Date"].max() - pd.Timedelta(days=days)
    recent_df = df[df["Date"] > cutoff]
    return int(recent_df["PatientCount"].sum())


#9.Full History Visits
def full_history_visits(df):
    """
    Return cumulative patient visits across all time.
    Expects 'PatientCount' column.
    """
    return int(df["PatientCount"].sum())

