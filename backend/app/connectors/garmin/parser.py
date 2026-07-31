"""
Garmin Data Parsers
-------------------
Provides two ingestion paths:
  1. FIT file parser  – reads binary .fit files from Garmin devices via python-fitparse
  2. JSON parser      – reads Garmin Connect JSON export files (Activities, Sleep, Stress, Body Battery)

Both paths map data into the normalised ImmuCore schema.
"""

import json
from datetime import datetime
from typing import Optional

from backend.app.core.models import (Activity, BodyMetric, HrvReadings,
                                     SessionLocal, SleepSession)


# ---------------------------------------------------------------------------
# FIT File Parser (python-fitparse)
# ---------------------------------------------------------------------------
def parse_fit_file(fit_path: str, db_session=None) -> dict:
    """
    Parse a Garmin .fit file and insert activities into the database.

    Returns a dict of counts: {activities, sleep_sessions, hrv_readings, body_metrics}
    """
    try:
        from fitparse import FitFile
    except ImportError:
        raise ImportError("python-fitparse is required: pip install fitparse")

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
        fitfile = FitFile(fit_path)

        for record in fitfile.get_messages("session"):
            fields = {f.name: f.value for f in record.fields}

            sport = fields.get("sport", "unknown")
            total_elapsed = fields.get("total_elapsed_time")  # in seconds
            duration_min = float(total_elapsed) / 60.0 if total_elapsed else 0.0

            db_session.add(
                Activity(
                    source="Garmin FIT",
                    activity_type=str(sport),
                    duration=duration_min,
                )
            )
            counts["activities"] += 1

            # Extract HRV if available
            avg_hr = fields.get("avg_heart_rate")
            if avg_hr:
                timestamp = fields.get("start_time", datetime.now())
                db_session.add(
                    BodyMetric(
                        source="Garmin FIT",
                        resting_hr=float(avg_hr),
                    )
                )
                counts["body_metrics"] += 1

        db_session.commit()
    except Exception:
        db_session.rollback()
        raise
    finally:
        if own_session:
            db_session.close()

    return counts


# ---------------------------------------------------------------------------
# Garmin Connect JSON Parser
# ---------------------------------------------------------------------------
def _parse_garmin_date(date_str: Optional[str]) -> Optional[datetime]:
    """Parse Garmin Connect date strings (ISO-ish formats)."""
    if not date_str:
        return None
    for fmt in ("%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(
                date_str[:19], fmt[:19] if len(date_str) < 23 else fmt
            )
        except ValueError:
            continue
    return None


def parse_garmin_json(json_path: str, db_session=None) -> dict:
    """
    Parse a Garmin Connect JSON export and insert data into the database.

    Expected top-level keys (all optional):
      - "activities": list of activity objects
      - "sleep": list of sleep objects
      - "stress": list of stress data points
      - "bodyBattery": list of body-battery readings

    Returns a dict of counts.
    """
    with open(json_path, "r") as f:
        data = json.load(f)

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
        # --- Activities ---
        for act in data.get("activities", []):
            activity_type = act.get("activityType", act.get("sportType", "unknown"))
            if isinstance(activity_type, dict):
                activity_type = activity_type.get("typeKey", "unknown")
            duration_sec = act.get("duration", act.get("elapsedDuration", 0))
            duration_min = float(duration_sec) / 60.0 if duration_sec else 0.0

            db_session.add(
                Activity(
                    source="Garmin Connect",
                    activity_type=str(activity_type),
                    duration=duration_min,
                )
            )
            counts["activities"] += 1

        # --- Sleep ---
        for sleep in data.get("sleep", []):
            start = _parse_garmin_date(sleep.get("startGMT", sleep.get("calendarDate")))
            end = _parse_garmin_date(sleep.get("endGMT"))
            duration_sec = sleep.get("sleepTimeSeconds", 0)
            duration_hrs = float(duration_sec) / 3600.0 if duration_sec else 0.0

            if start:
                db_session.add(
                    SleepSession(
                        source="Garmin Connect",
                        start_time=start,
                        end_time=end or start,
                        sleep_duration=duration_hrs,
                    )
                )
                counts["sleep_sessions"] += 1

        # --- Stress ---
        for stress in data.get("stress", []):
            ts = _parse_garmin_date(
                stress.get("timestampGMT", stress.get("calendarDate"))
            )
            stress_val = stress.get("stressLevel", stress.get("overallStressLevel"))
            if ts and stress_val is not None:
                # Store stress as an HRV-adjacent reading
                db_session.add(
                    HrvReadings(
                        source="Garmin Connect",
                        time_stamps=ts,
                        beat_intervals=float(stress_val),  # stress level 0-100
                    )
                )
                counts["hrv_readings"] += 1

        # --- Body Battery ---
        for bb in data.get("bodyBattery", []):
            ts = _parse_garmin_date(bb.get("timestampGMT", bb.get("calendarDate")))
            charged = bb.get("chargedValue", bb.get("bodyBatteryLevel"))
            if ts and charged is not None:
                db_session.add(
                    BodyMetric(
                        source="Garmin Connect",
                        vo2max=float(charged),  # body battery stored in vo2max slot
                    )
                )
                counts["body_metrics"] += 1

        db_session.commit()
    except Exception:
        db_session.rollback()
        raise
    finally:
        if own_session:
            db_session.close()

    return counts
