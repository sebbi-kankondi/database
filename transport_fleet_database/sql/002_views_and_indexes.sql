CREATE INDEX idx_transactions_date ON transactions (transaction_date);
CREATE INDEX idx_transactions_driver ON transactions (driver_name);
CREATE INDEX idx_audit_processed_at ON upload_audit (processed_at);

CREATE OR REPLACE VIEW v_dashboard_summary AS
SELECT
  COALESCE(SUM(cash + card + bonus + driver_pay_week), 0) AS total_revenue,
  COALESCE(SUM(petrol + airtime + car_wash + yango_fees + book), 0) AS total_expenses,
  COALESCE(SUM(cash + card + bonus + driver_pay_week), 0)
    - COALESCE(SUM(petrol + airtime + car_wash + yango_fees + book), 0) AS not_accounted,
  COALESCE(SUM(total_distance), 0) AS total_distance
FROM transactions;
