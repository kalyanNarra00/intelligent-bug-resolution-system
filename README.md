# Intelligent Bug Resolution System (IBRS)

A **context-aware debugging infrastructure** that deeply understands your codebase — its architecture, dependencies, execution flows, and log patterns — before resolving bugs. Unlike generic AI coding assistants, IBRS builds a persistent knowledge graph of your entire system, enabling precise root cause analysis with full architectural context.

## Core Idea

Traditional debugging is reactive: an error occurs, a developer reads a stack trace, manually traces code, searches for similar issues, and proposes a fix. IBRS inverts this by **building understanding first**.

The system operates as a **six-stage pipeline**:

```
Repo + Logs
    │
    ▼
Context Intelligence Engine (AST + Dependencies + Flow Tracking)
    │
    ▼
Code Knowledge Graph
    │
    ▼
Semantic Retrieval Layer (RAG)
    │
    ▼
Root Cause Reasoning Engine (LLM)
    │
    ▼
Validation Engine
    │
    ▼
Dashboard / API / CLI
```

**Phase 1 — Context Building:** The system scans your repositories, parses code into ASTs, traces every dependency chain, maps execution flows, and correlates log patterns. All of this is stored as a **Code Knowledge Graph** — a living model of your codebase.

**Phase 2 — Intelligent Resolution:** When a bug arrives, the Semantic Retrieval Layer queries the knowledge graph to retrieve only the relevant context (affected functions, dependency paths, related logs, execution flows). This focused context is sent to the LLM, which performs chain-of-thought root cause analysis and generates fix suggestions. The Validation Engine then verifies the fix before surfacing it.

---

## Architecture

```
 ┌──────────────┐   ┌──────────────┐
 │   REPO       │   │    LOGS      │
 │  (source     │   │ (structured, │
 │   code,      │   │  unstructured│
 │   configs)   │   │  stack traces)│
 └──────┬───────┘   └──────┬───────┘
        │                  │
        └────────┬─────────┘
                 ▼
 ┌───────────────────────────────────┐
 │   CONTEXT INTELLIGENCE ENGINE    │
 │                                   │
 │  ┌─────────┐ ┌──────┐ ┌───────┐  │
 │  │  AST    │ │ Dep  │ │ Flow  │  │
 │  │ Parser  │ │Tracer│ │Tracker│  │
 │  │(tree-   │ │(import│ │(call  │  │
 │  │ sitter) │ │ graph,│ │graphs,│  │
 │  │         │ │ pkg   │ │entry  │  │
 │  │         │ │ refs) │ │points)│  │
 │  └────┬────┘ └──┬───┘ └──┬────┘  │
 │       └─────────┼────────┘       │
 └─────────────────┼─────────────────┘
                   ▼
 ┌───────────────────────────────────┐
 │       CODE KNOWLEDGE GRAPH       │
 │                                   │
 │  Nodes: functions, classes,       │
 │         modules, endpoints,       │
 │         log patterns, configs     │
 │                                   │
 │  Edges: calls, imports, inherits, │
 │         triggers, logs_from,      │
 │         depends_on, impacts       │
 │                                   │
 │  Store: Neo4j / NetworkX + PG     │
 └─────────────────┬─────────────────┘
                   ▼
 ┌───────────────────────────────────┐
 │     SEMANTIC RETRIEVAL LAYER     │
 │              (RAG)                │
 │                                   │
 │  ┌───────────┐  ┌─────────────┐  │
 │  │ Embedding │  │ Vector      │  │
 │  │ Generator │──│ Store       │  │
 │  │ (code +   │  │ (ChromaDB / │  │
 │  │  docs +   │  │  pgvector)  │  │
 │  │  logs)    │  │             │  │
 │  └───────────┘  └─────────────┘  │
 │                                   │
 │  ┌───────────────────────────┐   │
 │  │ Context Assembler         │   │
 │  │ - Retrieves relevant code │   │
 │  │   chunks, dependency      │   │
 │  │   paths, execution flows  │   │
 │  │ - Ranks by relevance      │   │
 │  │ - Builds LLM-ready prompt │   │
 │  └───────────────────────────┘   │
 └─────────────────┬─────────────────┘
                   ▼
 ┌───────────────────────────────────┐
 │   ROOT CAUSE REASONING ENGINE    │
 │                                   │
 │  ┌───────────────────────────┐   │
 │  │ LLM Resolver (Claude API) │   │
 │  │ - Chain-of-thought        │   │
 │  │   root cause analysis     │   │
 │  │ - Generates fix patches   │   │
 │  │ - Explains reasoning      │   │
 │  └───────────────────────────┘   │
 │                                   │
 │  ┌───────────────────────────┐   │
 │  │ Severity Classifier       │   │
 │  │ - Critical / High / Med   │   │
 │  │ - Blast radius scoring    │   │
 │  └───────────────────────────┘   │
 └─────────────────┬─────────────────┘
                   ▼
 ┌───────────────────────────────────┐
 │       VALIDATION ENGINE          │
 │                                   │
 │  ┌────────────┐ ┌─────────────┐  │
 │  │ Static     │ │ Test Runner │  │
 │  │ Analysis   │ │ (runs tests │  │
 │  │ (lint,     │ │  against    │  │
 │  │  type      │ │  proposed   │  │
 │  │  check)    │ │  patch)     │  │
 │  └────────────┘ └─────────────┘  │
 │                                   │
 │  ┌────────────┐ ┌─────────────┐  │
 │  │ Secondary  │ │ Confidence  │  │
 │  │ LLM Review │ │ Scorer      │  │
 │  │ (sanity    │ │ (0-100      │  │
 │  │  check)    │ │  rating)    │  │
 │  └────────────┘ └─────────────┘  │
 └─────────────────┬─────────────────┘
                   ▼
 ┌───────────────────────────────────┐
 │          OUTPUT LAYER             │
 │  ┌──────┐  ┌─────┐  ┌────────┐  │
 │  │ REST │  │ CLI │  │ Web    │  │
 │  │ API  │  │     │  │ Dash-  │  │
 │  │      │  │     │  │ board  │  │
 │  └──────┘  └─────┘  └────────┘  │
 └───────────────────────────────────┘
```

---

## Pipeline Stages In Detail

### Stage 1: Context Intelligence Engine

Ingests your repository and logs, building a deep structural understanding.

| Component | What It Does | Key Libraries |
|-----------|-------------|---------------|
| **AST Parser** | Parses source code into abstract syntax trees. Extracts functions, classes, methods, decorators, and their relationships. | `tree-sitter`, `ast` (Python stdlib) |
| **Dependency Tracer** | Builds a full dependency graph — internal imports, external packages, transitive dependencies, circular references. | `importlib`, `pipdeptree`, custom import resolver |
| **Execution Flow Tracker** | Maps call graphs and entry-to-exit paths. Traces how requests flow through the system (e.g., endpoint → service → repository → database). | `pycallgraph2`, static call graph analysis |
| **Log Correlator** | Ingests structured/unstructured logs, extracts patterns, and maps log entries back to specific code paths and functions. | `loguru`, `structlog`, regex pattern matching |

### Stage 2: Code Knowledge Graph

A persistent graph database storing every entity and relationship discovered by the Context Intelligence Engine.

**Node types:**
- `Function`, `Class`, `Module`, `Package`
- `Endpoint` (API routes)
- `LogPattern` (recurring log signatures)
- `Config` (configuration entries)
- `Test` (test functions/classes)

**Edge types:**
- `CALLS` — function A calls function B
- `IMPORTS` — module A imports from module B
- `INHERITS` — class A extends class B
- `DEPENDS_ON` — package-level dependency
- `LOGS_FROM` — log pattern originates from function
- `IMPACTS` — change in A affects B
- `TESTS` — test X covers function Y

### Stage 3: Semantic Retrieval Layer (RAG)

The bridge between the knowledge graph and the LLM. Prevents dumping the entire codebase into the LLM's context window.

1. **Embedding Generator** — converts code chunks, docstrings, log patterns, and graph relationships into vector embeddings
2. **Vector Store** — stores and indexes embeddings for fast similarity search
3. **Context Assembler** — given a bug report/error, retrieves the top-K most relevant code chunks, dependency chains, execution paths, and historical bugs, then assembles them into a structured LLM prompt

### Stage 4: Root Cause Reasoning Engine

Uses the retrieved context to perform chain-of-thought reasoning about the bug.

- Receives a structured prompt with the error + relevant code + dependency graph + execution flow
- Performs multi-step root cause analysis
- Generates code patches with explanations
- Classifies severity and computes blast radius (which modules/endpoints are affected)

### Stage 5: Validation Engine

Verifies that proposed fixes are correct before surfacing them.

- **Static Analysis** — runs linting and type checking on the proposed patch
- **Test Runner** — executes existing test suites against the patched code
- **Secondary LLM Review** — a second LLM pass sanity-checks the reasoning and fix
- **Confidence Scorer** — produces a 0-100 confidence rating; only high-confidence fixes are surfaced

### Stage 6: Output Layer

Delivers results through three interfaces:

- **REST API** — programmatic access for CI/CD integration
- **CLI** — developer-friendly command-line interface for local use
- **Web Dashboard** — visual interface showing bug reports, root cause graphs, fix suggestions, and historical trends

---

## Tech Stack

### Core

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Language | **Python 3.11+** | Primary language for all services |
| Web Framework | **FastAPI** | REST API + WebSocket support |
| Task Queue | **Celery + Redis** | Async processing for repo scanning and LLM calls |
| Database | **PostgreSQL 15+** | Primary data store for bugs, resolutions, metadata |
| Graph Database | **Neo4j** (or NetworkX + PostgreSQL) | Code knowledge graph storage and traversal |
| Vector Store | **ChromaDB** (dev) / **pgvector** (prod) | Embedding storage for RAG retrieval |

### AI / ML

| Component | Technology | Purpose |
|-----------|-----------|---------|
| LLM Provider | **Anthropic Claude API** | Root cause reasoning and fix generation |
| Embeddings | **sentence-transformers** or **OpenAI Embeddings** | Code and log embedding generation |
| Code Parsing | **tree-sitter** | Multi-language AST parsing |
| Static Analysis | **ruff**, **mypy** | Validation of proposed patches |

### Frontend (Optional)

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | **React + TypeScript** | Web dashboard |
| UI Library | **Tailwind CSS + shadcn/ui** | Component styling |
| Graphs | **D3.js** or **Cytoscape.js** | Knowledge graph visualization |

### Infrastructure

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Containerization | **Docker + Docker Compose** | Local development and deployment |
| CI/CD | **GitHub Actions** | Automated testing and deployment |
| Monitoring | **Prometheus + Grafana** | System observability |

---

## Prerequisites

Before building, ensure you have the following installed:

- **Python 3.11+** — [python.org/downloads](https://www.python.org/downloads/)
- **PostgreSQL 15+** — [postgresql.org/download](https://www.postgresql.org/download/)
- **Redis 7+** — [redis.io/download](https://redis.io/download/)
- **Neo4j 5+** (optional, can use NetworkX for local dev) — [neo4j.com/download](https://neo4j.com/download/)
- **Docker & Docker Compose** (recommended) — [docs.docker.com/get-docker](https://docs.docker.com/get-docker/)
- **Node.js 18+** (only if building the dashboard) — [nodejs.org](https://nodejs.org/)
- **Git** — [git-scm.com](https://git-scm.com/)
- **Anthropic API Key** — [console.anthropic.com](https://console.anthropic.com/)

---

## How to Build

### Step 1: Project Setup

```bash
# Clone the repository
git clone https://github.com/your-org/intelligent-bug-resolution-system.git
cd intelligent-bug-resolution-system

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Environment Configuration

```bash
# Copy the example environment file
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# LLM
ANTHROPIC_API_KEY=your-api-key-here
LLM_MODEL=claude-sonnet-4-6

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/ibrs
REDIS_URL=redis://localhost:6379/0

# Graph Database
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-neo4j-password

# Vector Store
CHROMA_PERSIST_DIR=./data/chroma
# Or for pgvector:
# VECTOR_STORE=pgvector

# App
APP_HOST=0.0.0.0
APP_PORT=8000
LOG_LEVEL=info
```

### Step 3: Database Setup

```bash
# Start PostgreSQL and Redis (via Docker)
docker compose up -d postgres redis neo4j

# Run database migrations
alembic upgrade head
```

### Step 4: Build Each Pipeline Stage

Build the system incrementally, stage by stage:

#### 4a. Context Intelligence Engine

```bash
# This is the foundation — build this first
# Located in: src/context_engine/

# Key modules to implement:
#   src/context_engine/ast_parser.py       — tree-sitter integration
#   src/context_engine/dependency_tracer.py — import graph builder
#   src/context_engine/flow_tracker.py      — call graph analysis
#   src/context_engine/log_correlator.py    — log pattern extraction
```

#### 4b. Code Knowledge Graph

```bash
# Located in: src/knowledge_graph/

# Key modules:
#   src/knowledge_graph/graph_builder.py  — constructs the graph from parsed data
#   src/knowledge_graph/graph_store.py    — Neo4j/NetworkX persistence
#   src/knowledge_graph/queries.py        — graph traversal queries
```

#### 4c. Semantic Retrieval Layer

```bash
# Located in: src/retrieval/

# Key modules:
#   src/retrieval/embedder.py           — generates embeddings for code chunks
#   src/retrieval/vector_store.py       — ChromaDB/pgvector interface
#   src/retrieval/context_assembler.py  — builds LLM-ready prompts from retrieved context
```

#### 4d. Root Cause Reasoning Engine

```bash
# Located in: src/reasoning/

# Key modules:
#   src/reasoning/llm_resolver.py       — Claude API integration
#   src/reasoning/prompt_templates.py   — structured prompts for root cause analysis
#   src/reasoning/severity_classifier.py — bug severity and blast radius scoring
```

#### 4e. Validation Engine

```bash
# Located in: src/validation/

# Key modules:
#   src/validation/static_analyzer.py   — runs ruff/mypy on proposed patches
#   src/validation/test_runner.py       — executes test suites against fixes
#   src/validation/llm_reviewer.py      — secondary LLM sanity check
#   src/validation/confidence_scorer.py — aggregates validation signals into a score
```

#### 4f. API and CLI

```bash
# Located in: src/api/ and src/cli/

# Key modules:
#   src/api/main.py        — FastAPI application
#   src/api/routes/bugs.py — bug submission and resolution endpoints
#   src/api/routes/scan.py — repository scanning endpoints
#   src/cli/main.py        — Click/Typer CLI application
```

### Step 5: Run the Application

```bash
# Start the API server
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# In a separate terminal, start the Celery worker
celery -A src.worker worker --loglevel=info

# Scan a repository (CLI)
python -m src.cli.main scan --repo /path/to/your/repo

# Submit a bug for analysis (CLI)
python -m src.cli.main analyze --error "TypeError: NoneType has no attribute 'id'" --repo /path/to/repo

# Or via API
curl -X POST http://localhost:8000/api/v1/bugs \
  -H "Content-Type: application/json" \
  -d '{"error": "TypeError: NoneType has no attribute id", "stack_trace": "...", "repo_path": "/path/to/repo"}'
```

### Step 6: Run with Docker (Alternative)

```bash
# Build and start all services
docker compose up --build

# The API will be available at http://localhost:8000
# The dashboard (if built) at http://localhost:3000
# Neo4j browser at http://localhost:7474
```

---

## Project Structure

```
intelligent-bug-resolution-system/
├── src/
│   ├── context_engine/          # Stage 1: Code intelligence
│   │   ├── ast_parser.py
│   │   ├── dependency_tracer.py
│   │   ├── flow_tracker.py
│   │   └── log_correlator.py
│   ├── knowledge_graph/         # Stage 2: Graph storage
│   │   ├── graph_builder.py
│   │   ├── graph_store.py
│   │   └── queries.py
│   ├── retrieval/               # Stage 3: Semantic RAG layer
│   │   ├── embedder.py
│   │   ├── vector_store.py
│   │   └── context_assembler.py
│   ├── reasoning/               # Stage 4: LLM root cause analysis
│   │   ├── llm_resolver.py
│   │   ├── prompt_templates.py
│   │   └── severity_classifier.py
│   ├── validation/              # Stage 5: Fix verification
│   │   ├── static_analyzer.py
│   │   ├── test_runner.py
│   │   ├── llm_reviewer.py
│   │   └── confidence_scorer.py
│   ├── api/                     # Stage 6: FastAPI server
│   │   ├── main.py
│   │   └── routes/
│   │       ├── bugs.py
│   │       └── scan.py
│   ├── cli/                     # Stage 6: CLI interface
│   │   └── main.py
│   └── worker.py                # Celery async worker
├── dashboard/                   # Optional React frontend
│   ├── src/
│   └── package.json
├── tests/
│   ├── test_context_engine/
│   ├── test_knowledge_graph/
│   ├── test_retrieval/
│   ├── test_reasoning/
│   └── test_validation/
├── migrations/                  # Alembic DB migrations
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

---

## Key Dependencies

```txt
# requirements.txt

# Web Framework
fastapi==0.115.*
uvicorn[standard]==0.34.*
pydantic==2.*

# Database
sqlalchemy==2.*
alembic==1.14.*
psycopg2-binary==2.9.*
asyncpg==0.30.*

# Graph Database
neo4j==5.*
networkx==3.*

# Vector Store / RAG
chromadb==0.6.*
sentence-transformers==3.*

# LLM
anthropic==0.52.*

# Code Parsing
tree-sitter==0.24.*
tree-sitter-python==0.23.*
tree-sitter-javascript==0.23.*
tree-sitter-typescript==0.23.*

# Task Queue
celery[redis]==5.*
redis==5.*

# Static Analysis (Validation)
ruff==0.9.*
mypy==1.14.*

# CLI
typer==0.15.*
rich==13.*

# Utilities
python-dotenv==1.*
structlog==24.*
httpx==0.28.*
```

---

## Build Order (Recommended)

Build the system in this order to get incremental value at each step:

| Phase | What to Build | You Can Do After This |
|-------|--------------|----------------------|
| 1 | Context Intelligence Engine + Knowledge Graph | Scan repos and explore the code graph |
| 2 | Semantic Retrieval Layer | Query the codebase with natural language |
| 3 | Root Cause Reasoning Engine | Submit bugs and get AI-powered root cause analysis |
| 4 | Validation Engine | Get verified, high-confidence fix suggestions |
| 5 | API + CLI | Use the system programmatically and from the terminal |
| 6 | Web Dashboard | Visualize bugs, graphs, and resolution history |

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/repos/scan` | Scan a repository and build its knowledge graph |
| `GET` | `/api/v1/repos/{id}/graph` | Retrieve the code knowledge graph |
| `POST` | `/api/v1/bugs` | Submit a bug for analysis |
| `GET` | `/api/v1/bugs/{id}` | Get bug analysis results and fix suggestions |
| `GET` | `/api/v1/bugs/{id}/impact` | Get blast radius / impacted modules |
| `POST` | `/api/v1/bugs/{id}/validate` | Run validation on a proposed fix |
| `GET` | `/api/v1/health` | Health check |

---

## License

MIT
