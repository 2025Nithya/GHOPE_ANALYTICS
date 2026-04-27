# GHOPE Analytics - System Architecture

This document provides a comprehensive overview of the GHOPE Analytics project architecture. It is designed to be understood by all stakeholders, including Tech Leads, Project Managers, Middleware Teams, and Data Engineers.

## 1. High-Level Overview
GHOPE Analytics is a clinical data visualization and reporting platform. It extracts data from a centralized Microsoft SQL Server database, processes it through a Python-based REST API, and presents it to users via a modern, interactive React web application.

The system follows a classic **Three-Tier Architecture**:
1. **Presentation Layer (Frontend):** A React.js Single Page Application (SPA).
2. **Logic Layer (Middleware/API):** A FastAPI Python service.
3. **Data Layer (Backend):** Microsoft SQL Server.

## 2. Component Details

### A. The Presentation Layer (Frontend)
- **Framework:** React 19 using Vite as the build tool for fast hot-reloading.
- **Styling:** Tailwind CSS 4.0 for rapid, utility-first UI design.
- **Data Visualization:** Recharts for rendering charts (Bar charts, Line charts, Pie charts, etc.).
- **Icons:** Lucide React.
- **Network Requests:** Axios for making asynchronous HTTP calls to the Middleware API.

**Directory Structure:**
- `/frontend/src/components/Dashboard.jsx`: The main view containing all the analytical widgets and graphs.
- `/frontend/src/App.jsx`: The root component that houses the Dashboard.

### B. The Logic Layer (Middleware / API)
The middleware is the most critical part of the system's stability. It acts as a protective buffer between the raw database and the frontend application.
- **Framework:** FastAPI (Python) - chosen for its speed, automatic documentation, and type-safety.
- **Data Processing:** Pandas is used heavily to transform raw SQL query results into structured JSON data that the frontend expects.

**Service-Oriented Architecture Implementation:**
To ensure long-term maintainability, the API is decoupled into three distinct layers:
1.  **`api/main.py` (The Router):** 
    - Handles incoming HTTP requests from the frontend.
    - Manages CORS (Cross-Origin Resource Sharing).
    - Returns JSON responses.
    - *Crucially, this file contains NO SQL queries.* It delegates all data fetching to the services layer.
2.  **`api/services.py` (The Service Layer / DAL):**
    - The **Data Access Layer (DAL)**. This is where the business logic and SQL queries live.
    - If the database schema changes (e.g., a table is renamed from `Clinical.Patient` to `Clinical.Patients_V2`), *only this file needs to be updated*. The frontend and the `main.py` router will remain unaffected.
3.  **`api/database.py` (The Connection Manager):**
    - Handles the physical connection to the MS SQL Server using SQLAlchemy and PyODBC.
    - Loads credentials securely from `.env` files.

### C. The Data Layer (Database)
- **Engine:** Microsoft SQL Server (Azure Hosted).
- **Driver:** ODBC Driver 17 for SQL Server.
- **Key Schemas Used:**
    - `Clinical`: Core patient data (`Patient`, `Encounter`, `Observation`, `Diagnosis`, etc.).
    - `Camp`: Health camp organizational data.
    - `Utility`: Reference and lookup tables (e.g., Gender, Blood Group descriptions).
    - `Pharmacy`: Medicine stock.

### D. Alternative Dashboard (Streamlit)
- **File:** `app.py`
- **Purpose:** A lightweight, secondary dashboard built using Streamlit. It connects directly to the database to render rapid prototypes or simple views (`vw_Clinical_TopDiagnoses`, `vw_Clinical_DailyPatients`). It operates independently of the FastAPI middleware and React frontend.

## 3. Data Flow
1. **User Action:** A user opens the React Dashboard in their browser.
2. **API Request:** The React app uses Axios to send a GET request to the FastAPI server (e.g., `GET /api/dashboard/summary`).
3. **Routing:** `api/main.py` receives the request and calls `services.fetch_summary()`.
4. **Data Fetching:** `api/services.py` connects to the DB via `api/database.py`, executes the SQL query, processes the result using Pandas, and returns a Python dictionary.
5. **Response:** FastAPI automatically serializes the dictionary into JSON and sends it back to the React app.
6. **Render:** React updates the state and Recharts renders the updated data visually.

## 4. Security & Environment
- **Environment Variables:** All sensitive data (DB Server IP, Username, Password) are stored in a `.env` file which is *never* committed to version control.
- **CORS:** The API currently allows all origins (`*`) for development purposes. This must be restricted to specific frontend domains before production deployment.

## 5. Future Scalability
Because of the Service-Oriented Architecture introduced in the API, the system is highly scalable:
- If a mobile app is built in the future, it can consume the exact same endpoints in `api/main.py` without any changes to the backend.
- If the database migrates from MS SQL to PostgreSQL, only `api/services.py` and the connection string in `api/database.py` need rewriting. The frontend remains completely unaware of the change.
