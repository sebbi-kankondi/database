# Molenzicht CC Transport Fleet System — Codebase Creation Instructions

## 1) Target Folder and Goal
Create the project in:

`C:\Users\Sebbi Kankondi\Documents\property\transport_fleet\database`

The system must:
- Store transaction and trip data in MySQL.
- Accept manual entry, Excel upload, and image/screenshot upload.
- Extract trip metrics automatically from `*trip_report*.xls` files.
- Produce an interactive dashboard similar to the `summaries` sheet of `transaction_history.xlsx` (excluding forbidden fields).
- Mark processed trip files with `used` in the filename.
- Delete files containing `used` after 48 hours.

---

## 2) Recommended Technology Stack
- **Backend API:** Python 3.11 + FastAPI
- **Database:** MySQL 8+
- **Data processing:** pandas, openpyxl, xlrd, python-dateutil
- **OCR/image extraction:** Tesseract (`pytesseract`) + OpenCV (`opencv-python`) + optional EasyOCR
- **Task scheduling/autonomous jobs:** APScheduler (or Celery + Redis if scaling)
- **Dashboard and responsive UI:** React + TypeScript + Material UI + Recharts (responsive for laptop/mobile browsers)
- **Mobile compatibility:** Use responsive web UI (PWA style) so Android + iOS + Windows laptop all work without separate codebases

---

## 3) Project Structure to Create
```text
transport_fleet_database/
  backend/
    app/
      main.py
      core/config.py
      db/session.py
      db/models.py
      db/schemas.py
      services/
        transaction_importer.py
        trip_report_importer.py
        ocr_ingestion.py
        balancing.py
      api/
        routes_ingest.py
        routes_dashboard.py
        routes_transactions.py
      jobs/
        scheduler.py
        cleanup_used_files.py
      utils/
        excel_utils.py
        time_utils.py
    requirements.txt
    .env.example
  frontend/
    src/
      pages/
      components/
      services/api.ts
    package.json
  storage/
    incoming/
      transaction/
      trip_reports/
      images/
    processed/
    archive/
  sql/
    001_create_tables.sql
    002_views_and_indexes.sql
  docker-compose.yml
  README.md
```

---

## 4) MySQL Database Design

### 4.1 Base Rule for `raw_data`
When importing `transaction_history.xlsx`:
1. Read headers from sheet **`raw_data`**.
2. Normalize each header to snake_case.
3. Create matching table columns automatically if missing.
4. Insert row values with type inference (date, time, decimal, int, text).

### 4.2 Required Additional Columns
Add these columns to the transaction/fact table even if not in `raw_data`:
- `travel_time` (TIME or VARCHAR(20) depending on source format)
- `max_speed_kmh` (DECIMAL(6,2))
- `start_time` (TIME)
- `end_time` (TIME)
- `driver_name` (VARCHAR(120))
- `total_distance` (DECIMAL(10,2))

### 4.3 Suggested Core Tables

```sql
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

CREATE TABLE IF NOT EXISTS trip_daily_metrics (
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
```

---

## 5) Financial Balancing Logic (Mandatory)

### 5.1 Revenue and Expense Definitions
- **Revenue columns:** `cash`, `card`, `bonus`, `driver_pay_week`
- **Expense columns:** `petrol`, `airtime`, `car_wash`, `yango_fees`, `book`

### 5.2 Calculated Fields
Implement in backend service and SQL view:
- `total_revenue = cash + card + bonus + driver_pay_week`
- `total_expenses = petrol + airtime + car_wash + yango_fees + book`
- `not_accounted = total_revenue - total_expenses`
  - Can be positive or negative.
- `total_distance` is operational only and must not be treated as cash flow.

### 5.3 Dashboard Exclusions
Do **not** include:
- `debit`
- `credit`
- `operating_income`
- `driver_pay_proj`
- `net_income`
- `maintenance`

---

## 6) Trip Report (`*trip_report*.xls`) Autonomous Extraction

### 6.1 Watch Folder
Watch and process files in:
- `C:\Users\Sebbi Kankondi\Documents\property\transport_fleet\database`
or project-local storage path mirrored to the same folder.

### 6.2 File Selection Rule
Process only files where filename contains `trip_report` and does **not** contain `used`.

### 6.3 Sheet and Field Extraction
From `Trips(Detail)` sheet:
- Extract **driver name**.
- Aggregate per day:
  - `Total Mileage(km)` → `total_distance`
  - `Travel time`
  - `Max. speed(km/h)`
  - `Start time` (only record times **after 05:00**)
  - `End time` (only record times **before 03:00**)

### 6.4 Time Filtering Rules
- For start time, keep candidate only if `time > 05:00:00`.
- For end time, keep candidate only if `time < 03:00:00`.
- If no value meets criteria, store `NULL`.

### 6.5 Post-Processing Rule
After successful import:
- Rename file by appending `_used` before extension.
  - Example: `mth_trip_report2025-09-08.xls` → `mth_trip_report2025-09-08_used.xls`

---

## 7) Automatic Deletion of `used` Files After 48 Hours
Create scheduled script `cleanup_used_files.py`:
1. Scan the database folder.
2. Find filenames containing `used`.
3. If file last-modified age > 48 hours, delete it.
4. Log deletion in `upload_audit`.

Pseudo-logic:
```python
now = datetime.now()
for file in folder:
    if "used" in file.name.lower():
        age = now - datetime.fromtimestamp(file.stat().st_mtime)
        if age.total_seconds() > 48 * 3600:
            file.unlink()
```
Run every hour with APScheduler.

---

## 8) UI Requirements (Laptop + Mobile)

### 8.1 Required Screens
1. **Login / Access control** (optional at MVP, recommended)
2. **Manual entry form** for transactions
3. **Excel upload page** (`transaction_history`, trip reports)
4. **Image/screenshot upload page**
5. **Dashboard page** with filters (date range, driver)

### 8.2 Upload Flow
- User uploads Excel/image file.
- Backend stores file in `storage/incoming/...`.
- Background task parses/extracts data.
- On success: write to DB + update dashboard + audit log.
- On failure: save error in audit log.

### 8.3 OCR Flow for Screenshots/Pictures
- Preprocess image (grayscale, denoise, threshold).
- OCR text extraction.
- Parse with regex/keyword mapping to expected fields.
- Show preview for user validation before final save.

---

## 9) API Endpoints (Minimum)
- `POST /api/upload/transaction-history`
- `POST /api/upload/trip-report`
- `POST /api/upload/image`
- `POST /api/transactions/manual`
- `GET /api/dashboard/summary?from=YYYY-MM-DD&to=YYYY-MM-DD&driver=...`
- `GET /api/dashboard/daily`
- `GET /api/audit/uploads`

---

## 10) Dashboard Metrics
Display:
- Total revenue
- Total expenses
- Not accounted (positive/negative)
- Total distance
- Travel time totals/averages
- Max speed trend
- Start/end time compliance indicators
- Driver-level and date-level breakdowns

Charts:
- Revenue vs expenses (bar)
- Not accounted over time (line)
- Distance by day/driver (bar)
- Speed distribution (histogram)

---

## 11) Scheduler Jobs
Configure in backend startup:
1. `process_trip_reports_job` every 10 minutes.
2. `cleanup_used_files_job` every 60 minutes.
3. Optional: `recompute_dashboard_aggregates_job` nightly.

Ensure idempotency:
- Skip already imported source files using `upload_audit` + unique constraints.

---

## 12) Setup Commands (Windows PowerShell)
```powershell
cd "C:\Users\Sebbi Kankondi\Documents\property\transport_fleet\database"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt

# create MySQL DB manually then set .env
# MYSQL_HOST=localhost
# MYSQL_PORT=3306
# MYSQL_DB=transport_fleet
# MYSQL_USER=...
# MYSQL_PASSWORD=...

uvicorn backend.app.main:app --reload --port 8000
```

Frontend:
```powershell
cd frontend
npm install
npm run dev
```

---

## 13) Data Quality and Validation Rules
- Reject rows with no date and no monetary/distance values.
- Convert currency fields to decimal and default missing to `0`.
- Parse kilometers as decimal.
- Normalize driver names (trim + title case).
- Keep original source filename and row number for traceability.

---

## 14) Security and Reliability
- File type whitelist (`.xlsx`, `.xls`, `.png`, `.jpg`, `.jpeg`, `.pdf`).
- Max upload size guard.
- Sanitize filenames.
- Use DB transactions during import.
- Write detailed logs for parse errors and skipped rows.

---

## 15) MVP Delivery Checklist
- [ ] MySQL tables created and migration scripts applied.
- [ ] Raw data import from `transaction_history.xlsx` works.
- [ ] Added columns: travel_time, max_speed_kmh, start_time, end_time.
- [ ] Trip report auto-processing from `Trips(Detail)` works.
- [ ] Driver name extraction works.
- [ ] Files renamed with `used` after successful processing.
- [ ] Cleanup of `used` files after 48h works.
- [ ] Manual + Excel + image upload UI works on mobile/laptop.
- [ ] Dashboard excludes forbidden summary columns.
- [ ] Revenue/expense balancing and not_accounted are correct.


---

## 16) Implemented Starter Scripts in This Repository
The following starter implementation is now generated under `transport_fleet_database/`:

- Backend API and jobs: `transport_fleet_database/backend/app/...`
- SQL migrations: `transport_fleet_database/sql/001_create_tables.sql`, `transport_fleet_database/sql/002_views_and_indexes.sql`
- Windows setup scripts: `transport_fleet_database/scripts/setup_windows.ps1`, `transport_fleet_database/scripts/run_backend.ps1`
- Step-by-step setup guide: `transport_fleet_database/README.md`

Use these files directly in the target directory:
`C:\Users\Sebbi Kankondi\Documents\property\transport_fleet\database`
