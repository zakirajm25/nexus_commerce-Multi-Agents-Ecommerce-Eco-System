# Nexus-Commerce: Autonomous Retail Ecosystem

An AI-powered autonomous commerce platform featuring real-time behavioral analytics, intelligent price negotiation, and dynamic user interfaces.

## 🌟 Features

- **Real-Time Intent Detection**: ClickHouse-powered behavioral analytics that detect user archetypes in real-time
- **AI Negotiation Agents**: CrewAI-based agents that autonomously negotiate prices based on user intent
- **Generative UI**: Dynamic interfaces that morph based on user behavior using Server-Driven UI
- **Durable Workflows**: Temporal.io ensures agent workflows never lose state, even across restarts
- **Agent-to-Agent Commerce**: MCP-based protocols for machine-to-machine transactions

## 🏗️ Architecture

```
┌─────────────────┐
│  Next.js UI     │  ← Generative Storefront
└────────┬────────┘
         │
┌────────▼────────┐
│  LangGraph      │  ← Strategic Orchestration
└────────┬────────┘
         │
┌────────▼────────┐
│  CrewAI Agents  │  ← Tactical Execution
└────────┬────────┘
         │
┌────────▼────────┐
│  MCP Server     │  ← Tool Gateway
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼──┐  ┌──▼────┐
│Click │  │Qdrant │  ← Data Layer
│House │  │       │
└──────┘  └───────┘
```

## 📋 Prerequisites

- **Docker Desktop** (with Docker Compose)
- **Node.js** 18+ and npm
- **Python** 3.10+
- **16GB RAM minimum** (32GB recommended)
- **10GB free disk space**

## 🚀 Quick Start

### 1. Start Infrastructure

```powershell
# Start all services
docker-compose up -d

# Wait for services to be healthy (2-3 minutes)
docker-compose ps
```

### 2. Pull LLM Model

```powershell
# Pull Llama 3.2 model (3B parameters)
docker exec nexus-ollama ollama pull llama3.2:3b
```

### 3. Initialize Database

```powershell
# Run initialization script
bash scripts/init_db.sh

# Or manually:
docker exec nexus-clickhouse clickhouse-client --password=nexus2026 --multiquery < src/analytics/schemas.sql
docker exec nexus-clickhouse clickhouse-client --password=nexus2026 --multiquery < src/analytics/seed_data.sql
```

### 4. Install Python Dependencies

```powershell
# Create virtual environment
python -m venv venv
.\venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### 5. Start Backend Services

```powershell
# Terminal 1: Start MCP Server
python src/mcp/commerce_server.py

# Terminal 2: Start Temporal Worker (optional for full workflow)
python src/workflows/commerce_workflow.py worker
```

### 6. Start Frontend

```powershell
cd src/frontend
npm install
npm run dev
```

### 7. Open Application

Visit **http://localhost:30**

## 🎮 Demo Scenarios

### Scenario 1: Researcher Archetype
1. Click on "Industrial Servo Motor X500"
2. Observe the UI automatically showing:
   - Detailed technical specifications
   - Compatibility checker
   - Negotiation HUD with personalized pricing

### Scenario 2: Price Negotiation
1. Select any high-value product (>$1000)
2. Watch the AI agent analyze your intent
3. Receive a personalized price offer with reasoning
4. Accept or counter the offer

### Scenario 3: Real-Time Analytics
1. Open ClickHouse console: http://localhost:8123/play
2. Run query:
   ```sql
   SELECT archetype, COUNT(*) as count, AVG(intent_score) as avg_score
   FROM user_intent_summaries
   GROUP BY archetype
   ```

### Scenario 4: Agent Activity Monitoring
1. Visit the War Room (coming soon): http://localhost:3000/war-room
2. Watch live agent workflows
3. See decision traces and approvals

## 📊 Service Endpoints

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:3000 | Main storefront |
| MCP Server | http://localhost:8000 | Agent tools API |
| ClickHouse | http://localhost:8123 | Analytics database |
| Temporal UI | http://localhost:8080 | Workflow monitoring |
| Redpanda Console | http://localhost:8081 | Event stream monitoring |
| Qdrant | http://localhost:6333 | Vector database |

## 🔧 Development

### Run Tests

```powershell
# Test MCP tools
python -m pytest tests/

# Test agent execution
python src/agents/graph.py

# Test crew execution
python src/agents/crews.py
```

### View Logs

```powershell
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f clickhouse
docker-compose logs -f redpanda
```

### Reset Database

```powershell
docker-compose down -v
docker-compose up -d
bash scripts/init_db.sh
```

## 📁 Project Structure

```
nexus_commerce/
├── docker-compose.yml          # Infrastructure orchestration
├── requirements.txt            # Python dependencies
├── config/                     # Service configurations
│   └── clickhouse/
├── src/
│   ├── analytics/              # ClickHouse schemas & pipelines
│   ├── mcp/                    # Model Context Protocol server
│   ├── agents/                 # LangGraph & CrewAI logic
│   ├── workflows/              # Temporal workflows
│   └── frontend/               # Next.js application
├── scripts/                    # Utility scripts
└── data/                       # Persistent data (created at runtime)
```

## 🎯 Key Technologies

- **Frontend**: Next.js 14, Tailwind CSS, Shadcn/UI
- **Orchestration**: LangGraph, CrewAI, Temporal.io
- **Analytics**: ClickHouse, Redpanda (Kafka)
- **AI**: Ollama (Llama 3.2), LangChain
- **Vector DB**: Qdrant
- **Feature Store**: DuckDB

## 🐛 Troubleshooting

### Services won't start
```powershell
# Check Docker resources
docker system df

# Increase Docker memory to 8GB minimum
# Docker Desktop → Settings → Resources → Memory
```

### ClickHouse connection errors
```powershell
# Verify service is running
docker exec nexus-clickhouse clickhouse-client --password=nexus2026 --query "SELECT 1"
```

### Ollama model not found
```powershell
# List available models
docker exec nexus-ollama ollama list

# Pull model again
docker exec nexus-ollama ollama pull llama3.2:3b
```

### Frontend build errors
```powershell
cd src/frontend
rm -rf node_modules .next
npm install
npm run dev
```

## 📝 License

Open Source - MIT License

## 🤝 Contributing

This is a prototype/demonstration project. For production use, additional hardening is required:
- Implement proper authentication
- Add rate limiting
- Enhance error handling
- Add comprehensive testing
- Implement proper secrets management

## 📧 Contact

For questions or demo requests, please open an issue on GitHub.

---

**Built with ❤️ for the future of autonomous commerce**
