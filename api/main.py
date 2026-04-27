"""
Main API Router for GHOPE Analytics Dashboard.

This file serves as the entry point for all frontend requests. It defines the RESTful 
endpoints (URLs) that the React frontend or other clients can call to retrieve data.
It relies on `services.py` for actual data fetching, keeping this file clean and focused 
only on web request/response handling and error management.
"""
import logging
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from . import services

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="GHOPE Dashboard")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/dashboard/summary")
def get_summary(camp_id: Optional[str] = None):
    try:
        return services.fetch_summary(camp_id)
    except Exception as e:
        logger.error(f"Summary Error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.get("/api/dashboard/patients")
def get_patients(
    page: int = 1, 
    search: Optional[str] = None, 
    camp_id: Optional[str] = None, 
    diagnosis: Optional[str] = None
):
    try:
        return services.fetch_patients(page, search, camp_id, diagnosis)
    except Exception as e:
        logger.error(f"Patients Error: {e}")
        return {"data": [], "total": 0}

@app.get("/api/dashboard/camps")
def get_camps():
    try:
        return services.fetch_camps()
    except Exception as e:
        logger.error(f"Camps Error: {e}")
        return []

@app.get("/api/dashboard/age-distribution")
def get_age(camp_id: Optional[str] = None):
    try:
        return services.fetch_age_distribution(camp_id)
    except Exception as e:
        logger.error(f"Age Error: {e}")
        return []

@app.get("/api/dashboard/gender-distribution")
def get_gender(camp_id: Optional[str] = None):
    try:
        return services.fetch_gender_distribution(camp_id)
    except Exception as e:
        logger.error(f"Gender Error: {e}")
        return []

@app.get("/api/dashboard/blood-group-distribution")
def get_blood_group(camp_id: Optional[str] = None):
    try:
        return services.fetch_blood_group_distribution(camp_id)
    except Exception as e:
        logger.error(f"Blood Group Error: {e}")
        return []

@app.get("/api/dashboard/patient-trends")
def get_trends(camp_id: Optional[str] = None):
    try:
        return services.fetch_patient_trends(camp_id)
    except Exception as e:
        logger.error(f"Trends Error: {e}")
        return []

@app.get("/api/dashboard/top-diagnoses")
def get_diag(camp_id: Optional[str] = None):
    try:
        return services.fetch_top_diagnoses(camp_id)
    except Exception as e:
        logger.error(f"Diag Error: {e}")
        return []

@app.get("/api/dashboard/patient-details/{patient_id}")
def get_patient_details(patient_id: str):
    try:
        details = services.fetch_patient_details(patient_id)
        if not details:
            raise HTTPException(status_code=404, detail="Patient not found")
        return details
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Patient Details Error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.get("/admin/stats")
def get_admin_stats():
    return {"status": "ok", "message": "Admin stats active"}

@app.get("/attendance")
def get_attendance(q: str = "", start: str = "", end: str = ""):
    return {"status": "ok", "data": []}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
