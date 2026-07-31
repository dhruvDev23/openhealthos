"""
ImmuCore Database Models
------------------------
Defines the SQLAlchemy database schema and session management for ImmuCore,
including models for Activity, SleepSession, HrvReadings, NutritionLog, and BodyMetric.
"""

from datetime import datetime
from pathlib import Path

from sqlalchemy import Column, DateTime, Float, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Creates the base class
Base = declarative_base()


# Activity class
class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source = Column(String, nullable=False)
    activity_type = Column(String, nullable=False)
    duration = Column(Float, nullable=False)  # duration in minutes


# Sleep Session class
class SleepSession(Base):
    __tablename__ = "sleep_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source = Column(String, nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    sleep_duration = Column(Float, nullable=False)  # duration in hours


# HRV Readings class
class HrvReadings(Base):
    __tablename__ = "hrv_readings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source = Column(String, nullable=False)
    time_stamps = Column(DateTime, nullable=False)
    beat_intervals = Column(Float, nullable=False)  # SDNN in ms


# Nutrition Log class
class NutritionLog(Base):
    __tablename__ = "nutrition_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source = Column(String, nullable=False)
    food_item = Column(String, nullable=False)
    protein_in_grams = Column(Float, nullable=False)
    carbs_in_grams = Column(Float, nullable=False)
    fat_in_grams = Column(Float, nullable=False)
    calories = Column(Float, nullable=False)


# Body Composition
class BodyMetric(Base):
    __tablename__ = "body_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source = Column(String, nullable=False)
    bodyweight_in_kg = Column(Float, nullable=True)
    height_in_cm = Column(Float, nullable=True)
    resting_hr = Column(Float, nullable=True)
    vo2max = Column(Float, nullable=True)


# ---------------------------------------------------------------------------
# Database engine & session factory
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "immucore.db"

engine = create_engine(
    f"sqlite:///{DB_PATH}",
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """FastAPI dependency – yields a SQLAlchemy session and closes it after."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables if they don't exist yet."""
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print(f"Schema successfully defined and {DB_PATH} generated")
