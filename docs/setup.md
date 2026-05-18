# SentinelOps — Developer Setup Guide

## Prerequisites

- Python 3.11+
- Node.js 20+
- Git

---

## 1. Clone & Navigate

```bash
git clone https://github.com/your-username/ai-incident-commander.git
cd ai-incident-commander
```

---

## 2. Backend Setup

### Create Virtual Environment

```bash
cd backend
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment

```bash
cp .env.example .env
# Edit .env and fill in your values:
# - GROQ_API_KEY
# - LANGCHAIN_API_KEY
# - REDIS_URL (from Upstash console)
# - DATABASE_URL (from Supabase)
# - LANGGRAPH_DB_URL (from Supabase, sync format)
```

### Run the Backend

```bash
uvicorn app.main:app --reload --port 8000
```

API docs available at: http://localhost:8000/api/docs

---

## 3. Frontend Setup

```bash
cd frontend
npm install
cp .env.local.example .env.local
# Set NEXT_PUBLIC_API_URL=http://localhost:8000
# Set NEXT_PUBLIC_WS_URL=ws://localhost:8000
npm run dev
```

Dashboard available at: http://localhost:3000

---

## 4. External Services Setup

### Upstash Redis (Free Tier)
1. Go to https://console.upstash.com
2. Create a Redis database
3. Copy the `REDIS_URL` (starts with `rediss://`)

### Supabase PostgreSQL (Free Tier)
1. Go to https://supabase.com
2. Create a new project
3. From Settings → Database, copy the connection string
4. Use the `Transaction pooler` URI for `DATABASE_URL` (asyncpg)
5. Use the `Session pooler` URI for `LANGGRAPH_DB_URL` (psycopg sync)

### LangSmith (Free Tier)
1. Go to https://smith.langchain.com
2. Create an account and generate an API key
3. Set `LANGCHAIN_API_KEY` in `.env`

### Groq (Free Tier)
1. Go to https://console.groq.com
2. Generate an API key
3. Set `GROQ_API_KEY` in `.env`

---

## 5. Database Initialization

On first run, LangGraph will initialize its checkpoint tables automatically. To create the application tables, run:

```bash
cd backend
alembic upgrade head
```

---

## 6. Verify Everything Works

```bash
# Backend health check
curl http://localhost:8000/api/v1/health/ping

# Expected: {"ping": "pong", "service": "sentinelops-api"}
```
