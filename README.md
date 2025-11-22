# Agentic Invoice Processor

An autonomous invoice processing system using Multi-Agent RAG, LangGraph, and a "Self-Healing" feedback loop.

## Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **Qdrant** (Running locally on port 6333)
- **OpenAI API Key**

## Setup

1. **Backend Setup**
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
   *Create a `.env` file in `backend/` with:*
   ```
   QDRANT_URL=http://localhost:6333
   OPENAI_API_KEY=sk-...
   ```

2. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   ```

## Running with Make

We have provided a `Makefile` to simplify running the application.

### 1. Install Dependencies
```bash
make install
```

### 2. Run Backend
```bash
make run-backend
```

### 3. Run Frontend
```bash
make run-frontend
```

## Manual Running

If you prefer running manually:

### Terminal 1: Backend
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8000
```

### Terminal 2: Frontend
```bash
cd frontend
npm run dev
```

Access the dashboard at [http://localhost:3000](http://localhost:3000).
