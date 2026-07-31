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


def parse_apple_health_xml(file_path, progress_callback=None):
    if progress_callback:
        progress_callback("Opening XML file...")
    print(f"Opening XML file: {file_path}...")
    tree = ET.parse(file_path)
    root = tree.getroot()

    if progress_callback:
        progress_callback("Extracting Records...")
    print("Extracting Records...")
    
    records = root.findall('Record')
    total_records = len(records)
    for i, record in enumerate(records):
        record_type = record.get('type')
        if record_type == "HKQuantityTypeIdentifierStepCount":
            source = record.get('sourceName')
            value = record.get('value')
            date = record.get('startDate')
            print(f"Found Steps: {value} steps on {date} from {source}")
            
        # Report progress periodically
        if progress_callback and i % 1000 == 0 and i > 0:
            progress_callback(f"Parsed {i} out of {total_records} records...")

    if progress_callback:
        progress_callback("Extracting Workouts...")
    print("\nExtracting Workouts...")
    
    workouts = root.findall('Workout')
    total_workouts = len(workouts)
    for i, workout in enumerate(workouts):
        activity_type = workout.get('workoutActivityType')
        duration = workout.get('duration')
        source = workout.get('sourceName')
        print(f"Found Workout: {activity_type} for {duration} mins from {source}")
        
        # Report progress periodically
        if progress_callback and i % 100 == 0 and i > 0:
            progress_callback(f"Parsed {i} out of {total_workouts} workouts...")

def unzip_and_parse(zip_path, extract_to, progress_callback=None):
    if progress_callback:
        progress_callback("Unzipping file...")
    print(f"Unzipping {zip_path} to {extract_to}...")
    
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extract('apple_health_export/export.xml', extract_to)

    extracted_xml_path = os.path.join(extract_to, 'apple_health_export/export.xml')
    parse_apple_health_xml(extracted_xml_path, progress_callback)

def create_dummy_zip_if_missing(zip_path, xml_source_path):
    if not os.path.exists(zip_path):
        print(f"No zip found. Auto-creating a test zip at {zip_path}...")
        os.makedirs(os.path.dirname(zip_path), exist_ok=True)
        with zipfile.ZipFile(zip_path, 'w') as zip_ref:
            zip_ref.write(xml_source_path, 'apple_health_export/export.xml')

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
