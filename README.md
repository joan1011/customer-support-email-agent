# Customer Support Email Agent

A LangGraph-powered customer support agent that reads, classifies, and responds to support emails automatically.

## Stack

| Layer | Library |
|---|---|
| API | FastAPI + Uvicorn |
| Agent graph | LangGraph |
| LLM / chains | LangChain + LangChain-OpenAI |
| Validation | Pydantic v2 |
| Runtime | Python 3.12 |

## Architecture Overview

```
Incoming Email
      │
      ▼
┌─────────────────────────────────────────────────────┐
│                  LangGraph Agent                    │
│                                                     │
│  [ingest] → [classify] → [retrieve_context]         │
│                 │                                   │
│          ┌──────┴──────┐                            │
│       [draft]      [escalate]                       │
│          │                                          │
│       [review] → [send]                             │
└─────────────────────────────────────────────────────┘
```

## Project Structure

```
customer-support/
├── src/
│   ├── api/            # FastAPI routers & endpoints
│   ├── graph/          # LangGraph graph definition & state
│   ├── nodes/          # Individual graph node functions
│   ├── services/       # Email I/O, external integrations
│   ├── prompts/        # Prompt templates
│   ├── schemas/        # Pydantic request/response models
│   ├── core/           # Config, logging, dependencies
│   └── utils/          # Shared helpers
├── data_or_knowledge_base/   # FAQ docs, product knowledge
├── tests/
├── main.py
├── .env
└── requirements.txt
```

## Quick Start

```bash
# 1. Create virtual environment (Python 3.12)
python3.12 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your OpenAI key and email credentials

# 4. Run
python main.py
# or
uvicorn main:app --reload
```

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/v1/emails/process` | Trigger agent on a raw email payload |
| `GET`  | `/api/v1/health` | Health check |

## Running Tests

```bash
pytest tests/ -v
```

## Contributors

- [Anand](https://github.com/joan1011)
