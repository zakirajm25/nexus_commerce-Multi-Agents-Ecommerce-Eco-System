# Nexus-Commerce Quick Start Script
# Run with: powershell -ExecutionPolicy Bypass -File .\start.ps1

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  Nexus-Commerce Quick Start" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check Docker
Write-Host "[1/6] Checking prerequisites..." -ForegroundColor Yellow
if (!(Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Docker not found. Please install Docker Desktop." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host "  Docker found" -ForegroundColor Green

# Start services
Write-Host ""
Write-Host "[2/6] Starting infrastructure services..." -ForegroundColor Yellow
docker-compose up -d
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Docker Compose failed. Is Docker Desktop running?" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "[3/6] Waiting for services to be healthy (60 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 60

# Check service health
Write-Host ""
Write-Host "[4/6] Checking service health..." -ForegroundColor Yellow
$services = @("nexus-clickhouse", "nexus-redpanda", "nexus-qdrant", "nexus-temporal", "nexus-ollama")
foreach ($service in $services) {
    $running = docker ps --filter "name=$service" --format "{{.Names}}" 2>$null
    if ($running) {
        Write-Host "  OK: $service" -ForegroundColor Green
    }
    else {
        Write-Host "  WARN: $service not running" -ForegroundColor Yellow
    }
}

# Pull LLM model
Write-Host ""
Write-Host "[5/6] Checking LLM model..." -ForegroundColor Yellow
$models = docker exec nexus-ollama ollama list 2>$null
if ($models -match "llama3.2") {
    Write-Host "  Llama 3.2 model already downloaded" -ForegroundColor Green
}
else {
    Write-Host "  Downloading Llama 3.2 model (this may take 5-10 minutes)..." -ForegroundColor Yellow
    docker exec nexus-ollama ollama pull llama3.2:3b
}

# Initialize database
Write-Host ""
Write-Host "[6/6] Initializing database..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Create schemas - Using Windows path separators
Write-Host "  Creating schemas..." -ForegroundColor Gray
$schemasPath = Join-Path $PSScriptRoot "src\analytics\schemas.sql"
if (Test-Path $schemasPath) {
    Get-Content $schemasPath | docker exec -i nexus-clickhouse clickhouse-client --password=nexus2026 --multiquery 2>$null
    Write-Host "  Schemas created" -ForegroundColor Green
}
else {
    Write-Host "  ERROR: schemas.sql not found at $schemasPath" -ForegroundColor Red
}

# Load seed data
Write-Host "  Loading seed data..." -ForegroundColor Gray
$seedPath = Join-Path $PSScriptRoot "src\analytics\seed_data.sql"
if (Test-Path $seedPath) {
    Get-Content $seedPath | docker exec -i nexus-clickhouse clickhouse-client --password=nexus2026 --multiquery 2>$null
    Write-Host "  Seed data loaded" -ForegroundColor Green
}
else {
    Write-Host "  ERROR: seed_data.sql not found at $seedPath" -ForegroundColor Red
}

# Verify database
Write-Host "  Verifying database..." -ForegroundColor Gray
$count = docker exec nexus-clickhouse clickhouse-client --password=nexus2026 --query "SELECT count() FROM products" 2>$null
if ($count -gt 0) {
    Write-Host "  Database OK: $count products found" -ForegroundColor Green
}
else {
    Write-Host "  WARN: Database may not be initialized properly" -ForegroundColor Yellow
}

# Summary
Write-Host ""
Write-Host "======================================" -ForegroundColor Green
Write-Host "  Setup Complete!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""
Write-Host "NEXT STEPS:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Start MCP Server (in this terminal):" -ForegroundColor White
Write-Host "   .\venv\Scripts\activate" -ForegroundColor Gray
Write-Host "   python src\mcp\commerce_server.py" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Start Frontend (in a NEW terminal):" -ForegroundColor White
Write-Host "   cd src\frontend" -ForegroundColor Gray
Write-Host "   npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Open browser:" -ForegroundColor White
Write-Host "   http://localhost:3000" -ForegroundColor Cyan
Write-Host ""
Write-Host "SERVICE URLs:" -ForegroundColor Yellow
Write-Host "   Frontend:   http://localhost:3000" -ForegroundColor Gray
Write-Host "   MCP Server: http://localhost:8000" -ForegroundColor Gray
Write-Host "   ClickHouse: http://localhost:8123/play" -ForegroundColor Gray
Write-Host "   Temporal:   http://localhost:8080" -ForegroundColor Gray
Write-Host ""
Read-Host "Press Enter to continue"
