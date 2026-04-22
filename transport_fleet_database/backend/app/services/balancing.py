from decimal import Decimal


def safe_decimal(value) -> Decimal:
    if value is None:
        return Decimal('0')
    return Decimal(str(value))


def calculate_totals(record: dict) -> dict:
    total_revenue = (
        safe_decimal(record.get('cash'))
        + safe_decimal(record.get('card'))
        + safe_decimal(record.get('bonus'))
        + safe_decimal(record.get('driver_pay_week'))
    )

    total_expenses = (
        safe_decimal(record.get('petrol'))
        + safe_decimal(record.get('airtime'))
        + safe_decimal(record.get('car_wash'))
        + safe_decimal(record.get('yango_fees'))
        + safe_decimal(record.get('book'))
    )

    return {
        'total_revenue': total_revenue,
        'total_expenses': total_expenses,
        'not_accounted': total_revenue - total_expenses,
    }
