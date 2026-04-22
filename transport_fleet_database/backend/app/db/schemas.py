from datetime import date, time
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel


class ManualTransactionCreate(BaseModel):
    transaction_date: Optional[date] = None
    driver_name: Optional[str] = None

    cash: Decimal = Decimal('0')
    card: Decimal = Decimal('0')
    bonus: Decimal = Decimal('0')
    driver_pay_week: Decimal = Decimal('0')

    petrol: Decimal = Decimal('0')
    airtime: Decimal = Decimal('0')
    car_wash: Decimal = Decimal('0')
    yango_fees: Decimal = Decimal('0')
    book: Decimal = Decimal('0')

    total_distance: Decimal = Decimal('0')
    travel_time: Optional[str] = None
    max_speed_kmh: Optional[Decimal] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None


class DashboardSummary(BaseModel):
    total_revenue: Decimal
    total_expenses: Decimal
    not_accounted: Decimal
    total_distance: Decimal
