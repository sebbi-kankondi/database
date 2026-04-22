from pathlib import Path

from sqlalchemy.orm import Session

from app.db.models import Transaction, UploadAudit
from app.utils.excel_utils import load_excel


FIELD_MAP = {
    'date': 'transaction_date',
    'driver': 'driver_name',
    'cash': 'cash',
    'card': 'card',
    'bonus': 'bonus',
    'driver_pay/week': 'driver_pay_week',
    'driver_pay_week': 'driver_pay_week',
    'petrol': 'petrol',
    'airtime': 'airtime',
    'car wash': 'car_wash',
    'car_wash': 'car_wash',
    'yango fees': 'yango_fees',
    'yango_fees': 'yango_fees',
    'book': 'book',
    'total_distance': 'total_distance',
}


def _normalized(name: str) -> str:
    return str(name).strip().lower().replace('_', ' ')


def import_transaction_history(db: Session, file_path: Path) -> int:
    df = load_excel(file_path, sheet_name='raw_data')
    inserted = 0

    for idx, row in df.iterrows():
        payload = {
            'source_file': file_path.name,
            'source_row_num': int(idx) + 2,
        }

        for col in df.columns:
            mapped = FIELD_MAP.get(_normalized(col))
            if mapped:
                payload[mapped] = row.get(col)

        tx = Transaction(**payload)
        db.add(tx)
        inserted += 1

    db.add(UploadAudit(file_name=file_path.name, file_type='transaction_history', status='success', message=f'Inserted {inserted} rows'))
    db.commit()
    return inserted
