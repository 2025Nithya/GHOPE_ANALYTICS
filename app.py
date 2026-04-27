import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

# Load environment variables if .env exists
load_dotenv()

# Connection details (Hardcoded as per user request, but can be overridden by .env)
server = os.getenv("DB_SERVER", "win2022ggvm5.centralindia.cloudapp.azure.com,1401")
database = os.getenv("DB_NAME", "DEVGHOPE_BACKUP")
username = os.getenv("DB_USER", "sa")
password = os.getenv("DB_PASS", "Irpr2n.123!")

# Create SQLAlchemy engine
# Note: Ensure ODBC Driver 17 or 18 is installed on the system
engine = create_engine(
    f"mssql+pyodbc://{username}:{password}@{server}/{database}"
    "?driver=ODBC+Driver+17+for+SQL+Server&Encrypt=yes&TrustServerCertificate=yes"
)

def fetch_data(query):
    try:
        with engine.connect() as conn:
            df = pd.read_sql(query, conn)
        return df
    except Exception as e:
        st.error(f"Error connecting to database: {e}")
        return pd.DataFrame()

# Streamlit UI
st.set_page_config(page_title="GHOPE Clinical Analytics", layout="wide")

st.title("🏥 Clinical Analytics Dashboard")
st.markdown("---")

# Query Top Diagnoses
sql_diag = "SELECT TOP 20 * FROM vw_Clinical_TopDiagnoses ORDER BY Count DESC;"
df_diag = fetch_data(sql_diag)

# Query Daily Patients
sql_patients = "SELECT TOP 20 * FROM vw_Clinical_DailyPatients ORDER BY Date DESC;"
df_patients = fetch_data(sql_patients)

col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Top 20 Diagnoses")
    if not df_diag.empty:
        # Ensure 'Diagnosis' and 'Count' columns exist in the view
        if 'Diagnosis' in df_diag.columns and 'Count' in df_diag.columns:
            st.bar_chart(df_diag.set_index("Diagnosis")["Count"])
        else:
            st.write("View 'vw_Clinical_TopDiagnoses' returned unexpected columns:")
            st.dataframe(df_diag)
    else:
        st.info("No data available for Top Diagnoses.")

with col2:
    st.subheader("📈 Daily Patient Counts")
    if not df_patients.empty:
        # Ensure 'Date' and 'PatientCount' columns exist in the view
        if 'Date' in df_patients.columns and 'PatientCount' in df_patients.columns:
            # Sort by date for proper line chart display
            df_patients['Date'] = pd.to_datetime(df_patients['Date'])
            df_patients = df_patients.sort_values('Date')
            st.line_chart(df_patients.set_index("Date")["PatientCount"])
        else:
            st.write("View 'vw_Clinical_DailyPatients' returned unexpected columns:")
            st.dataframe(df_patients)
    else:
        st.info("No data available for Daily Patient Counts.")

st.markdown("---")
st.caption("GHOPE Analytics - Data powered by DEVGHOPE_BACKUP")
