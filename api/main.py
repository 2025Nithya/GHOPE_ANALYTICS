import logging
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv
from typing import Optional
from datetime import datetime
import urllib

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try loading from current dir and parent dir
load_dotenv()
load_dotenv(dotenv_path="../.env")

app = FastAPI(title="GHOPE Dashboard")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database Connection
db_server = os.getenv("DB_SERVER", "win2022ggvm5.centralindia.cloudapp.azure.com,1401")
database = os.getenv("DB_NAME", "DEVGHOPE_BACKUP")
username = os.getenv("DB_USER", "sa")
password = os.getenv("DB_PASS", "Irpr2n.123!")

logger.info(f"Connecting to Server: {db_server}, Database: {database}, User: {username}")

# Use the connection string format from inspect_db.py which we know works
connection_url = (
    f"mssql+pyodbc://{username}:{password}@{db_server}/{database}"
    "?driver=ODBC+Driver+17+for+SQL+Server&Encrypt=yes&TrustServerCertificate=yes"
)
engine = create_engine(connection_url, pool_pre_ping=True)

@app.get("/api/dashboard/summary")
def get_summary(camp_id: Optional[str] = None):
    try:
        summary_query = text("""
            DECLARE @CID VARCHAR(36) = :camp_id;
            SELECT 
                (SELECT COUNT(*) FROM Clinical.Patient WHERE IsDeleted=0 AND (@CID IS NULL OR CAST(CampId AS VARCHAR(36)) = @CID)) as total_patients,
                (SELECT COUNT(*) FROM Clinical.Encounter WHERE IsDeleted=0 AND (@CID IS NULL OR CAST(CampId AS VARCHAR(36)) = @CID)) as total_encounters,
                (SELECT COUNT(*) FROM Camp.HealthCamp WHERE IsDeleted=0) as total_camps,
                (SELECT COUNT(*) FROM Clinical.Observation o JOIN Clinical.Encounter e ON o.EncounterId = e.Id WHERE o.IsDeleted=0 AND (@CID IS NULL OR CAST(e.CampId AS VARCHAR(36)) = @CID)) as total_observations,
                (SELECT COUNT(*) FROM Clinical.Diagnosis d JOIN Clinical.Encounter e ON d.EncounterId = e.Id WHERE d.IsDeleted=0 AND CAST(d.SeverityId AS VARCHAR(36)) = '675CF493-B192-4698-A0E5-87B5-7B9FDD68B9E6' AND (@CID IS NULL OR CAST(e.CampId AS VARCHAR(36)) = @CID)) as critical_cases,
                (SELECT AVG(TRY_CAST(ValueNumeric AS FLOAT)) FROM Clinical.Observation o JOIN Clinical.Encounter e ON o.EncounterId = e.Id WHERE o.IsDeleted=0 AND CAST(o.ObservationTypeId AS VARCHAR(36)) = '62A12B6B-21C2-45EB-A233-A471F3DBF90C' AND (@CID IS NULL OR CAST(e.CampId AS VARCHAR(36)) = @CID)) as avg_spo2,
                (SELECT AVG(TRY_CAST(ValueNumeric AS FLOAT)) FROM Clinical.Observation o JOIN Clinical.Encounter e ON o.EncounterId = e.Id WHERE o.IsDeleted=0 AND CAST(o.ObservationTypeId AS VARCHAR(36)) = '61958474-41F1-4B16-B710-3071ACDB4E5F' AND (@CID IS NULL OR CAST(e.CampId AS VARCHAR(36)) = @CID)) as avg_temp,
                (SELECT COUNT(*) FROM Clinical.Patient WHERE IsDeleted=0 AND CreatedOnUtc >= DATEADD(day, -7, GETUTCDATE()) AND (@CID IS NULL OR CAST(CampId AS VARCHAR(36)) = @CID)) as recent_registrations,
                (SELECT COUNT(*) FROM Clinical.Diagnosis d JOIN Clinical.Encounter e ON d.EncounterId = e.Id WHERE d.IsDeleted=0 AND (@CID IS NULL OR CAST(e.CampId AS VARCHAR(36)) = @CID)) as total_diagnoses,
                (SELECT SUM(QuantityAvailable) FROM Pharmacy.MedicineStock) as total_stock
        """)
        
        with engine.connect() as conn:
            row = conn.execute(summary_query, {"camp_id": camp_id}).mappings().first()
            
        return {
            "total_patients": row['total_patients'] or 0,
            "total_encounters": row['total_encounters'] or 0,
            "total_diagnoses": row['total_diagnoses'] or 0, 
            "total_camps": row['total_camps'] or 0,
            "critical_cases": row['critical_cases'] or 0,
            "total_observations": row['total_observations'] or 0,
            "recent_registrations": row['recent_registrations'] or 0,
            "avg_spo2": str(round(row['avg_spo2'], 1)) if row['avg_spo2'] else "0",
            "avg_temp": str(round(row['avg_temp'], 1)) if row['avg_temp'] else "0",
            "total_stock": int(row['total_stock']) if row['total_stock'] else 0
        }
    except Exception as e:
        logger.error(f"Summary Error: {e}")
        raise HTTPException(status_code=500, detail="Database Error")

@app.get("/api/dashboard/patients")
def get_patients(page: int = 1, search: Optional[str] = None, camp_id: Optional[str] = None, diagnosis: Optional[str] = None):
    try:
        limit = 20
        offset = (page - 1) * limit
        
        q = """
            SELECT 
                p.Id, p.FirstName, p.LastName, p.PatientCode, p.Age, p.Phone, 
                c.CampName, ri.Description as Gender 
            FROM Clinical.Patient p 
            LEFT JOIN Camp.HealthCamp c ON p.CampId = c.Id 
            LEFT JOIN Utility.ReferenceItem ri ON p.GenderId = ri.Id 
            WHERE p.IsDeleted=0
        """
        
        params = {}
        if camp_id and camp_id.strip():
            q += " AND CAST(p.CampId AS VARCHAR(36)) = :camp_id"
            params["camp_id"] = camp_id
        
        if search and search.strip():
            q += " AND (p.FirstName LIKE :s OR p.LastName LIKE :s OR p.PatientCode LIKE :s OR p.Phone LIKE :s)"
            params["s"] = f"%{search}%"

        if diagnosis and diagnosis.strip():
            q += " AND p.Id IN (SELECT PatientId FROM Clinical.Encounter WHERE Id IN (SELECT EncounterId FROM Clinical.Diagnosis WHERE Diagnosis = :diag))"
            params["diag"] = diagnosis
        
        count_q = "SELECT COUNT(*) FROM Clinical.Patient WHERE IsDeleted=0"
        if camp_id and camp_id.strip():
            count_q += " AND CAST(CampId AS VARCHAR(36)) = :camp_id"
        if search and search.strip():
            count_q += " AND (FirstName LIKE :s OR LastName LIKE :s OR PatientCode LIKE :s OR Phone LIKE :s)"
        if diagnosis and diagnosis.strip():
            count_q += " AND Id IN (SELECT PatientId FROM Clinical.Encounter WHERE Id IN (SELECT EncounterId FROM Clinical.Diagnosis WHERE Diagnosis = :diag))"
        
        q += f" ORDER BY p.CreatedOnUtc DESC OFFSET {offset} ROWS FETCH NEXT {limit} ROWS ONLY"
        
        with engine.connect() as conn:
            results = conn.execute(text(q), params).mappings().all()
            total = conn.execute(text(count_q), params).scalar()
            
        return {"data": [dict(row) for row in results], "total": total or 0}
    except Exception as e:
        logger.error(f"Patients Error: {e}")
        return {"data": [], "total": 0}

@app.get("/api/dashboard/camps")
def get_camps():
    try:
        query = text("""
            SELECT 
                c.Id, c.CampName, c.StartDate, c.EndDate,
                (SELECT COUNT(*) FROM Clinical.Patient p WHERE p.CampId = c.Id AND p.IsDeleted=0) as PatientCount
            FROM Camp.HealthCamp c 
            WHERE c.IsDeleted=0 
            ORDER BY c.StartDate DESC
        """)
        with engine.connect() as conn:
            df = pd.read_sql(query, conn)
        return df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Camps Error: {e}")
        return []

@app.get("/api/dashboard/age-distribution")
def get_age(camp_id: Optional[str] = None):
    try:
        query = text("""
            SELECT 
                CASE 
                    WHEN Age < 18 THEN '0-17'
                    WHEN Age BETWEEN 18 AND 35 THEN '18-35'
                    WHEN Age BETWEEN 36 AND 50 THEN '36-50'
                    WHEN Age BETWEEN 51 AND 65 THEN '51-65'
                    ELSE '65+'
                END as AgeGroup,
                COUNT(*) as Count
            FROM Clinical.Patient
            WHERE IsDeleted = 0 AND (:camp_id IS NULL OR CAST(CampId AS VARCHAR(36)) = :camp_id)
            GROUP BY 
                CASE 
                    WHEN Age < 18 THEN '0-17'
                    WHEN Age BETWEEN 18 AND 35 THEN '18-35'
                    WHEN Age BETWEEN 36 AND 50 THEN '36-50'
                    WHEN Age BETWEEN 51 AND 65 THEN '51-65'
                    ELSE '65+'
                END
        """)
        with engine.connect() as conn:
            df = pd.read_sql(query, conn, params={"camp_id": camp_id})
        return df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Age Error: {e}")
        return []

@app.get("/api/dashboard/gender-distribution")
def get_gender(camp_id: Optional[str] = None):
    try:
        query = text("""
            SELECT ISNULL(ri.Description, 'Unknown') as Gender, COUNT(*) as Count
            FROM Clinical.Patient p
            LEFT JOIN Utility.ReferenceItem ri ON p.GenderId = ri.Id
            WHERE p.IsDeleted = 0 AND (:camp_id IS NULL OR CAST(p.CampId AS VARCHAR(36)) = :camp_id)
            GROUP BY ri.Description
        """)
        with engine.connect() as conn:
            df = pd.read_sql(query, conn, params={"camp_id": camp_id})
        return df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Gender Error: {e}")
        return []

@app.get("/api/dashboard/blood-group-distribution")
def get_blood_group(camp_id: Optional[str] = None):
    try:
        query = text("""
            SELECT ri.Description as BloodGroup, COUNT(*) as Count
            FROM Clinical.Patient p
            LEFT JOIN Utility.ReferenceItem ri ON p.BloodGroupId = ri.Id
            WHERE p.IsDeleted = 0 AND (:camp_id IS NULL OR CAST(p.CampId AS VARCHAR(36)) = :camp_id)
            GROUP BY ri.Description
        """)
        with engine.connect() as conn:
            df = pd.read_sql(query, conn, params={"camp_id": camp_id})
        return df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Blood Group Error: {e}")
        return []

@app.get("/api/dashboard/patient-trends")
def get_trends(camp_id: Optional[str] = None):
    try:
        query = text("""
            SELECT CAST(CreatedOnUtc AS DATE) as Date, COUNT(*) as PatientCount
            FROM Clinical.Patient
            WHERE IsDeleted = 0 AND (:camp_id IS NULL OR CAST(CampId AS VARCHAR(36)) = :camp_id)
            GROUP BY CAST(CreatedOnUtc AS DATE)
            ORDER BY Date ASC
        """)
        with engine.connect() as conn:
            df = pd.read_sql(query, conn, params={"camp_id": camp_id})
            df['Date'] = df['Date'].astype(str)
        return df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Trends Error: {e}")
        return []

@app.get("/api/dashboard/top-diagnoses")
def get_diag(camp_id: Optional[str] = None):
    try:
        query = text("""
            SELECT TOP 15 Diagnosis, COUNT(*) as Count
            FROM Clinical.Diagnosis d
            JOIN Clinical.Encounter e ON d.EncounterId = e.Id
            WHERE d.IsDeleted = 0 AND e.IsDeleted = 0 AND (:camp_id IS NULL OR CAST(e.CampId AS VARCHAR(36)) = :camp_id)
            GROUP BY Diagnosis
            ORDER BY Count DESC
        """)
        with engine.connect() as conn:
            df = pd.read_sql(query, conn, params={"camp_id": camp_id})
        return df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Diag Error: {e}")
        return []

@app.get("/api/dashboard/patient-details/{patient_id}")
def get_patient_details(patient_id: str):
    try:
        info_query = text("""
            SELECT 
                p.FirstName, p.LastName, p.Age, p.PatientCode, p.Phone, p.Address,
                p.CreatedOnUtc as RegistrationDate,
                ri_g.Description as Gender,
                ri_b.Description as BloodGroup,
                ri_t.Description as PatientType
            FROM Clinical.Patient p
            LEFT JOIN Utility.ReferenceItem ri_g ON p.GenderId = ri_g.Id
            LEFT JOIN Utility.ReferenceItem ri_b ON p.BloodGroupId = ri_b.Id
            LEFT JOIN Utility.ReferenceItem ri_t ON p.PatientTypeId = ri_t.Id
            WHERE p.Id = :p_id AND p.IsDeleted = 0
        """)
        
        with engine.connect() as conn:
            info_row = conn.execute(info_query, {"p_id": patient_id}).mappings().first()
        
        if not info_row:
            raise HTTPException(status_code=404, detail="Patient not found")

        def get_df(q, p):
            with engine.connect() as conn:
                return pd.read_sql(text(q), conn, params=p)

        p = {"p_id": patient_id}

        # visit history
        enc_query = """
            SELECT Id, EncounterDateUtc, ChiefComplaint
            FROM Clinical.Encounter
            WHERE PatientId = :p_id AND IsDeleted = 0
            ORDER BY EncounterDateUtc DESC
        """

        vitals_query = """
            SELECT e.EncounterDateUtc, o.ValueNumeric, ot.Description as ObservationType
            FROM Clinical.Encounter e
            JOIN Clinical.Observation o ON e.Id = o.EncounterId
            LEFT JOIN Utility.ReferenceItem ot ON o.ObservationTypeId = ot.Id
            WHERE e.PatientId = :p_id AND o.IsDeleted = 0
            ORDER BY e.EncounterDateUtc DESC
        """
        
        meds_query = """
            SELECT m.MedicineName, mr.Dosage, mr.Frequency, mr.DurationDays, mr.AuthoredOn
            FROM Clinical.MedicationRequest mr
            JOIN Pharmacy.Medicine m ON mr.MedicationCodeId = m.Id
            JOIN Clinical.Encounter e ON mr.EncounterId = e.Id
            WHERE e.PatientId = :p_id AND mr.IsDeleted = 0
            ORDER BY mr.AuthoredOn DESC
        """

        referrals_query = """
            SELECT r.Reason, r.ReferredTo, ri.Description as ReferralType, e.EncounterDateUtc
            FROM Clinical.Referral r
            JOIN Clinical.Encounter e ON r.EncounterId = e.Id
            LEFT JOIN Utility.ReferenceItem ri ON r.ReferralTypeId = ri.Id
            WHERE e.PatientId = :p_id AND r.IsDeleted = 0
            ORDER BY e.EncounterDateUtc DESC
        """

        diag_query = """
            SELECT d.Diagnosis, d.CreatedOnUtc, d.Notes
            FROM Clinical.Diagnosis d
            JOIN Clinical.Encounter e ON d.EncounterId = e.Id
            WHERE e.PatientId = :p_id AND d.IsDeleted = 0
            ORDER BY d.CreatedOnUtc DESC
        """

        eye_query = """
            SELECT AssessmentDate, RE_BCVA, LE_BCVA, RE_Lens, LE_Lens, RE_Fundus, LE_Fundus, Diagnosis, Advice, Remarks, SpectacleIssued
            FROM Clinical.EyeAssessment
            WHERE PatientId = :p_id AND IsDeleted = 0
            ORDER BY AssessmentDate DESC
        """

        spec_query = """
            SELECT RightSphere, RightCylinder, RightAxis, LeftSphere, LeftCylinder, LeftAxis, AddPower, Remarks, CreatedOnUtc
            FROM Clinical.SpectaclePrescription
            WHERE PatientId = :p_id AND IsDeleted = 0
            ORDER BY CreatedOnUtc DESC
        """

        proc_query = """
            SELECT pt.Description as ProcedureType, st.Description as Status, ep.Notes, ep.CreatedOnUtc
            FROM Clinical.EyeProcedure ep
            LEFT JOIN Utility.ReferenceItem pt ON ep.ProcedureTypeId = pt.Id
            LEFT JOIN Utility.ReferenceItem st ON ep.SurgeryStatusId = st.Id
            WHERE ep.PatientId = :p_id AND ep.IsDeleted = 0
            ORDER BY ep.CreatedOnUtc DESC
        """
        
        return {
            "info": {
                "name": f"{info_row['FirstName']} {info_row['LastName']}",
                "age": int(info_row['Age']) if info_row['Age'] else 0,
                "gender": info_row['Gender'] or "Unknown",
                "bloodGroup": info_row['BloodGroup'] or "Not Recorded",
                "code": info_row['PatientCode'],
                "phone": info_row['Phone'],
                "address": info_row['Address'],
                "registrationDate": str(info_row['RegistrationDate']),
                "type": info_row['PatientType']
            },
            "encounters": get_df(enc_query, p).to_dict(orient="records"),
            "vitals": get_df(vitals_query, p).to_dict(orient="records"),
            "medications": get_df(meds_query, p).to_dict(orient="records"),
            "referrals": get_df(referrals_query, p).to_dict(orient="records"),
            "diagnoses": get_df(diag_query, p).to_dict(orient="records"),
            "eyeAssessments": get_df(eye_query, p).to_dict(orient="records"),
            "spectacles": get_df(spec_query, p).to_dict(orient="records"),
            "eyeProcedures": get_df(proc_query, p).to_dict(orient="records")
        }
    except Exception as e:
        logger.error(f"Patient Details Error: {e}")
        raise HTTPException(status_code=500, detail="Database Error")

@app.get("/admin/stats")
def get_admin_stats():
    return {"status": "ok", "message": "Admin stats active"}

@app.get("/attendance")
def get_attendance(q: str = "", start: str = "", end: str = ""):
    return {"status": "ok", "data": []}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
