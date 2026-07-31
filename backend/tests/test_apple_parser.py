"""
ImmuCore Apple Parser Tests
---------------------------
Tests for the Apple Health XML parser.
"""

import os
import tempfile
from datetime import datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.connectors.apple.parser import (_parse_apple_date,
                                                 parse_apple_health_xml)
from backend.app.core.models import (Activity, Base, BodyMetric, HrvReadings,
                                     SleepSession)


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


def _write_xml(content: str) -> str:
    """Write XML content to a temp file and return the path."""
    fd, path = tempfile.mkstemp(suffix=".xml")
    with os.fdopen(fd, "w") as f:
        f.write(content)
    return path


SAMPLE_XML = """\
<?xml version="1.0" encoding="UTF-8"?>
<HealthData locale="en_US">
    <Record type="HKQuantityTypeIdentifierStepCount"
            sourceName="Apple Watch" unit="count"
            startDate="2023-10-01 08:00:00 -0400"
            endDate="2023-10-01 08:10:00 -0400"
            value="500"/>

    <Record type="HKQuantityTypeIdentifierHeartRateVariabilitySDNN"
            sourceName="Apple Watch" unit="ms"
            startDate="2023-10-01 22:00:00 -0400"
            endDate="2023-10-01 22:00:05 -0400"
            value="42.5"/>

    <Record type="HKQuantityTypeIdentifierRestingHeartRate"
            sourceName="Apple Watch" unit="count/min"
            startDate="2023-10-01 06:00:00 -0400"
            endDate="2023-10-01 06:00:00 -0400"
            value="62"/>

    <Record type="HKQuantityTypeIdentifierVO2Max"
            sourceName="Apple Watch" unit="mL/min·kg"
            startDate="2023-10-01 07:30:00 -0400"
            endDate="2023-10-01 07:30:00 -0400"
            value="48.3"/>

    <Record type="HKCategoryTypeIdentifierSleepAnalysis"
            sourceName="Apple Watch"
            startDate="2023-10-01 23:00:00 -0400"
            endDate="2023-10-02 06:30:00 -0400"
            value="1"/>

    <Workout workoutActivityType="HKWorkoutActivityTypeRunning"
             duration="30.5" durationUnit="min"
             sourceName="Apple Watch"
             startDate="2023-10-02 07:00:00 -0400"
             endDate="2023-10-02 07:30:30 -0400"/>
</HealthData>
"""


# --- Test 13: Parse apple date format ---
def test_parse_apple_date():
    dt = _parse_apple_date("2023-10-01 08:00:00 -0400")
    assert dt == datetime(2023, 10, 1, 8, 0, 0)


# --- Test 14: Parse apple date returns None for bad input ---
def test_parse_apple_date_none():
    assert _parse_apple_date(None) is None
    assert _parse_apple_date("") is None


# --- Test 15: Steps are ingested as Activities ---
def test_parse_steps(db_session):
    xml_path = _write_xml(SAMPLE_XML)
    counts = parse_apple_health_xml(xml_path, db_session)
    # 1 step record + 1 workout = 2 activities
    assert counts["activities"] == 2
    activities = db_session.query(Activity).all()
    assert any(a.activity_type == "walking" for a in activities)


# --- Test 16: HRV SDNN is ingested ---
def test_parse_hrv(db_session):
    xml_path = _write_xml(SAMPLE_XML)
    counts = parse_apple_health_xml(xml_path, db_session)
    assert counts["hrv_readings"] == 1
    hrv = db_session.query(HrvReadings).first()
    assert hrv.beat_intervals == 42.5


# --- Test 17: Sleep analysis is ingested ---
def test_parse_sleep(db_session):
    xml_path = _write_xml(SAMPLE_XML)
    counts = parse_apple_health_xml(xml_path, db_session)
    assert counts["sleep_sessions"] == 1
    ss = db_session.query(SleepSession).first()
    assert ss.sleep_duration == pytest.approx(7.5, abs=0.01)


# --- Test 18: Body metrics (resting HR + VO2Max) are ingested ---
def test_parse_body_metrics(db_session):
    xml_path = _write_xml(SAMPLE_XML)
    counts = parse_apple_health_xml(xml_path, db_session)
    assert counts["body_metrics"] == 2  # resting HR + VO2Max
    metrics = db_session.query(BodyMetric).all()
    assert any(m.resting_hr == 62.0 for m in metrics)
    assert any(m.vo2max == pytest.approx(48.3) for m in metrics)
