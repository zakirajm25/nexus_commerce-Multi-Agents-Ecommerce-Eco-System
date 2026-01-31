#!/bin/bash

echo "🚀 Initializing Nexus-Commerce Database..."

# Wait for ClickHouse to be ready
echo "⏳ Waiting for ClickHouse..."
sleep 10

# Execute schema creation
echo "📊 Creating schemas..."
docker exec nexus-clickhouse clickhouse-client --password=nexus2026 --multiquery < src/analytics/schemas.sql

# Load seed data
echo "🌱 Loading seed data..."
docker exec nexus-clickhouse clickhouse-client --password=nexus2026 --multiquery < src/analytics/seed_data.sql

echo "✅ Database initialization complete!"
