"""
ImmuCore Models Tests
---------------------
Tests for the SQLAlchemy models and database setup.
"""

from datetime import datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.core.models import (Activity, Base, BodyMetric, HrvReadings,
                                     NutritionLog, SleepSession)


@pytest.fixture
def db_session():
    """Create an in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


# --- Test 6: Activity model round-trip ---
def test_activity_create(db_session):
    act = Activity(source="test", activity_type="running", duration=30.5)
    db_session.add(act)
    db_session.commit()
    result = db_session.query(Activity).first()
    assert result.source == "test"
    assert result.activity_type == "running"
    assert result.duration == 30.5


# --- Test 7: SleepSession model round-trip ---
def test_sleep_session_create(db_session):
    now = datetime.now()
    ss = SleepSession(source="test", start_time=now, end_time=now, sleep_duration=7.5)
    db_session.add(ss)
    db_session.commit()
    result = db_session.query(SleepSession).first()
    assert result.sleep_duration == 7.5


# --- Test 8: HrvReadings model round-trip ---
def test_hrv_readings_create(db_session):
    now = datetime.now()
    hrv = HrvReadings(source="test", time_stamps=now, beat_intervals=42.5)
    db_session.add(hrv)
    db_session.commit()
    result = db_session.query(HrvReadings).first()
    assert result.beat_intervals == 42.5


# --- Test 9: NutritionLog model round-trip ---
def test_nutrition_log_create(db_session):
    nl = NutritionLog(
        source="test",
        food_item="chicken breast",
        protein_in_grams=31.0,
        carbs_in_grams=0.0,
        fat_in_grams=3.6,
        calories=165.0,
    )
    db_session.add(nl)
    db_session.commit()
    result = db_session.query(NutritionLog).first()
    assert result.food_item == "chicken breast"
    assert result.calories == 165.0


# --- Test 10: BodyMetric model round-trip ---
def test_body_metric_create(db_session):
    bm = BodyMetric(
        source="test",
        bodyweight_in_kg=75.0,
        height_in_cm=178.0,
        resting_hr=62.0,
        vo2max=45.0,
    )
    db_session.add(bm)
    db_session.commit()
    result = db_session.query(BodyMetric).first()
    assert result.bodyweight_in_kg == 75.0
    assert result.vo2max == 45.0


# --- Test 11: BodyMetric nullable fields ---
def test_body_metric_nullable(db_session):
    bm = BodyMetric(source="test")
    db_session.add(bm)
    db_session.commit()
    result = db_session.query(BodyMetric).first()
    assert result.bodyweight_in_kg is None
    assert result.resting_hr is None


# --- Test 12: Multiple activities can be inserted ---
def test_multiple_activities(db_session):
    for i in range(5):
        db_session.add(
            Activity(source="test", activity_type=f"type_{i}", duration=float(i))
        )
    db_session.commit()
    count = db_session.query(Activity).count()
    assert count == 5
