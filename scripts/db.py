import os
from sqlalchemy import create_engine

def get_engine():
    user = os.getenv("POSTGRES_USER", "stockuser")
    password = os.getenv("POSTGRES_PASSWORD", "stockpass")
    db = os.getenv("POSTGRES_DB", "stockdb")
    host = os.getenv("POSTGRES_HOST", "postgres")  # 'postgres' = service name inside docker network
    port = os.getenv("POSTGRES_PORT", "5432")
    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    return create_engine(url)