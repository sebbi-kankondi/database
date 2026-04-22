from datetime import date
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.models import Transaction, UploadAudit
from app.db.schemas import DashboardSummary
from app.db.session import get_db
from app.services.balancing import calculate_totals

router = APIRouter(prefix='/api/dashboard', tags=['dashboard'])


@router.get('/summary', response_model=DashboardSummary)
def dashboard_summary(from_date: Optional[date] = None, to_date: Optional[date] = None, driver: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Transaction)
    if from_date:
        q = q.filter(Transaction.transaction_date >= from_date)
    if to_date:
        q = q.filter(Transaction.transaction_date <= to_date)
    if driver:
        q = q.filter(Transaction.driver_name == driver)

    totals = {
        'cash': Decimal('0'),
        'card': Decimal('0'),
        'bonus': Decimal('0'),
        'driver_pay_week': Decimal('0'),
        'petrol': Decimal('0'),
        'airtime': Decimal('0'),
        'car_wash': Decimal('0'),
        'yango_fees': Decimal('0'),
        'book': Decimal('0'),
    }
    distance = Decimal('0')

    for row in q.all():
        for key in totals:
            totals[key] += Decimal(str(getattr(row, key) or 0))
        distance += Decimal(str(row.total_distance or 0))

    calc = calculate_totals(totals)
    return DashboardSummary(**calc, total_distance=distance)


@router.get('/daily')
def dashboard_daily(db: Session = Depends(get_db)):
    rows = (
        db.query(
            Transaction.transaction_date.label('day'),
            func.sum(Transaction.cash + Transaction.card + Transaction.bonus + Transaction.driver_pay_week).label('total_revenue'),
            func.sum(Transaction.petrol + Transaction.airtime + Transaction.car_wash + Transaction.yango_fees + Transaction.book).label('total_expenses'),
            func.sum(Transaction.total_distance).label('total_distance'),
        )
        .group_by(Transaction.transaction_date)
        .order_by(Transaction.transaction_date.asc())
        .all()
    )

    return [
        {
            'day': r.day,
            'total_revenue': str(r.total_revenue or 0),
            'total_expenses': str(r.total_expenses or 0),
            'not_accounted': str((r.total_revenue or 0) - (r.total_expenses or 0)),
            'total_distance': str(r.total_distance or 0),
        }
        for r in rows
    ]


@router.get('/audit/uploads')
def upload_audit(db: Session = Depends(get_db)):
    rows = db.query(UploadAudit).order_by(UploadAudit.processed_at.desc()).limit(200).all()
    return [
        {
            'file_name': r.file_name,
            'file_type': r.file_type,
            'status': r.status,
            'message': r.message,
            'processed_at': r.processed_at,
        }
        for r in rows
    ]
