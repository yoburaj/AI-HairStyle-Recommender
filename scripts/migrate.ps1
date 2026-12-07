param(
    [switch]$Seed
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path ".env")) {
    Write-Error ".env file not found. Copy .env.example to .env and configure DATABASE_URL first."
}

$envLine = Get-Content ".env" | Where-Object { $_ -match "^DATABASE_URL=" } | Select-Object -First 1
if (-not $envLine) {
    Write-Error "DATABASE_URL not found in .env."
}

$rawUrl = ($envLine -replace "^DATABASE_URL=", "").Trim().Trim('"')
# Parse postgresql+psycopg://user:pass@host:port/dbname
if ($rawUrl -notmatch "^postgresql(?:\+[^:]+)?://([^:]+):(.+)@([^:/]+):?(\d+)?/([^?]+)") {
    Write-Error "Unsupported DATABASE_URL format in .env: $rawUrl"
}

$dbUser = [uri]::UnescapeDataString($Matches[1])
$dbPass = [uri]::UnescapeDataString($Matches[2])
$dbHost = $Matches[3]
$dbPort = if ($Matches[4]) { $Matches[4] } else { "5432" }
$dbName = $Matches[5]

$psqlExe = Get-Command psql -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source
if (-not $psqlExe -and (Test-Path "C:\Program Files\PostgreSQL\17\bin\psql.exe")) {
    $psqlExe = "C:\Program Files\PostgreSQL\17\bin\psql.exe"
}
if (-not $psqlExe) {
    Write-Error "psql.exe not found. Add PostgreSQL bin directory to PATH."
}

$env:PGPASSWORD = $dbPass

# Create database if it does not exist
$exists = & $psqlExe -h $dbHost -p $dbPort -U $dbUser -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname = '$dbName';"
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to connect to PostgreSQL at ${dbHost}:${dbPort} as user '$dbUser'. Check DATABASE_URL in .env."
}

if ($exists.Trim() -ne "1") {
    Write-Host "Creating database '$dbName'..."
    & $psqlExe -h $dbHost -p $dbPort -U $dbUser -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE $dbName;"
}

Write-Host "Applying schema migration sql/01_schema.sql..."
& $psqlExe -h $dbHost -p $dbPort -U $dbUser -d $dbName -v ON_ERROR_STOP=1 -f "sql/01_schema.sql"

if ($Seed) {
    Write-Host "Applying sample seed data sql/02_seed_data.sql..."
    & $psqlExe -h $dbHost -p $dbPort -U $dbUser -d $dbName -v ON_ERROR_STOP=1 -f "sql/02_seed_data.sql"
}

Write-Host "Migration complete on database '$dbName'."
