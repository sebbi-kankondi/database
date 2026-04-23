# Transport Fleet Database Setup Guide

This repository contains a ready-to-run starter implementation for the Molenzicht CC transport fleet system.

## 1. Create the target folder
Use the exact folder requested:

```powershell
mkdir "C:\Users\Sebbi Kankondi\Documents\property\transport_fleet\database"
cd "C:\Users\Sebbi Kankondi\Documents\property\transport_fleet\database"
```

Copy this `transport_fleet_database` folder into that directory.

## 2. Backend setup (Windows)
```powershell
cd transport_fleet_database\backend
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass #bypass PowerShell security policy 
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set your MySQL credentials.

## 3. Create MySQL database
```sql
CREATE DATABASE transport_fleet CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Then run SQL files in order:
1. `sql/001_create_tables.sql`
2. `sql/002_views_and_indexes.sql`

## 4. Run the API
```powershell
cd transport_fleet_database\backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

Health check:
- `GET http://127.0.0.1:8000/health`

## 5. Upload workflows

### Transaction history
- Endpoint: `POST /api/upload/transaction-history`
- File should include `raw_data` sheet.

### Trip reports
- Endpoint: `POST /api/upload/trip-report`
- Must contain `Trips(Detail)` sheet.
- Files with `trip_report` in filename are parsed and renamed to `*_used.xls(x)` after success.

### Image/screenshot
- Endpoint: `POST /api/upload/image`
- OCR extracts text for mapping and review.

## 6. Dashboard endpoints
- `GET /api/dashboard/summary`
- `GET /api/dashboard/daily`
- `GET /api/dashboard/audit/uploads`

## 7. Autonomous jobs included
- Process `trip_report` files every `PROCESS_INTERVAL_MINUTES`.
- Delete files containing `used` older than 48 hours every `CLEANUP_INTERVAL_MINUTES`.

## 8. Important balancing rules (implemented)
- Revenue: `cash + card + bonus + driver_pay_week`
- Expenses: `petrol + airtime + car_wash + yango_fees + book`
- `not_accounted = total_revenue - total_expenses`
- `total_distance` is tracked operationally and not cash flow.

## 9. API quick test with curl
```bash
curl -X GET http://127.0.0.1:8000/health
```

