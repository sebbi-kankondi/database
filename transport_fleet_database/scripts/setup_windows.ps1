param(
    [string]$ProjectRoot = "C:\Users\Sebbi Kankondi\Documents\property\transport_fleet\database\transport_fleet_database"
)

Write-Host "Setting up backend in $ProjectRoot" -ForegroundColor Cyan

Set-Location "$ProjectRoot\backend"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

if (!(Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "Created .env from template. Update DB credentials before running API." -ForegroundColor Yellow
}

Write-Host "Setup complete. Run: uvicorn app.main:app --reload --port 8000" -ForegroundColor Green
