from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import UploadAudit
from app.db.session import get_db
from app.services.ocr_ingestion import extract_text_from_image, parse_ocr_text
from app.services.transaction_importer import import_transaction_history
from app.services.trip_report_importer import process_trip_report

router = APIRouter(prefix='/api/upload', tags=['ingest'])


def _save_upload(file: UploadFile, subdir: str) -> Path:
    target_dir = settings.incoming_folder / subdir
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / file.filename
    target.write_bytes(file.file.read())
    return target


@router.post('/transaction-history')
def upload_transaction_history(file: UploadFile = File(...), db: Session = Depends(get_db)):
    path = _save_upload(file, 'transaction')
    inserted = import_transaction_history(db, path)
    return {'status': 'ok', 'inserted': inserted, 'file': path.name}


@router.post('/trip-report')
def upload_trip_report(file: UploadFile = File(...), db: Session = Depends(get_db)):
    path = _save_upload(file, 'trip_reports')
    inserted = process_trip_report(db, path)
    return {'status': 'ok', 'inserted': inserted, 'file': path.name}


@router.post('/image')
def upload_image(file: UploadFile = File(...), db: Session = Depends(get_db)):
    path = _save_upload(file, 'images')
    text = extract_text_from_image(path)
    parsed = parse_ocr_text(text)
    db.add(UploadAudit(file_name=path.name, file_type='image', status='success', message='OCR extracted'))
    db.commit()
    return {'status': 'ok', 'file': path.name, 'preview': parsed}
