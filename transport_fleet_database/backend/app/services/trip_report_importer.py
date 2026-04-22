from datetime import date
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import TripDailyMetric, UploadAudit
from app.utils.excel_utils import load_excel
from app.utils.time_utils import parse_time, valid_end_time, valid_start_time


TRIP_SHEET_NAME = 'Trips(Detail)'


def process_trip_report(db: Session, file_path: Path) -> int:
    if 'trip_report' not in file_path.name.lower() or 'used' in file_path.name.lower():
        return 0

    existing = db.scalar(select(UploadAudit).where(UploadAudit.file_name == file_path.name, UploadAudit.status == 'success'))
    if existing:
        return 0

    df = load_excel(file_path, sheet_name=TRIP_SHEET_NAME)
    df.columns = [str(c).strip() for c in df.columns]

    date_col = _first_col(df, ['Date', 'Trip Date'])
    mileage_col = _first_col(df, ['Total Mileage(km)', 'Total Mileage (km)'])
    travel_col = _first_col(df, ['Travel time', 'Travel Time'])
    speed_col = _first_col(df, ['Max. speed(km/h)', 'Max speed(km/h)', 'Max. speed'])
    start_col = _first_col(df, ['Start time', 'Start Time'])
    end_col = _first_col(df, ['End time', 'End Time'])
    driver_col = _first_col(df, ['Driver', 'Driver name', 'Name'])

    if not date_col:
        raise ValueError(f'Missing required date column in {file_path.name}')

    grouped: dict[date, dict] = {}
    for _, row in df.iterrows():
        trip_date = _to_date(row.get(date_col))
        if not trip_date:
            continue

        rec = grouped.setdefault(
            trip_date,
            {
                'driver_name': str(row.get(driver_col)).strip() if driver_col and row.get(driver_col) is not None else None,
                'total_distance': 0.0,
                'travel_time': None,
                'max_speed_kmh': None,
                'start_time': None,
                'end_time': None,
            },
        )

        rec['total_distance'] += float(row.get(mileage_col) or 0) if mileage_col else 0

        if travel_col and row.get(travel_col):
            rec['travel_time'] = str(row.get(travel_col))

        if speed_col and row.get(speed_col) is not None:
            speed = float(row.get(speed_col))
            rec['max_speed_kmh'] = max(rec['max_speed_kmh'] or 0, speed)

        start_time = valid_start_time(parse_time(row.get(start_col))) if start_col else None
        if start_time and (rec['start_time'] is None or start_time < rec['start_time']):
            rec['start_time'] = start_time

        end_time = valid_end_time(parse_time(row.get(end_col))) if end_col else None
        if end_time and (rec['end_time'] is None or end_time > rec['end_time']):
            rec['end_time'] = end_time

    inserted = 0
    for trip_date, rec in grouped.items():
        metric = TripDailyMetric(
            trip_date=trip_date,
            driver_name=rec['driver_name'],
            total_distance=rec['total_distance'],
            travel_time=rec['travel_time'],
            max_speed_kmh=rec['max_speed_kmh'],
            start_time=rec['start_time'],
            end_time=rec['end_time'],
            source_file=file_path.name,
        )
        db.add(metric)
        inserted += 1

    db.add(UploadAudit(file_name=file_path.name, file_type='trip_report', status='success', message=f'Inserted {inserted} daily records'))
    db.commit()

    used_path = file_path.with_name(f"{file_path.stem}_used{file_path.suffix}")
    file_path.rename(used_path)
    return inserted


def process_trip_reports_in_folder(db: Session, folder: Path) -> int:
    total = 0
    for candidate in folder.iterdir():
        if candidate.is_file() and 'trip_report' in candidate.name.lower() and 'used' not in candidate.name.lower():
            total += process_trip_report(db, candidate)
    return total


def _first_col(df, options: list[str]):
    for o in options:
        if o in df.columns:
            return o
    return None


def _to_date(value):
    if value is None:
        return None
    if hasattr(value, 'date'):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        from dateutil.parser import parse

        return parse(str(value)).date()
    except Exception:
        return None
