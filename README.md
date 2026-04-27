# GHOPE Analytics Dashboard

GHOPE Analytics is a comprehensive clinical data visualization platform designed to provide real-time insights into patient demographics, encounter volumes, critical diagnoses, and health camp performance. 

This project is built using a modern, decoupled architecture ensuring that the frontend, middleware, and database layers can scale and evolve independently.

---

## 🛠 Technical Stack

### Presentation Layer (Frontend)
- **React 19:** The core UI library.
- **Vite:** Next-generation frontend tooling for fast builds and hot module replacement.
- **Tailwind CSS 4.0:** Utility-first CSS framework for styling.
- **Recharts:** Composable charting library built on React components for data visualization.
- **Lucide React:** Beautiful and consistent iconography.
- **Axios:** Promise-based HTTP client for making API requests.

### Middleware / API Layer (Backend)
- **Python 3.11+:** The core programming language.
- **FastAPI:** A modern, fast (high-performance), web framework for building APIs.
- **Uvicorn:** Lightning-fast ASGI server implementation for Python.
- **Pandas:** Powerful data manipulation and analysis library, used to process SQL results.

### Data Layer (Database)
- **Microsoft SQL Server:** The core relational database (Azure hosted).
- **SQLAlchemy:** The Python SQL toolkit and Object Relational Mapper (used here primarily as an engine for executing raw SQL via the DAL).
- **PyODBC:** An open-source Python module that makes accessing ODBC databases simple.

---

## 📁 Project Structure & Architecture

The project strictly follows a **Service-Oriented Architecture (SOA)**. For a deep dive into how the components interact, please refer to the [ARCHITECTURE.md](./ARCHITECTURE.md) file.

```text
GHOPE-ANALYTICS/
│
├── api/                        # Middleware API Layer
│   ├── __init__.py
│   ├── database.py             # Database connection engine (DB Credentials handled here)
│   ├── main.py                 # FastAPI Router (HTTP Request/Response handling)
│   └── services.py             # Data Access Layer (DAL) - All SQL queries live here!
│
├── frontend/                   # React Presentation Layer
│   ├── src/
│   │   ├── components/
│   │   │   └── Dashboard.jsx   # Main analytical dashboard UI
│   │   ├── App.jsx             # Root React component
│   │   └── main.jsx            # React mounting point
│   ├── package.json            # Node.js dependencies
│   └── vite.config.js          # Vite bundler configuration
│
├── app.py                      # Alternative lightweight Streamlit dashboard
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (DO NOT COMMIT)
└── ARCHITECTURE.md             # Detailed system architecture documentation
```

---

## 🚀 Getting Started

### Prerequisites
1. **Node.js** (v18 or higher) for the frontend.
2. **Python** (v3.11 or higher) for the backend.
3. **ODBC Driver 17 for SQL Server** installed on your operating system (required by PyODBC to connect to MS SQL).

### 1. Backend Setup (FastAPI Middleware)

1. Navigate to the root directory of the project.
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```
3. Install the Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file in the root directory and add your database credentials:
   ```env
   DB_SERVER=your_server_address
   DB_NAME=your_database_name
   DB_USER=your_username
   DB_PASS=your_password
   ```
5. Start the FastAPI server:
   ```bash
   uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
   ```
   *The API will be available at `http://localhost:8000`*
   *Interactive API documentation (Swagger UI) is available at `http://localhost:8000/docs`*

### 2. Frontend Setup (React/Vite)

1. Open a new terminal window and navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```
2. Install the Node dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   *The application will be available at `http://localhost:5173`*

---

## 🔒 Security Notes
- **Never commit the `.env` file.** It contains sensitive database credentials. Ensure `.env` is listed in your `.gitignore`.
- **CORS Configuration:** In `api/main.py`, CORS is currently set to `allow_origins=["*"]` for ease of development. Before deploying to production, this must be updated to only allow requests from your specific frontend domain.


