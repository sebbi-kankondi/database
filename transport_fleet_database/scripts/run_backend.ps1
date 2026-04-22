param(
    [string]$ProjectRoot = "C:\Users\Sebbi Kankondi\Documents\property\transport_fleet\database\transport_fleet_database"
)

Set-Location "$ProjectRoot\backend"
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
