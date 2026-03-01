# DocuMind — Agentic RAG Backend

> An intelligent document research assistant powered by **Google ADK**, **Vertex AI RAG**, and **Gemini**. Upload PDFs, ask questions, and receive grounded answers with structured citations — inspired by NotebookLM.

---

## Table of Contents

- [DocuMind — Agentic RAG Backend](#documind--agentic-rag-backend)
  - [Table of Contents](#table-of-contents)
  - [Overview](#overview)
  - [Architecture](#architecture)
  - [Project Structure](#project-structure)
  - [Key Features](#key-features)
  - [Tech Stack](#tech-stack)
  - [Prerequisites](#prerequisites)
  - [Environment Variables](#environment-variables)
  - [Installation](#installation)
  - [Running Locally](#running-locally)
  - [Docker](#docker)
  - [API Reference](#api-reference)
    - [Health Check](#health-check)
    - [Chat](#chat)
    - [Upload Document](#upload-document)
  - [How It Works](#how-it-works)
    - [RAG Pipeline](#rag-pipeline)
    - [Citation System](#citation-system)
    - [Session Management](#session-management)
  - [Configuration](#configuration)
  - [Troubleshooting](#troubleshooting)
  - [License](#license)

---

## Overview

**DocuMind** is a production-grade agentic RAG system that lets users upload PDF documents and ask natural-language questions about their content. The agent **never** answers from general knowledge — every response is grounded exclusively in the uploaded documents, with inline citations linking back to the source material.

The backend is built on top of the **Google Agent Development Kit (ADK)** and uses **Vertex AI RAG Corpus** for document ingestion, chunking, and semantic retrieval.

---

## Architecture

```
┌──────────────────────────────────────────────────────────┐
│                    FastAPI Application                    │
│                        (main.py)                         │
├─────────────────┬────────────────────────────────────────┤
│   /api/v1/chat  │            /api/v1/upload              │
│  (routes_chat)  │          (routes_upload)                │
├─────────────────┴────────────────────────────────────────┤
│                   Service Layer                           │
│  ┌──────────────────┐  ┌──────────────────────────────┐  │
│  │  agent_service    │  │  storage_service              │  │
│  │  (orchestrates    │  │  (saves PDF locally, uploads  │  │
│  │   chat + guides)  │  │   to Vertex AI RAG Corpus)   │  │
│  └────────┬─────────┘  └──────────────────────────────┘  │
│           │                                               │
│  ┌────────▼──────────────────────────────────────────┐   │
│  │           agents/documind/agent.py                 │   │
│  │  ┌─────────────┐  ┌────────────┐  ┌────────────┐  │   │
│  │  │  LlmAgent   │  │  RAG Tool  │  │  Citation   │  │   │
│  │  │  (Gemini)    │  │ (Retrieval)│  │  Callback   │  │   │
│  │  └─────────────┘  └────────────┘  └────────────┘  │   │
│  └────────────────────────────────────────────────────┘   │
├───────────────────────────────────────────────────────────┤
│              Google Cloud / Vertex AI                     │
│  ┌─────────────────┐  ┌──────────────────────────────┐   │
│  │  Gemini Model    │  │  Vertex AI RAG Corpus         │  │
│  └─────────────────┘  └──────────────────────────────┘   │
└───────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
├── main.py                        # FastAPI entrypoint — mounts routers, ADK app, CORS
├── Dockerfile                     # Container image (Python 3.13-slim + uvicorn)
├── requirements.txt               # Pinned Python dependencies
│
├── agents/
│   └── documind/
│       ├── __init__.py
│       └── agent.py               # Core agent: LlmAgent definition, citation callback,
│                                  #   run_chat_query(), generate_source_guide()
│
├── api/
│   ├── routes_chat.py             # POST /api/v1/chat    — conversational endpoint
│   └── routes_upload.py           # POST /api/v1/upload  — PDF upload endpoint
│
├── app/
│   └── config.py                  # Pydantic settings, Vertex AI initialization
│
├── models/
│   ├── chat_models.py             # ChatRequest / ChatResponse / Citation schemas
│   └── response_models.py         # UploadResponse / UploadDetails schemas
│
├── services/
│   ├── agent_service.py           # Re-exports run_chat_query & generate_source_guide
│   ├── retrieval_service.py       # Builds the VertexAiRagRetrieval tool
│   ├── storage_service.py         # Handles PDF save → Vertex RAG Corpus upload
│   └── llm_service.py             # (Reserved for future LLM utilities)
│
├── utils/
│   └── logging.py                 # (Reserved for custom logging setup)
│
├── templates/
│   └── upload.html                # Minimal HTML form for manual PDF uploads
│
├── temp_uploads/                  # Transient directory for files awaiting upload
└── scripts/                       # Utility scripts (corpus creation, testing, etc.)
```

---

## Key Features

| Feature | Description |
|---|---|
| **Document Upload** | Upload PDFs directly into a Vertex AI RAG Corpus with configurable chunking (1024 tokens, 200-token overlap). |
| **Conversational RAG** | Ask natural-language questions — the agent retrieves relevant chunks and synthesizes answers using Gemini. |
| **Inline Citations** | Every factual claim includes numbered source markers (`[1]`, `[2]`) linked to specific document passages. |
| **Source Guide** | On upload, an AI-generated briefing with a 3-sentence executive summary and suggested follow-up questions is returned. |
| **Session Persistence** | Chat history is persisted via SQLite (ADK `DatabaseSessionService`), enabling multi-turn conversations. |
| **Retry with Backoff** | Quota-exhausted errors from Vertex AI are retried with exponential backoff + jitter (up to 3 attempts). |
| **AG-UI Protocol** | Supports the Agent-UI protocol via `ag-ui-adk` for streaming agent interactions to compatible frontends. |

---

## Tech Stack

- **Runtime:** Python 3.13
- **Framework:** [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/)
- **Agent Framework:** [Google Agent Development Kit (ADK)](https://google.github.io/adk-docs/)
- **LLM:** Google Gemini 2.0 Flash (via Vertex AI)
- **RAG:** Vertex AI RAG Corpus + `VertexAiRagRetrieval` tool
- **Session Storage:** SQLite (via ADK `DatabaseSessionService`)
- **Validation:** Pydantic v2 / pydantic-settings
- **Containerization:** Docker

---

## Prerequisites

1. **Python 3.13+** installed locally.
2. A **Google Cloud project** with the following APIs enabled:
   - Vertex AI API
   - Discovery Engine API
   - Cloud Storage API
3. **Authentication** — one of:
   - `gcloud auth application-default login` (local development)
   - A service account key (`GOOGLE_APPLICATION_CREDENTIALS`)
4. A **Vertex AI RAG Corpus** already created. You can use the helper script at `scripts/test_recreate_corpus.py` or create one via the GCP console.

---

## Environment Variables

Create a `.env` file in the project root:

```env
# Google Cloud
PROJECT_ID=your-gcp-project-id
LOCATION=us-central1

# Vertex AI RAG Corpus (full resource name)
CORPUS_RESOURCE_NAME=projects/<PROJECT_NUMBER>/locations/<LOCATION>/ragCorpora/<CORPUS_ID>

# LLM Model (defaults to gemini-2.5-flash if not set)
MODEL_NAME=gemini-2.5-flash

# Session database URI (SQLite)
SESSION_SERVICE_URI=sqlite:///./sessions.db
```

| Variable | Required | Description |
|---|---|---|
| `PROJECT_ID` | Yes | Your GCP project ID. |
| `LOCATION` | Yes | Vertex AI region (e.g. `us-central1`). |
| `CORPUS_RESOURCE_NAME` | Yes | Full resource name of your RAG Corpus. |
| `MODEL_NAME` | No | Gemini model identifier. Defaults to `gemini-2.5-flash`. |
| `SESSION_SERVICE_URI` | Yes | SQLAlchemy-compatible DB URI for session storage. |

---

## Installation

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd super-adk-agent

# 2. Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up your .env file (see Environment Variables section above)
cp .env.example .env   # then edit with your values
```

---

## Running Locally

```bash
# Start the server on port 8080
python main.py
```

Or with uvicorn directly:

```bash
uvicorn main:app --host 0.0.0.0 --port 8080 --reload
```

The server will be available at:
- **API:** `http://localhost:8080`
- **ADK Web UI:** `http://localhost:8080` (served by `get_fast_api_app(web=True)`)
- **Health Check:** `http://localhost:8080/health`
- **API Docs (Swagger):** `http://localhost:8080/docs`

---

## Docker

```bash
# Build the image
docker build -t documind-backend .

# Run the container
docker run -p 8080:8080 \
  -e PROJECT_ID=your-gcp-project-id \
  -e LOCATION=us-central1 \
  -e CORPUS_RESOURCE_NAME=projects/.../ragCorpora/... \
  -e SESSION_SERVICE_URI=sqlite:///./sessions.db \
  -e PORT=8080 \
  documind-backend
```

> **Tip:** For GCP authentication inside the container, mount your credentials:
> ```bash
> -v ~/.config/gcloud:/root/.config/gcloud
> ```

---

## API Reference

### Health Check

```
GET /health
```

**Response:**
```json
{
  "status": "Agentic RAG System Online"
}
```

---

### Chat

```
POST /api/v1/chat
```

Send a natural-language question about your uploaded documents.

**Request Body:**

```json
{
  "message": "What are the key findings in the report?",
  "session_id": "optional-session-id"
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `message` | `string` | Yes | The user's question. |
| `session_id` | `string` | No | Reuse an existing session for multi-turn conversation. A new session is created if omitted. |

**Response:**

```json
{
  "response": "The report highlights three key findings: ...",
  "citations": [
    {
      "index": 1,
      "title": "Annual Report 2025",
      "uri": "gs://bucket/report.pdf",
      "snippet": "The primary finding indicates a 23% increase in..."
    }
  ]
}
```

| Field | Type | Description |
|---|---|---|
| `response` | `string` | The agent's clean-text answer with inline markers like `[1]`. |
| `citations` | `Citation[]` | Structured source references extracted from Vertex AI grounding metadata. |

---

### Upload Document

```
POST /api/v1/upload
```

Upload a PDF file to the Vertex AI RAG Corpus.

**Request:** `multipart/form-data` with a `file` field containing the PDF.

```bash
curl -X POST http://localhost:8080/api/v1/upload \
  -F "file=@./my-document.pdf"
```

**Response:**

```json
{
  "status": "success",
  "upload_details": {
    "status": "success",
    "file_resource_name": "projects/.../ragCorpora/.../ragFiles/...",
    "filename": "my-document.pdf"
  },
  "source_guide": "## Executive Summary\nThis document covers...\n\n## Suggested Questions\n1. ..."
}
```

| Field | Type | Description |
|---|---|---|
| `status` | `string` | Overall upload result (`success`). |
| `upload_details` | `object` | Vertex AI RAG file resource details. |
| `source_guide` | `string` | AI-generated briefing with summary and suggested questions. |

> **Note:** The `source_guide` gracefully degrades if the model quota is exhausted — the upload still succeeds.

---

## How It Works

### RAG Pipeline

1. **Upload:** A PDF is saved temporarily to `temp_uploads/`, then streamed into the Vertex AI RAG Corpus via `rag.upload_file()`. The corpus handles chunking (1024 tokens, 200-token overlap) and vector embedding automatically.

2. **Query:** When a user sends a chat message, the ADK `Runner` invokes the `documind_agent` which:
   - Rewrites the user's question into an optimal search query (extracting key nouns/concepts).
   - Calls the `VertexAiRagRetrieval` tool to fetch the top-10 most similar chunks.
   - Synthesizes an answer using Gemini, grounding every claim in the retrieved content.

3. **Response:** The final answer includes inline citation markers (`[1]`, `[2]`) and a structured `citations` array.

### Citation System

Citations are extracted through a two-stage process:

1. **`citation_callback`** (after-model callback): Inspects the Gemini response's `grounding_metadata`, extracts `grounding_chunks` or legacy citation objects, and embeds a hidden JSON block (`<!--CITATIONS_JSON_START-->...<!--CITATIONS_JSON_END-->`) at the end of the response text.

2. **`parse_response()`**: Splits the raw agent output into clean text (for the user) and a structured list of citation objects (for the API response).

This approach keeps citation metadata fully structured while letting the model produce natural, readable text.

### Session Management

- Sessions are persisted in SQLite via ADK's `DatabaseSessionService`.
- Each chat interaction checks for an existing session (by `session_id`) and creates one if needed.
- Multi-turn conversations maintain full context across messages within the same session.
- Session IDs can be passed by the client or are auto-generated (`session_<uuid>`).

---

## Configuration

All configuration is managed via **Pydantic Settings** in `app/config.py`:

```python
class Settings(BaseSettings):
    PROJECT_ID: str           # GCP project ID
    LOCATION: str             # Vertex AI region
    CORPUS_RESOURCE: str      # Full RAG corpus resource name
    MODEL_NAME: str           # Gemini model (default: gemini-2.5-flash)
    SESSION_SERVICE_URI: str  # SQLAlchemy DB URI for sessions
```

`vertexai.init()` is called at import time in `config.py` to ensure the Vertex AI SDK is initialized before any tool or agent is constructed.

---

## Troubleshooting

| Issue | Solution |
|---|---|
| `ResourceExhausted` errors | The system retries automatically (3 attempts with exponential backoff). If persistent, check your Vertex AI / Gemini quota in the GCP console. |
| Upload succeeds but source guide says "temporarily unavailable" | This is expected behavior when Gemini quota is hit — the document is still indexed and ready for chat. |
| `check_same_thread` SQLite error | Already handled — the `DatabaseSessionService` is configured with `connect_args={"check_same_thread": False}`. |
| Windows `PermissionError` on temp file cleanup | The SDK may hold a file handle briefly. The warning is logged but the upload succeeds. The file will be cleaned up on next upload or restart. |
| Agent outputs `tool_code` blocks as text | The `citation_callback` includes a sanitizer that strips any leaked tool-call syntax from the response. |

---

## License

This project is proprietary. All rights reserved.