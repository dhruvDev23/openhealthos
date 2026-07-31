"""
Apple Health XML Parser
-----------------------
Parses Apple Health Export.zip (containing export.xml) and maps records
to the normalised ImmuCore schema:
  - HKWorkout          → Activity
  - HKCategoryType (SleepAnalysis) → SleepSession
  - HKQuantityType (HRV SDNN)      → HrvReadings
  - HKQuantityType (RestingHR, VO2Max) → BodyMetric
  - HKQuantityType (StepCount)     → Activity (walking)
"""

import os
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime
from typing import Optional

from backend.app.core.models import (Activity, BodyMetric, HrvReadings,
                                     SessionLocal, SleepSession, init_db)


def _parse_apple_date(date_str: Optional[str]) -> Optional[datetime]:
    """Parse Apple Health date format '2023-10-01 08:00:00 -0400'."""
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


def parse_apple_health_xml(file_path: str, db_session=None) -> dict:
    """
    Parse an Apple Health export.xml and insert records into the database.

    Returns a dict of counts: {activities, sleep_sessions, hrv_readings, body_metrics}
    """
    tree = ET.parse(file_path)
    root = tree.getroot()

    own_session = db_session is None
    if own_session:
        db_session = SessionLocal()

    counts = {
        "activities": 0,
        "sleep_sessions": 0,
        "hrv_readings": 0,
        "body_metrics": 0,
    }

    try:
        # --- HKQuantityType & HKCategoryType Records ---
        for record in root.findall("Record"):
            record_type = record.get("type", "")
            source = record.get("sourceName", "Apple Health")
            value = record.get("value")
            start = _parse_apple_date(record.get("startDate"))

            if not start:
                continue

            # Steps → Activity (walking)
            if record_type == "HKQuantityTypeIdentifierStepCount" and value:
                db_session.add(
                    Activity(
                        source=source,
                        activity_type="walking",
                        duration=float(value),  # step count stored as duration proxy
                    )
                )
                counts["activities"] += 1

            # HRV SDNN → HrvReadings
            elif (
                record_type == "HKQuantityTypeIdentifierHeartRateVariabilitySDNN"
                and value
            ):
                db_session.add(
                    HrvReadings(
                        source=source,
                        time_stamps=start,
                        beat_intervals=float(value),
                    )
                )
                counts["hrv_readings"] += 1

            # Resting Heart Rate → BodyMetric
            elif record_type == "HKQuantityTypeIdentifierRestingHeartRate" and value:
                db_session.add(
                    BodyMetric(
                        source=source,
                        resting_hr=float(value),
                    )
                )
                counts["body_metrics"] += 1

            # VO2Max → BodyMetric
            elif record_type == "HKQuantityTypeIdentifierVO2Max" and value:
                db_session.add(
                    BodyMetric(
                        source=source,
                        vo2max=float(value),
                    )
                )
                counts["body_metrics"] += 1

            # Sleep Analysis → SleepSession
            elif record_type == "HKCategoryTypeIdentifierSleepAnalysis":
                end = _parse_apple_date(record.get("endDate"))
                if end:
                    duration_hrs = (end - start).total_seconds() / 3600.0
                    db_session.add(
                        SleepSession(
                            source=source,
                            start_time=start,
                            end_time=end,
                            sleep_duration=duration_hrs,
                        )
                    )
                    counts["sleep_sessions"] += 1

        # --- HKWorkout Records ---
        for workout in root.findall("Workout"):
            activity_type = workout.get("workoutActivityType", "Unknown")
            duration_val = workout.get("duration")
            source = workout.get("sourceName", "Apple Health")

            if duration_val:
                db_session.add(
                    Activity(
                        source=source,
                        activity_type=activity_type,
                        duration=float(duration_val),
                    )
                )
                counts["activities"] += 1

        db_session.commit()
    except Exception:
        db_session.rollback()
        raise
    finally:
        if own_session:
            db_session.close()

    return counts


def unzip_and_parse(zip_path: str, extract_to: str, db_session=None) -> dict:
    """Unzip an Apple Health export and parse the XML inside."""
    os.makedirs(extract_to, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extract("apple_health_export/export.xml", extract_to)

    xml_path = os.path.join(extract_to, "apple_health_export", "export.xml")
    return parse_apple_health_xml(xml_path, db_session)


if __name__ == "__main__":
    init_db()
    current_dir = os.path.dirname(os.path.abspath(__file__))

    if len(sys.argv) > 1:
        zip_file_path = sys.argv[1]
    else:
        zip_file_path = os.path.join(current_dir, "../../../test_data/export.zip")

    temp_extract_dir = os.path.join(current_dir, "../../../test_data/temp")
    result = unzip_and_parse(zip_file_path, temp_extract_dir)
    print(f"Ingestion complete: {result}")
