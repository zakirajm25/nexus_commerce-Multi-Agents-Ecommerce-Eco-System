# Nexus-Commerce Quick Start Guide

## 🚀 Start in 5 Minutes

### Prerequisites
- ✅ Docker Desktop running
- ✅ Python 3.10 or 3.11 installed
- ✅ Node.js 18+ installed
- ✅ Dependencies installed (`pip install -r requirements.txt`)

---

## Step-by-Step Startup

### 1️⃣ Start Docker Services

```powershell
docker-compose up -d
```

**Wait 60 seconds** for services to be healthy.

---

### 2️⃣ Pull LLM Model

```powershell
docker exec nexus-ollama ollama pull llama3.2:3b
```

**Wait 2-5 minutes** for download (only needed first time).

---

### 3️⃣ Initialize Database

```powershell
# Create schemas
Get-Content "src\analytics\schemas.sql" | docker exec -i nexus-clickhouse clickhouse-client --password=nexus2026 --multiquery

# Load sample data
Get-Content "src\analytics\seed_data.sql" | docker exec -i nexus-clickhouse clickhouse-client --password=nexus2026 --multiquery
```

**Verify:**
```powershell
docker exec nexus-clickhouse clickhouse-client --password=nexus2026 --query "SELECT count() FROM products"
# Should show: 10
```

---

### 4️⃣ Start MCP Server (Terminal 1)

```powershell
.\venv\Scripts\activate
python src\mcp\commerce_server.py
```

**Keep running!** You should see:
```
🚀 Nexus-Commerce MCP Server starting...
📡 Available at: http://localhost:8000
🔧 Registered 7 tools
```

---

### 5️⃣ Start Frontend (Terminal 2 - NEW WINDOW)

```powershell
cd src\frontend
npm install  # First time only
npm run dev
```

**Keep running!** You should see:
```
▲ Next.js 14.x.x
- Local: http://localhost:3000
```

---

### 6️⃣ Open Your Browser

Visit: **http://localhost:3000**

🎉 **You're now running Nexus-Commerce!**

---

## 🎮 Quick Demo

1. Click on **"Industrial Servo Motor X500"**
2. Watch UI adapt to "researcher" archetype
3. See AI agent negotiate a personalized price
4. View the reasoning behind the offer

---

## 📊 Service URLs

| Service | URL |
|---------|-----|
| Storefront | http://localhost:3000 |
| MCP API | http://localhost:8000/tools |
| ClickHouse | http://localhost:8123/play |
| Temporal | http://localhost:8080 |
| Redpanda | http://localhost:8081 |

---

## 🧪 Test Analytics

Visit: http://localhost:8123/play

Run this query:
```sql
SELECT archetype, COUNT(*) as sessions, AVG(intent_score) as avg_intent
FROM user_intent_summaries
GROUP BY archetype;
```

---

## 🛑 Shutdown

```powershell
# Stop frontend (Ctrl+C in Terminal 2)
# Stop MCP server (Ctrl+C in Terminal 1)
# Stop Docker
docker-compose down
```

---

## ⚡ Even Faster: Automated Script

Instead of steps 1-3, just run:

```powershell
.\start.ps1
```

This automates Docker, LLM, and database setup!

---

## ❗ Troubleshooting

### Docker services not starting?
```powershell
docker-compose down
docker-compose up -d
# Wait 90 seconds
docker-compose ps  # Check status
```

### MCP server errors?
```powershell
# Verify ClickHouse is running
docker exec nexus-clickhouse clickhouse-client --password=nexus2026 --query "SELECT 1"
```

### Frontend build errors?
```powershell
cd src\frontend
rm -rf node_modules .next
npm install
npm run dev
```

### Port already in use?
```powershell
# Check what's using port 8000
netstat -ano | findstr :8000
# Kill the process or change the port in commerce_server.py
```

---

## 📚 More Documentation

- **Full Setup:** See `README.md`
- **Demo Scenarios:** See `walkthrough.md`
- **Features:** See `DELIVERY_SUMMARY.md`
- **Troubleshooting:** See `ERROR_CHECK.md`

---

## 🆘 Need Help?

1. Check `README.md` for detailed instructions
2. Review `ERROR_CHECK.md` for common issues
3. Check Docker logs: `docker-compose logs -f`
4. Verify services: `docker-compose ps`

---

**🎯 That's it! You're ready to demo autonomous commerce!**

*Last updated: January 17, 2026*
