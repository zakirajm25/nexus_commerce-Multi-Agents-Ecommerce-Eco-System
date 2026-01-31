# Nexus-Commerce Project Structure

```
nexus_commerce/
│
├── 📄 docker-compose.yml          # Infrastructure orchestration (Redpanda, ClickHouse, Temporal, etc.)
├── 📄 requirements.txt            # Python dependencies
├── 📄 README.md                   # Setup and usage guide
├── 📄 .gitignore                  # Git ignore rules
├── 📄 start.ps1                   # Quick start automation script
│
├── 📁 config/                     # Service configurations
│   └── clickhouse/
│       ├── config.xml             # ClickHouse server config
│       └── users.xml              # User credentials
│
├── 📁 src/                        # Source code
│   │
│   ├── 📁 analytics/              # Data pipeline & analytics
│   │   ├── schemas.sql            # ClickHouse table definitions
│   │   ├── seed_data.sql          # Demo data
│   │   └── connect_pipeline.yaml # Redpanda Connect config (future)
│   │
│   ├── 📁 mcp/                    # Model Context Protocol
│   │   └── commerce_server.py    # MCP server with 7 tools
│   │
│   ├── 📁 agents/                 # AI Agent orchestration
│   │   ├── state.py               # LangGraph state definitions
│   │   ├── graph.py               # LangGraph state machine (5 nodes)
│   │   └── crews.py               # CrewAI agent definitions
│   │
│   ├── 📁 workflows/              # Durable execution
│   │   └── commerce_workflow.py  # Temporal.io workflows
│   │
│   └── 📁 frontend/               # Next.js application
│       ├── package.json           # Node dependencies
│       ├── tsconfig.json          # TypeScript config
│       ├── tailwind.config.ts    # Tailwind CSS config
│       ├── next.config.mjs       # Next.js config
│       ├── postcss.config.js     # PostCSS config
│       │
│       ├── 📁 app/                # Next.js App Router
│       │   ├── layout.tsx         # Root layout
│       │   ├── page.tsx           # Main storefront
│       │   └── globals.css        # Global styles
│       │
│       ├── 📁 components/         # React components
│       │   ├── ComponentRegistry.tsx    # Dynamic component mapper
│       │   ├── NegotiationHUD.tsx       # Agent chat interface
│       │   └── UIComponents.tsx         # Atomic UI components
│       │
│       └── 📁 hooks/              # React hooks
│           └── useAgentSocket.ts  # WebSocket hook
│
├── 📁 scripts/                    # Utility scripts
│   └── init_db.sh                 # Database initialization
│
└── 📁 data/                       # Runtime data (created automatically)
    └── features.duckdb            # Feature store (created by MCP server)
```

## 🗂️ File Count by Category

| Category | Files | Lines of Code |
|----------|-------|---------------|
| **Infrastructure** | 4 | ~200 |
| **Analytics** | 2 | ~400 |
| **Backend (Python)** | 5 | ~1,200 |
| **Frontend (TypeScript)** | 10 | ~800 |
| **Configuration** | 6 | ~150 |
| **Documentation** | 3 | ~1,000 |
| **Total** | **30** | **~3,750** |

## 📊 Key Files to Review

### For Client Demo
1. `README.md` - Setup instructions
2. `walkthrough.md` - Demo scenarios
3. `src/frontend/app/page.tsx` - Main UI
4. `src/agents/graph.py` - Agent orchestration

### For Technical Deep Dive
1. `src/mcp/commerce_server.py` - MCP tools implementation
2. `src/analytics/schemas.sql` - Real-time analytics
3. `src/agents/crews.py` - Multi-agent system
4. `src/workflows/commerce_workflow.py` - Durable execution

### For Architecture Understanding
1. `docker-compose.yml` - Service topology
2. `src/agents/state.py` - Data flow
3. `src/frontend/components/ComponentRegistry.tsx` - Dynamic UI

## 🎯 Entry Points

| Purpose | Command | File |
|---------|---------|------|
| **Start Everything** | `.\start.ps1` | `start.ps1` |
| **MCP Server** | `python src/mcp/commerce_server.py` | `src/mcp/commerce_server.py` |
| **Test LangGraph** | `python src/agents/graph.py` | `src/agents/graph.py` |
| **Test CrewAI** | `python src/agents/crews.py` | `src/agents/crews.py` |
| **Temporal Worker** | `python src/workflows/commerce_workflow.py worker` | `src/workflows/commerce_workflow.py` |
| **Frontend** | `cd src/frontend && npm run dev` | `src/frontend/package.json` |

## 🔗 Service Dependencies

```mermaid
graph LR
    A[Frontend] --> B[MCP Server]
    B --> C[ClickHouse]
    B --> D[Qdrant]
    E[LangGraph] --> B
    F[CrewAI] --> B
    G[Temporal] --> E
    H[Redpanda] --> C
    I[Ollama] --> F
```

## 📝 Configuration Files

| File | Purpose |
|------|---------|
| `docker-compose.yml` | Defines all infrastructure services |
| `config/clickhouse/config.xml` | ClickHouse server settings |
| `config/clickhouse/users.xml` | Database credentials |
| `src/frontend/tailwind.config.ts` | UI theme configuration |
| `src/frontend/tsconfig.json` | TypeScript compiler options |
| `requirements.txt` | Python package versions |

## 🚀 Quick Navigation

- **Need to modify UI?** → `src/frontend/components/`
- **Need to add MCP tools?** → `src/mcp/commerce_server.py`
- **Need to change agent logic?** → `src/agents/graph.py`
- **Need to adjust analytics?** → `src/analytics/schemas.sql`
- **Need to modify workflows?** → `src/workflows/commerce_workflow.py`

---

*Generated for Nexus-Commerce v1.0.0*
