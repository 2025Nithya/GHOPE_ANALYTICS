from sqlalchemy import create_engine

server = "win2022ggvm5.centralindia.cloudapp.azure.com,1401"
database = "DEVGHOPE_BACKUP"
username = "sa"
password = "Irpr2n.123!"

engine = create_engine(
    f"mssql+pyodbc://{username}:{password}@{server}/{database}"
    "?driver=ODBC+Driver+17+for+SQL+Server&Encrypt=yes&TrustServerCertificate=yes"
)

def get_engine():
    return engine