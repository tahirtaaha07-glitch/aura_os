from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# IMPORTANT: Ensure '+pg8000' is in the URL. 
# Replace YOUR_PASSWORD with the actual password from Neon.
SQLALCHEMY_DATABASE_URL = "postgresql+pg8000://neondb_owner:YOUR_PASSWORD@ep-sweet-grass-anod1s2a-pooler.us-east-1.aws.neon.tech/neondb?sslmode=require"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()