# GHOPE Analytics Dashboard

A Streamlit-based clinical analytics dashboard for GHOPE, connecting to the `DEVGHOPE_BACKUP` SQL Server database.

## Prerequisites

1.  **Python 3.11+**
2.  **Microsoft ODBC Driver for SQL Server**:
    *   **macOS**: `brew tap microsoft/mssql-release && brew install msodbcsql17 mssql-tools` (or version 18).
    *   **Windows**: Download and install from Microsoft's website.
    *   **Linux**: Follow Microsoft's official documentation for your distribution.

## Setup & Running

1.  **Activate Virtual Environment**:
    ```bash
    source venv/bin/activate
    ```

2.  **Install Dependencies** (if not already done):
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the Dashboard**:
    ```bash
    streamlit run app.py
    ```

## Database Configuration

The connection details are stored in the `.env` file. You can modify them there:

*   `DB_SERVER`: The SQL Server address and port.
*   `DB_NAME`: The database name (`DEVGHOPE_BACKUP`).
*   `DB_USER`: The username (`sa`).
*   `DB_PASS`: The password.

## Integration Note

This project is designed to be standalone for now but uses views (`vw_Clinical_TopDiagnoses`, `vw_Clinical_DailyPatients`) which should exist in the `DEVGHOPE_BACKUP` database for the charts to populate correctly.
