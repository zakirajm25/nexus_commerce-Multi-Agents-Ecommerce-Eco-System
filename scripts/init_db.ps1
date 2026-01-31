# Nexus-Commerce Database Initialization Script (PowerShell)

Write-Host "🚀 Initializing Nexus-Commerce Database..." -ForegroundColor Cyan

# Wait for ClickHouse to be ready
Write-Host "⏳ Waiting for ClickHouse..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Execute schema creation
Write-Host "📊 Creating schemas..." -ForegroundColor Green
Get-Content src\analytics\schemas.sql | docker exec -i nexus-clickhouse clickhouse-client --password=nexus2026 --multiquery

# Load seed data
Write-Host "🌱 Loading seed data..." -ForegroundColor Green
Get-Content src\analytics\seed_data.sql | docker exec -i nexus-clickhouse clickhouse-client --password=nexus2026 --multiquery

Write-Host "✅ Database initialization complete!" -ForegroundColor Green
