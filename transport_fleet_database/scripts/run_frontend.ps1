param(
    [string]$ProjectRoot = "C:\Users\Sebbi Kankondi\Documents\property\transport_fleet\database\transport_fleet_database"
)

Set-Location "$ProjectRoot\frontend"
python -m http.server 5500
