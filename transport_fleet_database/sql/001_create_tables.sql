USE transport_fleet;

CREATE TABLE IF NOT EXISTS transactions (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  transaction_date DATE NULL,
  driver_name VARCHAR(120) NULL,
  cash DECIMAL(12,2) DEFAULT 0,
  card DECIMAL(12,2) DEFAULT 0,
  bonus DECIMAL(12,2) DEFAULT 0,
  driver_pay_week DECIMAL(12,2) DEFAULT 0,
  petrol DECIMAL(12,2) DEFAULT 0,
  airtime DECIMAL(12,2) DEFAULT 0,
  car_wash DECIMAL(12,2) DEFAULT 0,
  yango_fees DECIMAL(12,2) DEFAULT 0,
  book DECIMAL(12,2) DEFAULT 0,
  total_distance DECIMAL(10,2) DEFAULT 0,
  travel_time VARCHAR(20) NULL,
  max_speed_kmh DECIMAL(6,2) NULL,
  start_time TIME NULL,
  end_time TIME NULL,
  source_file VARCHAR(255) NULL,
  source_row_num INT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS trip_metrics (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  trip_date DATE NOT NULL,
  driver_name VARCHAR(120) NULL,
  total_distance DECIMAL(10,2) DEFAULT 0,
  travel_time VARCHAR(20) NULL,
  max_speed_kmh DECIMAL(6,2) NULL,
  start_time TIME NULL,
  end_time TIME NULL,
  source_file VARCHAR(255) NOT NULL,
  processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_trip_date_driver_file (trip_date, driver_name, source_file)
);

CREATE TABLE IF NOT EXISTS upload_audit (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  file_name VARCHAR(255) NOT NULL,
  file_type VARCHAR(50) NOT NULL,
  status VARCHAR(30) NOT NULL,
  message TEXT NULL,
  processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
