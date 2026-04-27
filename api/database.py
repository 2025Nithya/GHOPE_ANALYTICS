"""
Database Connection Manager for GHOPE Analytics.

This module is responsible for establishing a secure connection to the 
Microsoft SQL Server database. It reads connection settings from environment 
variables (.env file) and provides a centralized way to acquire a database 
connection engine.
"""
import os
import logging
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try loading from current dir and parent dir
load_dotenv()
load_dotenv(dotenv_path="../.env")

# Database Connection Settings
db_server = os.getenv("DB_SERVER", "win2022ggvm5.centralindia.cloudapp.azure.com,1401")
database = os.getenv("DB_NAME", "DEVGHOPE_BACKUP")
username = os.getenv("DB_USER", "sa")
password = os.getenv("DB_PASS", "Irpr2n.123!")

logger.info(f"Connecting to Server: {db_server}, Database: {database}, User: {username}")

# Connection string for MSSQL
connection_url = (
    f"mssql+pyodbc://{username}:{password}@{db_server}/{database}"
    "?driver=ODBC+Driver+17+for+SQL+Server&Encrypt=yes&TrustServerCertificate=yes"
)

# Create Engine
engine = create_engine(connection_url, pool_pre_ping=True)

def get_db_connection():
    """Returns a new connection from the engine."""
    return engine.connect()
