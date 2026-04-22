from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import settings
from app.db.session import SessionLocal
from app.jobs.cleanup_used_files import cleanup_used_files
from app.services.trip_report_importer import process_trip_reports_in_folder

scheduler = BackgroundScheduler()


def _process_trip_reports_job():
    db = SessionLocal()
    try:
        process_trip_reports_in_folder(db, settings.incoming_folder)
    finally:
        db.close()


def _cleanup_used_files_job():
    db = SessionLocal()
    try:
        cleanup_used_files(db, settings.incoming_folder, hours=48)
    finally:
        db.close()


def start_scheduler():
    scheduler.add_job(_process_trip_reports_job, 'interval', minutes=settings.process_interval_minutes, id='process_trip_reports', replace_existing=True)
    scheduler.add_job(_cleanup_used_files_job, 'interval', minutes=settings.cleanup_interval_minutes, id='cleanup_used_files', replace_existing=True)
    scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
