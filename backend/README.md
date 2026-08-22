# Document Intelligence Backend

[![Python Version](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Qdrant](https://img.shields.io/badge/Qdrant-Vector%20DB-red.svg?logo=qdrant&logoColor=white)](https://qdrant.tech/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

An enterprise-grade, high-throughput **Document Intelligence & Agentic RAG Platform** powered by FastAPI, Qdrant Vector Database, AWS S3, Upstash Redis, and an enterprise LLM Gateway with multi-agent query orchestration.

---

## 📑 Table of Contents

- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Agentic RAG Pipeline](#-agentic-rag-pipeline)
- [LLM Gateway & Infrastructure](#-llm-gateway--infrastructure)
- [Project Directory Structure](#-project-directory-structure)
- [Prerequisites & Tech Stack](#-prerequisites--tech-stack)
- [Environment Configuration](#-environment-configuration)
- [Installation & Setup](#-installation--setup)
- [Running the Application](#-running-the-application)
- [API Reference](#-api-reference)
- [Testing & Quality Assurance](#-testing--quality-assurance)
- [Production Deployment](#-production-deployment)
- [License](#-license)

---

## 🚀 Key Features

- **Multi-Agent RAG Orchestration**:
  - **Orchestrator Agent**: Decomposes complex user inquiries into optimized sub-queries.
  - **Retrieval Engine**: Performs parallel vector similarity search across Qdrant document collections.
  - **Correction / Assessment Agent**: Evaluates relevance, extracted facts, and factual consistency of retrieved context.
  - **Final Generator Agent**: Synthesizes verified context into accurate, hallucination-free answers.
- **Enterprise LLM Gateway**:
  - Sub-5ms overhead routing with rolling-window **Circuit Breakers** and exponential backoff retries.
  - Distributed **Rate Limiting** (RPM) and **Token Bucket** (TPM) using Upstash Redis.
  - **Budget Governor**: Hard daily/monthly USD spending caps with versioned per-token pricing matrix.
  - **PII Redaction & Rehydration**: AES-128 Fernet encrypted session masking for sensitive data.
  - **Observability & Tracing**: Native LangSmith integration and asynchronous telemetry sink via QStash / Redis Streams.
- **Document Ingestion & Management**:
  - High-performance PDF parsing with PyMuPDF (`fitz`).
  - Automated chunking, vector embedding generation, and Qdrant collection upserting.
  - Scalable S3 raw document persistence with structured metadata tracking.
- **Secure Authentication & Key Management**:
  - User signup and login authentication.
  - Tiered API Key generation, verification, usage tracking, and automated expiration.

---

## 🏛 System Architecture

```
                                  Client Application
                                          │
                                          ▼
                             ┌─────────────────────────┐
                             │   FastAPI Ingress /     │
                             │     CORS Middleware     │
                             └────────────┬────────────┘
                                          │
                  ┌───────────────────────┴───────────────────────┐
                  ▼                                               ▼
      ┌───────────────────────┐                       ┌───────────────────────┐
      │   Auth & API Key API  │                       │   Document & RAG API  │
      └───────────┬───────────┘                       └───────────┬───────────┘
                  │                                               │
                  ▼                                               ▼
      ┌───────────────────────┐                       ┌───────────────────────┐
      │   MongoDB & Upstash   │                       │  AWS S3 & Qdrant DB   │
      │    Rate Limiter       │                       │  Vector Store (3072d) │
      └───────────────────────┘                       └───────────┬───────────┘
                                                                  │
                                                                  ▼
                                                      ┌───────────────────────┐
                                                      │  Agentic RAG Pipeline │
                                                      │ (Orchestrator / Eval) │
                                                      └───────────┬───────────┘
                                                                  │
                                                                  ▼
                                                      ┌───────────────────────┐
                                                      │   LLM Gateway Core    │
                                                      │ (Groq / Gemini / PII) │
                                                      └───────────────────────┘
```

---

## 🤖 Agentic RAG Pipeline

```
  User Query
      │
      ▼
┌─────────────────────────┐
│   Orchestrator Agent    │ ◄── Analyzes query & generates optimized sub-queries
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│   Parallel Retrieval    │ ◄── Vector similarity search against Qdrant collection
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│  Assessment Agent(s)    │ ◄── Validates relevance & extracts factual premises
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│  Final Generator Agent  │ ◄── Synthesizes factual findings into concise natural answer
└────────────┬────────────┘
             │
             ▼
  Verified Answer (+ Async Conversation Logging)
```

---

## ⚡ LLM Gateway & Infrastructure

The built-in LLM Gateway (`llm_gateway/`) provides production-level resilience:

| Capability | Implementation | Purpose |
| :--- | :--- | :--- |
| **Distributed Rate Limiter** | Upstash Redis Sliding Window & Lua scripts | Protects upstream LLMs from burst overages per user/tenant. |
| **Circuit Breaker** | Rolling window error tracker (`CLOSED` / `OPEN` / `HALF_OPEN`) | Prevents cascading failures when upstream model endpoints degrade. |
| **Budget Governor** | Dynamic USD token cost calculator | Enforces hard daily and monthly spending limits. |
| **PII Redaction** | Regex & regex-NER maskers + Fernet Redis cache | Redacts sensitive credentials, emails, and SSNs before sending to third-party LLMs. |
| **Observability** | LangSmith SDK + QStash async telemetry | End-to-end trace correlation and latency tracking. |

---

## 📁 Project Directory Structure

```
backend/
├── agents/                       # Multi-agent system implementations
│   ├── orchestrator_agent.py     # Query decomposition and execution planning
│   ├── correction_agent.py       # Retrieval relevance and correctness grading
│   └── final_generator_agent.py  # Response synthesis and final generation
├── api/                          # FastAPI modular routers
│   ├── delete_user_api_key.py    # Delete API key endpoint
│   ├── generate_apikey.py        # Generate new API key endpoint
│   ├── get_document.py           # Document download/processing endpoint
│   ├── get_file_info.py          # Document metadata retrieval endpoint
│   ├── get_user_keys.py          # List user API keys endpoint
│   ├── register_user.py          # User registration endpoint
│   ├── retrieved_response.py     # Main Agentic RAG query endpoint
│   ├── upload_document.py        # PDF upload and ingestion endpoint
│   └── verify_user.py            # User authentication / login endpoint
├── core/                         # Core configuration and data schemas
│   ├── config.py                 # Qdrant client, models, and environment init
│   ├── logging_config.py         # Standardized rotating logger configuration
│   └── schema.py                 # Pydantic models and data exchange contracts
├── llm_gateway/                  # Resilient LLM Gateway subsystem
│   ├── cache/                    # Semantic and exact match caching
│   ├── config/                   # Strongly typed gateway configuration models
│   ├── cost/                     # Cost calculators and token pricing matrices
│   ├── errors/                   # RFC 7807 problem details and error normalizers
│   ├── middleware/               # Rate limiters, budget governor, PII redactors
│   ├── observability/            # LangSmith tracing and telemetry sinks
│   ├── providers/                # Provider clients (Groq, Google Gemini, OpenAI)
│   └── routing/                  # Circuit breakers and fallback chain router
├── middleware/                   # Shared API middleware (cache, rate limiting)
├── services/                     # Business logic and external service integrations
│   ├── auth/                     # Authentication services (signup, login)
│   ├── chat_service/             # Orchestrated RAG service coordinator
│   ├── document/                 # S3 uploads, file metadata, local staging
│   ├── rag/                      # Ingestion, PDF parsing, embedding, retrieval
│   └── users/                    # User API key lifecycle and validation
├── tests/                        # Comprehensive test suite
│   ├── concurrency/              # Concurrency and thread-safety tests
│   ├── integration/              # Integration and workflow tests
│   ├── performance/              # Latency and throughput benchmarks
│   └── unit/                     # Isolated unit tests
├── main.py                       # Application entry point & router aggregation
├── pyproject.toml                # Project packaging and metadata
├── requirements.txt              # Production dependencies
└── README.md                     # Project documentation
```

---

## 🛠 Prerequisites & Tech Stack

- **Python**: `3.11` or `3.12`
- **Vector Database**: [Qdrant](https://qdrant.tech/) (Cloud or self-hosted)
- **Document Storage**: AWS S3 Bucket
- **Caching & Rate Limiting**: [Upstash Redis](https://upstash.com/)
- **Document DB**: MongoDB (User management, API keys, conversation history)
- **LLM / Embedding Providers**:
  - [Groq API](https://groq.com/) (`qwen/qwen3.6-27b`, `llama-3.3-70b-versatile`)
  - [Google Gemini](https://ai.google.dev/) (`gemini-2.5-flash`, `text-embedding-004`)

---

## ⚙️ Environment Configuration

Create a `.env` file in the root directory:

```env
# Server Configuration
HOST=0.0.0.0
PORT=8000
ENV=development
CORS_ORIGINS=*

# Qdrant Vector Database
qdrant_host=https://your-qdrant-instance.qdrant.io
qdrant_api_key=your_qdrant_api_key

# Model Providers
groq_api_key=gsk_your_groq_api_key
GEMINI_API_KEY=your_gemini_api_key
QWEN_MODEL=qwen/qwen3.6-27b
LLAMA_70B_MODEL=llama-3.3-70b-versatile

# AWS S3 Storage
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_REGION=us-east-1
S3_BUCKET=doc-intelligence-us-east-1

# Upstash Redis & Rate Limiting
UPSTASH_REDIS_REST_URL=https://your-upstash-redis.upstash.io
UPSTASH_REDIS_REST_TOKEN=your_upstash_redis_token

# MongoDB Connection
MONGO_URI=mongodb+srv://<user>:<password>@cluster.mongodb.net/doc_intelligence?retryWrites=true&w=majority

# Optional: LangSmith Observability
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_your_langsmith_key
LANGSMITH_PROJECT=doc-intelligence
```

---

## 📦 Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/your-org/doc_intelligence.git
cd doc_intelligence/backend
```

### 2. Set up virtual environment
Using `venv`:
```bash
python -m venv .venv

# On Linux/macOS:
source .venv/bin/activate

# On Windows:
.venv\Scripts\activate
```

Using `uv` (recommended):
```bash
uv venv
source .venv/bin/activate  # Or .venv\Scripts\activate on Windows
uv pip install -r requirements.txt
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

---

## 🚦 Running the Application

### Development Mode (with hot-reloading)
```bash
python main.py
```
*or using Uvicorn directly:*
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Production Mode (Multi-worker Uvicorn)
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4 --proxy-headers --forwarded-allow-ips='*'
```

The API will be available at `http://localhost:8000`.
- **Interactive OpenAPI Documentation (Swagger)**: `http://localhost:8000/docs`
- **ReDoc Documentation**: `http://localhost:8000/redoc`

---

## 📡 API Reference

### 1. Health & Status

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :---: |
| `GET` | `/` | Service root and metadata | No |
| `GET` | `/health` | Liveness and health check | No |

---

### 2. Authentication

| Method | Endpoint | Description | Request Body / Params |
| :--- | :--- | :--- | :--- |
| `POST` | `/register` | Register a new user | `{"email": "user@example.com", "password": "...", "name": "..."}` |
| `POST` | `/login` | Authenticate user and receive token | `{"email": "user@example.com", "password": "..."}` |

---

### 3. API Key Management

| Method | Endpoint | Description | Headers / Params |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/V1/api-keys/generate` | Generate a new developer API key | `{"api_name": "prod-key", "user_id": "...", "expire_at": "..."}` |
| `GET` | `/api/V1/api-keys/keys/{user_id}` | List API keys for a user | Query params: `limit=10&skip=0` |
| `DELETE` | `/api/v1/api-keys/delete/{api_key_id}` | Revoke / delete an API key | Path param: `api_key_id` |

---

### 4. Document Management & Ingestion

| Method | Endpoint | Description | Request Body / Params |
| :--- | :--- | :--- | :--- |
| `POST` | `/documents/uploads` | Upload PDF, upload to S3, chunk, and ingest into Qdrant | Multipart Form: `file: <binary PDF>` |
| `GET` | `/documents/process/{document_id}` | Download and stage S3 document locally | Path param: `document_id` |
| `GET` | `/api/V1/file_metadata/{user_id}` | Fetch document metadata by user | Path param: `user_id` |

---

### 5. Agentic RAG Retrieval

| Method | Endpoint | Description | Headers & Body |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/V1/retriver/documents` | Execute end-to-end multi-agent RAG workflow | Header: `X-API-KEY: <your-api-key>`<br>Body: `{"prompt": "...", "user_id": "..."}` |

#### Example RAG Request:
```bash
curl -X POST "http://localhost:8000/api/V1/retriver/documents" \
  -H "Content-Type: application/json" \
  -H "X-API-KEY: doc_intel_sec_xxxxxxxxxxxx" \
  -d '{
    "prompt": "What are the contractual termination obligations outlined in section 4?",
    "user_id": "usr_68f4a10c"
  }'
```

---

## 🧪 Testing & Quality Assurance

Run the test suite across all layers:

```bash
# Run all tests
pytest tests/ -v

# Run unit tests only
pytest tests/unit/ -v

# Run integration tests
pytest tests/integration/ -v

# Run concurrency and race-condition tests
pytest tests/concurrency/ -v

# Run performance benchmarks
pytest tests/performance/ -v
```

---

## 🐳 Production Deployment

### Docker Containerization

Create a `Dockerfile`:
```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install system dependencies (e.g. for PyMuPDF / curl)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

Build and run the container:
```bash
docker build -t doc-intelligence-backend:latest .
docker run -d -p 8000:8000 --env-file .env doc-intelligence-backend:latest
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
