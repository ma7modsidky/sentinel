import os
from sqlalchemy import create_engine, Column, Integer, String, JSON, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime

# Database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@postgres:5432/sentinel_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class EventLog(Base):
    __tablename__ = "event_logs"
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String)
    source_service = Column(String)
    payload = Column(JSON)
    timestamp = Column(DateTime, default=datetime.datetime.now(datetime.UTC))

class SecurityAlert(Base):
    __tablename__ = "security_alerts"
    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(String)
    description = Column(String)
    metadata_json = Column(JSON)
    created_at = Column(DateTime, default=datetime.datetime.now(datetime.UTC))

# Create tables
Base.metadata.create_all(bind=engine)