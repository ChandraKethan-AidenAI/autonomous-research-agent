# Autonomous Research Agent

An AI-powered research assistant that autonomously searches, synthesizes, and delivers structured research reports. Built with a **FastAPI** backend using **LangGraph** multi-agent orchestration and a **React** frontend.

---

## Features

- **Multi-agent pipeline** — Planner, Researcher, Critic, and Writer agents collaborate via LangGraph
- **Web search** — Integrates Tavily (or SerpAPI) for real-time information retrieval
- **Vector memory** — ChromaDB for persistent research context across sessions
- **LLM-powered** — Anthropic Claude (Sonnet) with optional GCP Vertex AI / Gemini swap
- **Observability** — LangSmith tracing for full agent run visibility
- **Dockerized** — Single multi-stage Docker build for easy deployment

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11, FastAPI, LangGraph, LangChain |
| LLM | Anthropic Claude (claude-sonnet-4-6) |
| Search | Tavily / SerpAPI |
| Memory | ChromaDB |
| Frontend | React + Vite |
| Observability | LangSmith |
| Container | Docker (multi-stage) |

---

## Project Structure

```
AutonomusResearchAgent/
├── backend/
│   ├── app/
│   │   ├── agent/        # LangGraph agent definitions (Planner, Researcher, Critic, Writer)
│   │   ├── api/          # FastAPI route handlers
│   │   ├── llm/          # LLM client wrappers (Anthropic / Vertex AI)
│   │   ├── tools/        # Search and utility tools
│   │   ├── config.py     # Settings via pydantic-settings
│   │   └── main.py       # FastAPI app entry point
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   └── vite.config.js
├── Dockerfile            # Multi-stage build
├── .env.example          # Environment variable template
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 20+
- API keys: Anthropic, Tavily (and optionally LangSmith)

### 1. Clone the repo

```bash
git clone https://github.com/ChandraKethan-AidenAI/autonomous-research-agent.git
cd autonomous-research-agent
```

### 2. Configure environment variables

```bash
cp .env.example .env
# Fill in your API keys in .env
```

Key variables:

| Variable | Description |
|----------|-------------|
| `ANTHROPIC_API_KEY` | Anthropic API key |
| `TAVILY_API_KEY` | Tavily search API key |
| `LANGCHAIN_API_KEY` | LangSmith API key (optional) |
| `USE_MOCK_LLM` | Set `false` when real keys are present |
| `USE_MOCK_SEARCH` | Set `false` when real keys are present |

### 3. Run with Docker

```bash
docker build -t research-agent .
docker run -p 8080:8080 --env-file .env research-agent
```

### 4. Run locally (development)

**Backend:**
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate      # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

---

## API

The FastAPI backend exposes a REST API. Once running, interactive docs are available at:

```
http://localhost:8080/docs
```

---

## License

MIT
