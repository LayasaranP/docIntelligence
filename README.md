# Document Intelligence Platform

> An enterprise-grade, high-throughput **Document Intelligence & Agentic RAG Platform** with resilient LLM Gateway middleware and a full-stack Next.js analytics dashboard.

[![Python Version](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-16.1.6-black.svg?logo=next.js&logoColor=white)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19.2.3-61DAFB.svg?logo=react&logoColor=black)](https://react.dev/)
[![Qdrant](https://img.shields.io/badge/Qdrant-Vector%20DB-red.svg?logo=qdrant&logoColor=white)](https://qdrant.tech/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-v4-38B2AC.svg?logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)

---

## Overview

The **Document Intelligence Platform** solves the challenge of accurate, verifiable enterprise information retrieval and generative question answering from unstructured documents. Built as a monorepo containing a high-performance **FastAPI backend** and a modern **Next.js frontend client**, the system eliminates hallucinations through multi-stage agentic evaluation and ensures high availability via an enterprise-grade LLM Gateway.

The backend pipeline ingests PDF documents, parses layout text with PyMuPDF, persists raw files in AWS S3, generates high-dimensional embeddings via Google Gemini, and indexes chunks into a Qdrant vector database. Queries are handled by an **Agentic RAG Pipeline** consisting of an Orchestrator Agent (query decomposition), a Parallel Retrieval Engine, an Assessment/Correction Agent (hallucination grading and fact extraction), and a Synthesis Generator. Upstream LLM communications are protected by a sub-5ms overhead **LLM Gateway** providing distributed rate limiting, token bucket controls, budget caps, rolling circuit breakers, fallback routing cascades, PII masking, and LangSmith observability.

---

## Features

### Multi-Agent RAG Orchestration
* **Query Decomposition**: The Orchestrator Agent analyzes queries and breaks complex multi-part questions into focused sub-queries (`PARALLEL`, `SEQUENTIAL`, or `NONE`).
* **Dense Vector Retrieval**: Executes concurrent similarity searches against Qdrant vector collections (3072-dimensional space, cosine metric).
* **Factual Assessment & Correction**: The Correction Agent evaluates relevance (`FULLY_RELEVANT`, `PARTIALLY_RELEVANT`, `IRRELEVANT`), extracts grounded facts, and flags missing information.
* **Hallucination-Free Synthesis**: The Generator Agent synthesizes verified facts into cited natural language answers.

### Resilient Enterprise LLM Gateway
* **Sub-5ms Latency Budget**: High-throughput gateway middleware minimizing overhead on every request.
* **Distributed Rate Limiting**: Multi-tenant RPM enforcement via Upstash Redis sliding window and TPM via atomic token-bucket Lua scripts.
* **Budget Governor**: Real-time USD spending tracking with hard daily and monthly caps calculated against a versioned per-model token pricing matrix.
* **Rolling Circuit Breakers**: Independent per-target state tracking (`CLOSED`, `OPEN`, `HALF_OPEN`) with atomic recovery probes and exponential backoff jittered retries.
* **Dynamic Fallback Cascades**: Automatic model failover (e.g. Gemini 2.5 Flash to Groq Qwen / Llama 70B) and context-window degradation handling.
* **PII Redaction & Rehydration**: In-flight regex/NER masking of credentials, SSNs, and emails with AES-128 Fernet encrypted session caches.
* **Streaming Interceptor**: Zero-buffer SSE chunk forwarding with real-time TTFT (Time To First Token) and ITL (Inter-Token Latency) metrics tracking.
* **Observability & Tracing**: Native LangSmith SDK tracing with PII masking, plus non-blocking telemetry sinks via QStash, Redis Streams, or Console logging.

### Document Ingestion & Storage
* **PDF Extraction**: High-throughput text parsing via PyMuPDF (`fitz`).
* **Object Persistence**: Secure cloud storage in AWS S3 with deterministic object key paths (`dev/raw/{document_id}/document.pdf`).
* **Embeddings & Vector Store**: Google Gemini embeddings (`gemini-embedding-2` / `text-embedding-004`) upserted to Qdrant collections.

### Developer & Admin Dashboard (Client)
* **Interactive Playground**: Test chatbot prompts with live temperature controls, token limit sliders, system prompt adjustments, and RAG toggling.
* **Document Explorer**: Upload and view ingestion statuses.
* **API Key Management**: Create, view, track usage counts, and revoke developer API keys.
* **Chat History & Session Resumption**: Persistent conversation sessions with direct resumption in the testing playground.
* **Dark / Light Theme Support**: Responsive interface styled with Tailwind CSS v4 and Iconify icons.

---

## Architecture

```mermaid
flowchart TD
    Client["Next.js Client (Port 3000)"]
    FastAPI["FastAPI Ingress (Port 8000)"]
    
    subgraph Storage ["Storage & External Services"]
        S3["AWS S3 Bucket"]
        Qdrant["Qdrant Vector DB (3072d)"]
        Redis["Upstash Redis (Rate Limiting & PII Cache)"]
    end

    subgraph LLM_Gateway ["Enterprise LLM Gateway"]
        RL["Rate Limiter & Budget Governor"]
        PII["PII Redactor (AES-128 Fernet)"]
        CB["Circuit Breakers & Retries"]
        Router["Adaptive Fallback Router"]
        Telemetry["LangSmith & Telemetry Sink"]
    end

    subgraph Agentic_RAG ["Multi-Agent RAG Pipeline"]
        Orchestrator["Orchestrator Agent (Qwen 3.6 27B)"]
        Retriever["Parallel Qdrant Retrieval"]
        Assessment["Correction / Assessment Agent"]
        Generator["Final Synthesis Agent"]
    end

    Client -->|HTTP / REST| FastAPI
    FastAPI -->|PDF Upload / S3 Staging| S3
    FastAPI -->|Query with X-API-KEY| LLM_Gateway
    LLM_Gateway --> RL
    RL --> Redis
    RL --> PII
    PII --> CB
    CB --> Router
    Router --> Agentic_RAG
    
    Agentic_RAG --> Orchestrator
    Orchestrator -->|Decomposed Sub-Queries| Retriever
    Retriever -->|Embeddings Search| Qdrant
    Retriever -->|Retrieved Chunks| Assessment
    Assessment -->|Verified Facts| Generator
    Generator -->|Final Response| Telemetry
    Telemetry --> FastAPI
    FastAPI --> Client
```

---

## Tech Stack

| Domain | Technology | Version / Details |
| :--- | :--- | :--- |
| **Backend Framework** | [FastAPI](https://fastapi.tiangolo.com/) | `>=0.110.0, <1.0.0` with [Uvicorn](https://www.uvicorn.org/) ASGI server |
| **Backend Runtime** | [Python](https://www.python.org/) | `3.12` |
| **Frontend Framework** | [Next.js](https://nextjs.org/) (App Router) | `16.1.6` |
| **Frontend UI Library** | [React](https://react.dev/) | `19.2.3` |
| **Styling & Styling Engine** | [Tailwind CSS](https://tailwindcss.com/) | `v4` with `@tailwindcss/postcss` |
| **State & Data Fetching** | [TanStack React Query](https://tanstack.com/query) | `^5.90.21` & [Axios](https://axios-http.com/) `^1.13.6` |
| **Vector Database** | [Qdrant](https://qdrant.tech/) | Cloud / self-hosted (`qdrant-client >=1.9.0`) |
| **Object Storage** | [AWS S3](https://aws.amazon.com/s3/) | Managed object storage via [Boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html) |
| **Cache & Rate Limiting** | [Upstash Redis](https://upstash.com/) | REST API via `upstash-redis` & `upstash-ratelimit` |
| **Document Processing** | [PyMuPDF](https://pymupdf.readthedocs.io/) | `pymupdf >=1.24.0` (`fitz`) |
| **LLM Providers** | [Groq](https://groq.com/) & [Google GenAI](https://ai.google.dev/) | `groq >=0.9.0`, `google-genai >=2.0.0` |
| **Observability & Sinks** | [LangSmith](https://smith.langchain.com/) & [QStash](https://upstash.com/docs/qstash) | `langsmith >=0.11.1`, `qstash >=3.4.0` |
| **Cryptography** | [Cryptography](https://cryptography.io/) | Fernet AES-128 symmetric encryption |
| **CI / Containerization** | [Docker](https://www.docker.com/) & [GitHub Actions](https://github.com/features/actions) | Multi-stage Dockerfile, GHCR registry, Trivy |

---

## Prerequisites

Before running the platform, ensure the following dependencies and runtime environments are installed:

* **Python**: `3.12` (check via `python --version`)
* **Node.js**: `18.18+` or `20.x+` and `npm` (`10.x+`)
* **Package Managers**: `pip` or `uv` for Python, `npm` for Node.js
* **Qdrant Vector Database**: A running cluster or Qdrant Cloud instance
* **AWS Account**: An S3 bucket and IAM user with read/write access to S3
* **Upstash Redis**: An active Upstash Redis database with REST credentials
* **API Keys**:
  * [Groq API Key](https://console.groq.com/)
  * [Google Gemini API Key](https://aistudio.google.com/)
  * (Optional) [LangSmith API Key](https://smith.langchain.com/) and [Upstash QStash Token](https://console.upstash.com/qstash)

---

## Installation

### 1. Clone Repository
```bash
git clone https://github.com/LayasaranP/docIntelligence.git
cd docIntelligence
```

### 2. Backend Setup
Navigate to the `backend/` directory and configure the Python environment:

```bash
cd backend

# Option A: Standard venv
python -m venv .venv

# On Linux / macOS:
source .venv/bin/activate
# On Windows (PowerShell):
.venv\Scripts\Activate.ps1

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

Alternatively, install using `uv`:
```bash
uv venv
# Activate virtual environment, then:
uv pip install -r requirements.txt
```

### 3. Frontend Setup
In a separate terminal, navigate to the `client/` directory and install dependencies:

```bash
cd client
npm install
```

---

## Configuration

### Backend Environment Variables (`backend/.env`)

Create a `.env` file in the `backend/` directory with the following variables:

| Variable Name | Purpose | Required | Example / Safe Value |
| :--- | :--- | :---: | :--- |
| `HOST` | Server host binding | No | `0.0.0.0` |
| `PORT` | Server listening port | No | `8000` |
| `ENV` | Environment stage (`development`, `production`, `test`) | No | `development` |
| `ENABLE_DOCS` | Toggles OpenAPI `/docs` and `/redoc` | No | `true` |
| `CORS_ORIGINS` | Comma-separated list of allowed client origins | Yes | `http://localhost:3000` |
| `qdrant_host` | URL of the Qdrant vector database instance | Yes | `https://your-cluster.qdrant.io` |
| `qdrant_api_key` | Authentication API key for Qdrant | Yes | `your_qdrant_api_key` |
| `groq_api_key` | API key for Groq LLM inference | Yes | `gsk_your_groq_api_key` |
| `QWEN_MODEL` | Primary model identifier for Orchestration & Correction | No | `qwen/qwen3.6-27b` |
| `LLAMA_70B_MODEL` | High-quality fallback model identifier | No | `llama-3.3-70b-versatile` |
| `gemini_embedding_api_key` | Google Gemini API key for document & query embeddings | Yes | `your_gemini_api_key` |
| `AWS_ACCESS_KEY` | AWS IAM Access Key ID for S3 operations | Yes | `AKIAEXAMPLEKEYID` |
| `AWS_SECRET_KEY` | AWS IAM Secret Access Key for S3 operations | Yes | `your_aws_secret_access_key` |
| `AWS_REGION` | AWS Region hosting the S3 bucket | Yes | `us-east-1` |
| `AWS_S3_BUCKET` | S3 bucket name for PDF raw storage | Yes | `doc-intelligence-us-east-1` |
| `UPSTASH_REDIS_REST_URL` | Upstash Redis REST endpoint for rate limiting | Yes | `https://your-db.upstash.io` |
| `UPSTASH_REDIS_REST_TOKEN` | Upstash Redis REST authentication token | Yes | `your_upstash_redis_token` |
| `SECRET_KEY` | Secret key used for cryptographic operations / JWT verification | Yes | `your-secure-random-secret-key` |
| `PII_ENCRYPTION_KEY` | Optional 32-byte url-safe base64 Fernet key for PII storage | No | `your_fernet_encryption_key` |
| `LANGSMITH_TRACING` | Set to `true` to enable LangSmith tracing | No | `true` |
| `LANGSMITH_API_KEY` | LangSmith API Key for distributed tracing | No | `lsv2_pt_your_langsmith_key` |
| `LANGSMITH_PROJECT` | Project name in LangSmith | No | `doc-intelligence` |
| `QSTASH_TOKEN` | Optional Upstash QStash token for async telemetry sink | No | `your_qstash_token` |

### LLM Gateway YAML Configuration (`backend/llm_gateway/config/gateway_config.yaml`)

The LLM Gateway is configured via `llm_gateway/config/gateway_config.yaml` (or custom path via `GATEWAY_CONFIG_PATH`). It defines:
* **Rate Limits**: Tiered RPM / TPM settings for organizations, tenants, and API keys.
* **Budget Limits**: Daily (`daily_limit_usd`) and monthly (`monthly_limit_usd`) USD spending limits.
* **Circuit Breakers**: Failure rate thresholds (default `50%`), rolling window (default `30s`), and half-open sample sizes.
* **Pricing Matrix**: Model token costs for input, output, and cached tokens.

---

## Usage

### 1. Running the Backend Server

From the `backend/` directory with virtual environment activated:

```bash
# Development mode with hot-reloading:
python main.py
# Or directly with uvicorn:
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The backend server exposes:
* **Liveness Probe**: `http://localhost:8000/health`
* **Interactive API Docs (Swagger UI)**: `http://localhost:8000/docs` (enabled when `ENV=development` or `ENABLE_DOCS=true`)
* **ReDoc Reference**: `http://localhost:8000/redoc`

### 2. Running the Frontend Client

From the `client/` directory:

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser:
* Access the **Landing Page** at `/`.
* Access the **Management Dashboard** at `/dashboard` to manage documents, generate API keys, view chat history, and test queries in the Playground.

---

## API / CLI Documentation

All application endpoints are served through FastAPI. Key routes include:

### 1. System & Health

| Method | Path | Description | Authentication |
| :--- | :--- | :--- | :---: |
| `GET` | `/` | Root service descriptor and environment info | None |
| `GET` | `/health` | Lightweight liveness health check probe | None |
| `GET` | `/ready` | Readiness check probe | None |

### 2. Authentication

#### `POST /register`
Creates a new platform user account.
* **Request Body**:
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "SecurePassword123!",
  "pricing_plan": "pro"
}
```
* **Response `(201 Created)`**:
```json
{
  "message": "User registered successfully"
}
```

#### `POST /login`
Authenticates a user and generates session metadata.
* **Request Body**:
```json
{
  "email": "john@example.com",
  "password": "SecurePassword123!"
}
```
* **Response `(200 OK)`**:
```json
{
  "message": "Login successful",
  "token": {
    "user_id": "664b58e2a3c749001b...",
    "username": "johndoe",
    "email": "john@example.com",
    "pricing_plan": "pro"
  }
}
```

### 3. API Key Management

#### `POST /api/V1/api-keys/generate`
Generates a developer API key with rate-limiting quotas.
* **Request Body**:
```json
{
  "api_name": "production-service-key",
  "user_id": "664b58e2a3c749001b...",
  "expire_at": "2026-12-31"
}
```

#### `GET /api/V1/api-keys/keys/{user_id}?limit=10&skip=0`
Fetches a list of generated API keys for a specific user ID.

#### `DELETE /api/v1/api-keys/delete/{api_key_id}`
Revokes and deletes an API key.

### 4. Document Ingestion & Storage

#### `POST /documents/uploads`
Uploads a binary PDF document, transfers it to AWS S3, triggers chunking, generates embeddings, and indexes vectors into Qdrant.
* **Content-Type**: `multipart/form-data`
* **Form Field**: `file: <binary PDF>` (Maximum size: 15 MB)
* **Response `(201 Created)`**:
```json
{
  "message": "File uploaded and processed successfully",
  "document_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "s3_path": "dev/raw/3fa85f64-5717-4562-b3fc-2c963f66afa6/document.pdf"
}
```

#### `GET /documents/process/{document_id}`
Downloads the document from S3 into a local `./temp` directory for processing.

#### `GET /api/V1/file_metadata/{user_id}`
Retrieves document metadata for a given user.

### 5. Agentic RAG Retrieval

#### `POST /api/V1/retriver/documents`
Runs the complete multi-agent question answering pipeline.
* **Headers**:
  * `Content-Type: application/json`
  * `X-API-KEY: <your-api-key>`
* **Request Body**:
```json
{
  "prompt": "What are the termination notice requirements stated in the contract?",
  "user_id": "664b58e2a3c749001b..."
}
```
* **Example cURL Command**:
```bash
curl -X POST "http://localhost:8000/api/V1/retriver/documents" \
  -H "Content-Type: application/json" \
  -H "X-API-KEY: your_generated_api_key_here" \
  -d '{
    "prompt": "What are the termination notice requirements stated in the contract?",
    "user_id": "664b58e2a3c749001b"
  }'
```
* **Response `(200 OK)`**:
```json
{
  "answer": "According to Section 4.2 of the agreement, either party may terminate the contract by providing a minimum of thirty (30) days prior written notice."
}
```

---

## Project Structure

```
doc_intelligence/
├── backend/
│   ├── .github/workflows/
│   │   └── ci-cd.yml             # GitHub Actions CI/CD pipeline (tests, lint, Docker)
│   ├── agents/                   # Multi-agent RAG workflow components
│   │   ├── orchestrator_agent.py # Decomposes input prompt into targeted sub-queries
│   │   ├── correction_agent.py   # Assesses context relevance and extracts verified facts
│   │   └── final_generator_agent.py # Synthesizes answers from verified assessments
│   ├── api/                      # Modular FastAPI endpoint routers
│   │   ├── delete_user_api_key.py
│   │   ├── generate_apikey.py
│   │   ├── get_document.py
│   │   ├── get_file_info.py
│   │   ├── get_user_keys.py
│   │   ├── register_user.py
│   │   ├── retrieved_response.py # Core RAG retrieval execution endpoint
│   │   ├── upload_document.py    # S3 upload and PDF ingestion endpoint
│   │   └── verify_user.py
│   ├── core/                     # Foundational configurations and data schemas
│   │   ├── config.py             # Qdrant client connection and setup
│   │   ├── logging_config.py     # Centralized rotating file & stream logger
│   │   └── schema.py             # Pydantic schemas for agents and API contracts
│   ├── llm_gateway/              # Resilient LLM Gateway subsystem
│   │   ├── cache/                # Semantic caching with vector search
│   │   ├── config/               # Pydantic configuration models & YAML loader
│   │   │   └── gateway_config.yaml # Rate limits, budget caps, fallback chains
│   │   ├── cost/                 # Token cost calculators & pricing matrices
│   │   ├── errors/               # RFC 7807 problem details & error codes
│   │   ├── middleware/           # Rate limiter, budget governor, PII redactors
│   │   ├── observability/        # LangSmith tracing integration
│   │   ├── providers/            # Upstream LLM clients (Groq, Gemini, OpenAI)
│   │   ├── routing/              # Circuit breakers & adaptive fallback cascades
│   │   ├── streaming/            # In-flight zero-buffer SSE stream metrics
│   │   └── telemetry/            # Background async telemetry producer and sinks
│   ├── middleware/               # Application-level middleware (rate limiter, cache)
│   ├── services/                 # Core business services
│   │   ├── auth/                 # User signup & login services
│   │   ├── chat_service/         # Agentic RAG coordinator (answer_user_query)
│   │   ├── document/             # S3 upload, download, and file metadata services
│   │   ├── rag/                  # Ingestion, PDF parsing, chunking, embeddings
│   │   └── users/                # API key generation, validation, and usage counting
│   ├── tests/                    # Comprehensive test suite
│   │   ├── concurrency/          # Race condition tests (budget, circuit breaker)
│   │   ├── integration/          # End-to-end integration tests
│   │   ├── performance/          # Middleware overhead latency benchmarks
│   │   ├── unit/                 # Unit tests for gateway, router, and middleware
│   │   └── conftest.py           # Shared fixtures and in-memory Redis fake
│   ├── Dockerfile                # Production multi-stage Docker build
│   ├── main.py                   # FastAPI entrypoint, lifespan, CORS, and routers
│   ├── pyproject.toml            # Project packaging metadata and dependency groups
│   ├── requirements.txt          # Production Python dependencies
│   └── uv.lock                   # Lockfile for reproducible Python installations
├── client/
│   ├── public/                   # Static assets
│   ├── src/
│   │   └── app/
│   │       ├── components/       # UI layout, Navbar, and Landing Page sections
│   │       ├── dashboard/        # Dashboard page shell and tab coordinator
│   │       ├── features/         # Feature views (ChatbotTesting, Documents, ApiKeys, Billing)
│   │       ├── utils/            # Axios instance, theme context, query hooks, chat storage
│   │       ├── globals.css       # Global styles and Tailwind configuration
│   │       ├── layout.js         # Root layout with providers
│   │       └── page.js           # Public landing page
│   ├── package.json              # Node.js dependencies and scripts
│   └── postcss.config.mjs        # PostCSS configuration for Tailwind CSS v4
└── README.md                     # Monorepo documentation
```

---

## Development

### Backend Linting & Quality Checks
Run Flake8 to ensure code consistency and syntax integrity:

```bash
cd backend
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics --exclude=.venv,__pycache__
```

### Frontend Linting
Run ESLint on the Next.js client:

```bash
cd client
npm run lint
```

---

## Testing

The backend includes a comprehensive pytest suite testing unit isolation, multi-tenant concurrency, integration cascades, and performance overhead.

From the `backend/` directory:

```bash
# Run all test suites:
pytest tests/ -v

# Run unit tests only:
pytest tests/unit/ -v

# Run integration tests (fallback cascade, circuit breaker recovery, LangSmith):
pytest tests/integration/ -v

# Run concurrency tests (budget races, rate limiting locks):
pytest tests/concurrency/ -v

# Run performance benchmarks:
pytest tests/performance/ -v
```

---

## Build

### Backend Container Build
Build the production Docker image using the multi-stage Dockerfile:

```bash
cd backend
docker build -t doc-intelligence-backend:latest .
```

### Frontend Production Build
Build the Next.js production bundle:

```bash
cd client
npm run build
```

To run the built production client:
```bash
npm run start
```

---

## Deployment

### 1. Docker Deployment (Backend)

The repository provides a hardened, multi-stage `Dockerfile` in `backend/`:
* **Stage 1 (Builder)**: Installs build tools (`build-essential`, `curl`), creates a virtual environment at `/opt/venv`, and installs dependencies without caching.
* **Stage 2 (Runtime)**: Copies `/opt/venv` into a minimal `python:3.12-slim` image, creates a dedicated unprivileged user `appuser:appgroup` (`UID:GID 10001`), creates runtime directories (`/app/temp`, `/app/uploads`), configures health checks via `curl`, and executes Uvicorn with 4 workers.

Run the container:
```bash
docker run -d \
  --name doc-intelligence-api \
  -p 8000:8000 \
  --env-file backend/.env \
  --restart unless-stopped \
  doc-intelligence-backend:latest
```

Verify container health:
```bash
docker inspect --format='{{json .State.Health}}' doc-intelligence-api
```

### 2. CI/CD Pipeline (GitHub Actions)

The workflow `.github/workflows/ci-cd.yml` automatically executes on pushes and pull requests to `main`, `master`, and `develop` branches:
1. **Automated Testing**: Sets up Python 3.12, installs dependencies, runs Flake8 linting, and runs `pytest tests/ -v`.
2. **Container Build & Push**: On `main` branch push or version tag (`v*.*.*`), logs into GitHub Container Registry (`ghcr.io`), builds the multi-platform Docker container, and tags it with SHA, semantic version, and `latest`.
3. **Security Vulnerability Scan**: Scans the built container image for `CRITICAL` and `HIGH` CVEs using Aquasecurity Trivy and uploads SARIF results directly to GitHub Security CodeQL.

---

## Production Considerations

* **Security**:
  * **Non-Root Execution**: Docker container runs under dedicated unprivileged user `appuser` (`UID 10001`).
  * **Data Masking**: In-flight PII redaction prevents API keys, SSNs, credit cards, and emails from leaking into external model prompts.
  * **Encrypted Rehydration**: Redaction mappings are encrypted with AES-128 Fernet before being saved to Redis with strict TTL expiration.
  * **Fail-Closed API Keys**: RAG endpoints enforce strict API key validation and revoke access when rate-limit quotas are exceeded.
* **High Availability & Fallback Routing**:
  * Rolling circuit breakers isolate failing upstream LLM endpoints.
  * Fallback chains automatically re-route requests from Google Gemini to Groq Qwen or Llama 70B without application restarts.
* **Rate Limiting & Abuse Prevention**:
  * Distributed rate limiting via Upstash Redis protects against DDoS and API key over-usage.
  * Budget Governor enforces daily and monthly USD caps.
* **Observability & Health Checks**:
  * Native health check endpoint at `/health` and readiness check at `/ready`.
  * Integration with LangSmith provides full trace trees, prompt latencies, and token cost attribution.
  * Telemetry sink buffers metrics asynchronously to avoid blocking the request path.

---

## Troubleshooting

### 1. `ModuleNotFoundError: No module named '...'`
* **Cause**: Virtual environment not activated or dependencies out of sync.
* **Fix**: Activate `.venv` (`source .venv/bin/activate` or `.venv\Scripts\Activate.ps1`) and run `pip install -r requirements.txt`.

### 2. `ValueError: Qdrant host URL missing`
* **Cause**: Environment variable `qdrant_host` is not set.
* **Fix**: Ensure `qdrant_host` and `qdrant_api_key` are specified in `backend/.env`.

### 3. `ValueError: API Key for Gemini Embedding service not found`
* **Cause**: Ingestion service cannot locate Google Gemini API key.
* **Fix**: Verify that `gemini_embedding_api_key` is present in `backend/.env`.

### 4. `AWS credentials not available` during document upload
* **Cause**: Missing or incorrect AWS S3 configuration.
* **Fix**: Check `AWS_ACCESS_KEY`, `AWS_SECRET_KEY`, `AWS_REGION`, and `AWS_S3_BUCKET` in `backend/.env` and verify IAM permissions for `s3:PutObject` and `s3:GetObject`.

### 5. CORS Errors when connecting from frontend
* **Cause**: Backend does not allow the frontend origin.
* **Fix**: In `backend/.env`, set `CORS_ORIGINS=http://localhost:3000` (or your production frontend URL).

---

## Contributing

1. Fork the repository on GitHub.
2. Create a feature branch (`git checkout -b feature/your-feature-name`).
3. Follow coding conventions:
   * Python: Follow PEP 8 guidelines and pass `flake8 . --count --select=E9,F63,F7,F82`.
   * JavaScript / React: Follow Next.js best practices and run `npm run lint`.
4. Run all automated tests:
   ```bash
   cd backend
   pytest tests/ -v
   ```
5. Commit your changes with clear, descriptive commit messages.
6. Push to your branch and submit a Pull Request targeting the `develop` or `main` branch.

---

## License

No root license file is currently present in this repository. Note that `client/package.json` specifies `"license": "ISC"`. Please check with the repository maintainers or refer to project terms for licensing terms.

---

## Support / Contact

For issues, bug reports, and feature requests, open an issue in the official GitHub repository:
* **Repository**: [https://github.com/LayasaranP/docIntelligence](https://github.com/LayasaranP/docIntelligence)
* **Issue Tracker**: [https://github.com/LayasaranP/docIntelligence/issues](https://github.com/LayasaranP/docIntelligence/issues)
