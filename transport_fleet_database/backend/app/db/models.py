from sqlalchemy import (
    Column,
    Date,
    DateTime,
    Integer,
    Numeric,
    String,
    Text,
    Time,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Transaction(Base):
    __tablename__ = 'transactions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    transaction_date = Column(Date, nullable=True)
    driver_name = Column(String(120), nullable=True)

    cash = Column(Numeric(12, 2), default=0)
    card = Column(Numeric(12, 2), default=0)
    bonus = Column(Numeric(12, 2), default=0)
    driver_pay_week = Column(Numeric(12, 2), default=0)

    petrol = Column(Numeric(12, 2), default=0)
    airtime = Column(Numeric(12, 2), default=0)
    car_wash = Column(Numeric(12, 2), default=0)
    yango_fees = Column(Numeric(12, 2), default=0)
    book = Column(Numeric(12, 2), default=0)

    total_distance = Column(Numeric(10, 2), default=0)
    travel_time = Column(String(20), nullable=True)
    max_speed_kmh = Column(Numeric(6, 2), nullable=True)
    start_time = Column(Time, nullable=True)
    end_time = Column(Time, nullable=True)

    source_file = Column(String(255), nullable=True)
    source_row_num = Column(Integer, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class TripDailyMetric(Base):
    __tablename__ = 'trip_daily_metrics'
    __table_args__ = (
        UniqueConstraint('trip_date', 'driver_name', 'source_file', name='uq_trip_date_driver_file'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    trip_date = Column(Date, nullable=False)
    driver_name = Column(String(120), nullable=True)
    total_distance = Column(Numeric(10, 2), default=0)
    travel_time = Column(String(20), nullable=True)
    max_speed_kmh = Column(Numeric(6, 2), nullable=True)
    start_time = Column(Time, nullable=True)
    end_time = Column(Time, nullable=True)
    source_file = Column(String(255), nullable=False)
    processed_at = Column(DateTime, server_default=func.now())


class UploadAudit(Base):
    __tablename__ = 'upload_audit'

    id = Column(Integer, primary_key=True, autoincrement=True)
    file_name = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)
    status = Column(String(30), nullable=False)
    message = Column(Text, nullable=True)
    processed_at = Column(DateTime, server_default=func.now())
