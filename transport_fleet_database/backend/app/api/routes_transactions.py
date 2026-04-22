from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.models import Transaction
from app.db.schemas import ManualTransactionCreate
from app.db.session import get_db

router = APIRouter(prefix='/api/transactions', tags=['transactions'])


@router.post('/manual')
def create_manual_transaction(payload: ManualTransactionCreate, db: Session = Depends(get_db)):
    tx = Transaction(**payload.model_dump())
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return {'id': tx.id, 'status': 'created'}
