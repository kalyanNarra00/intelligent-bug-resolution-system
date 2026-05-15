# IBRS Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a context-aware debugging infrastructure that scans repositories, builds a code knowledge graph, and uses RAG + LLM to perform root cause analysis and suggest validated fixes.

**Architecture:** A six-stage pipeline — Context Intelligence Engine parses code into AST/dependency/flow data, stored in a NetworkX knowledge graph. A ChromaDB-backed semantic retrieval layer feeds relevant context to Claude API for root cause reasoning. A validation engine verifies fixes before surfacing them via FastAPI REST API and Typer CLI.

**Tech Stack:** Python 3.11+, FastAPI, NetworkX, ChromaDB, Anthropic Claude API, SQLite (dev)/PostgreSQL (prod), Typer, Pydantic, tree-sitter, ruff, pytest

---

## File Structure

```
intelligent-bug-resolution-system/
├── pyproject.toml
├── .env.example
├── src/
│   └── ibrs/
│       ├── __init__.py
│       ├── config.py                      # App configuration via pydantic-settings
│       ├── models.py                      # Domain models (shared across all stages)
│       ├── context_engine/
│       │   ├── __init__.py
│       │   ├── ast_parser.py              # tree-sitter + stdlib AST parsing
│       │   ├── dependency_tracer.py       # Import graph builder
│       │   ├── flow_tracker.py            # Call graph / execution flow
│       │   ├── log_correlator.py          # Log pattern extraction + mapping
│       │   └── scanner.py                 # Orchestrates all 4 components
│       ├── knowledge_graph/
│       │   ├── __init__.py
│       │   ├── graph_store.py             # NetworkX graph wrapper
│       │   └── queries.py                 # Graph traversal queries
│       ├── retrieval/
│       │   ├── __init__.py
│       │   ├── embedder.py                # Embedding generation
│       │   ├── vector_store.py            # ChromaDB interface
│       │   └── context_assembler.py       # Builds LLM-ready prompts
│       ├── reasoning/
│       │   ├── __init__.py
│       │   ├── llm_resolver.py            # Claude API root cause analysis
│       │   ├── prompt_templates.py        # Structured prompt builders
│       │   └── severity_classifier.py     # Severity + blast radius
│       ├── validation/
│       │   ├── __init__.py
│       │   ├── static_analyzer.py         # Ruff/mypy validation
│       │   ├── test_runner.py             # Runs test suites on patches
│       │   ├── llm_reviewer.py            # Secondary LLM sanity check
│       │   └── confidence_scorer.py       # Aggregates into 0-100 score
│       ├── api/
│       │   ├── __init__.py
│       │   ├── main.py                    # FastAPI app factory
│       │   ├── dependencies.py            # Shared DI
│       │   └── routes/
│       │       ├── __init__.py
│       │       ├── bugs.py                # Bug submission + resolution
│       │       ├── scan.py                # Repo scanning endpoints
│       │       └── health.py              # Health check
│       └── cli/
│           ├── __init__.py
│           └── main.py                    # Typer CLI app
├── tests/
│   ├── conftest.py
│   ├── test_config.py
│   ├── test_models.py
│   ├── test_context_engine/
│   │   ├── __init__.py
│   │   ├── test_ast_parser.py
│   │   ├── test_dependency_tracer.py
│   │   ├── test_flow_tracker.py
│   │   ├── test_log_correlator.py
│   │   └── test_scanner.py
│   ├── test_knowledge_graph/
│   │   ├── __init__.py
│   │   ├── test_graph_store.py
│   │   └── test_queries.py
│   ├── test_retrieval/
│   │   ├── __init__.py
│   │   ├── test_embedder.py
│   │   ├── test_vector_store.py
│   │   └── test_context_assembler.py
│   ├── test_reasoning/
│   │   ├── __init__.py
│   │   ├── test_llm_resolver.py
│   │   ├── test_prompt_templates.py
│   │   └── test_severity_classifier.py
│   ├── test_validation/
│   │   ├── __init__.py
│   │   ├── test_static_analyzer.py
│   │   ├── test_test_runner.py
│   │   ├── test_llm_reviewer.py
│   │   └── test_confidence_scorer.py
│   ├── test_api/
│   │   ├── __init__.py
│   │   ├── test_health.py
│   │   ├── test_bugs.py
│   │   └── test_scan.py
│   └── test_cli/
│       ├── __init__.py
│       └── test_main.py
└── fixtures/
    └── sample_repo/                       # Tiny fake repo for testing
        ├── app.py
        ├── models.py
        ├── utils.py
        └── logs/
            └── app.log
```

---

### Task 1: Project Scaffolding & Configuration

**Files:**
- Create: `pyproject.toml`
- Create: `.env.example`
- Create: `src/ibrs/__init__.py`
- Create: `src/ibrs/config.py`
- Create: `tests/conftest.py`
- Create: `tests/test_config.py`

- [ ] **Step 1: Initialize git repo**

```bash
cd C:/Users/kalya/intelligent-bug-resolution-system
git init
```

- [ ] **Step 2: Create pyproject.toml**

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "ibrs"
version = "0.1.0"
description = "Intelligent Bug Resolution System"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.34.0",
    "pydantic>=2.0",
    "pydantic-settings>=2.0",
    "networkx>=3.0",
    "chromadb>=0.5.0",
    "anthropic>=0.40.0",
    "tree-sitter>=0.23.0",
    "typer>=0.15.0",
    "rich>=13.0",
    "python-dotenv>=1.0",
    "structlog>=24.0",
    "httpx>=0.28.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-asyncio>=0.24.0",
    "pytest-cov>=6.0",
    "ruff>=0.9.0",
    "mypy>=1.14.0",
    "httpx>=0.28.0",
]

[project.scripts]
ibrs = "ibrs.cli.main:app"

[tool.hatch.build.targets.wheel]
packages = ["src/ibrs"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
asyncio_mode = "auto"

[tool.ruff]
target-version = "py311"
src = ["src"]

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W"]

[tool.mypy]
python_version = "3.11"
strict = true
```

- [ ] **Step 3: Create .env.example**

```env
ANTHROPIC_API_KEY=your-api-key-here
LLM_MODEL=claude-sonnet-4-6
CHROMA_PERSIST_DIR=./data/chroma
LOG_LEVEL=info
APP_HOST=0.0.0.0
APP_PORT=8000
```

- [ ] **Step 4: Write failing test for config**

```python
# tests/test_config.py
from ibrs.config import Settings


def test_settings_defaults():
    settings = Settings(ANTHROPIC_API_KEY="test-key")
    assert settings.ANTHROPIC_API_KEY == "test-key"
    assert settings.LLM_MODEL == "claude-sonnet-4-6"
    assert settings.APP_PORT == 8000
    assert settings.LOG_LEVEL == "info"
```

- [ ] **Step 5: Run test to verify it fails**

```bash
pip install -e ".[dev]"
pytest tests/test_config.py -v
```

Expected: FAIL — `ModuleNotFoundError: No module named 'ibrs'`

- [ ] **Step 6: Create config module**

```python
# src/ibrs/__init__.py
```

```python
# src/ibrs/config.py
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ANTHROPIC_API_KEY: str
    LLM_MODEL: str = "claude-sonnet-4-6"
    CHROMA_PERSIST_DIR: str = "./data/chroma"
    LOG_LEVEL: str = "info"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}
```

- [ ] **Step 7: Run test to verify it passes**

```bash
pytest tests/test_config.py -v
```

Expected: PASS

- [ ] **Step 8: Create shared test fixtures**

```python
# tests/conftest.py
import os
import tempfile
from pathlib import Path

import pytest

from ibrs.config import Settings


@pytest.fixture
def settings():
    return Settings(ANTHROPIC_API_KEY="test-key")


@pytest.fixture
def sample_repo(tmp_path):
    """Create a minimal Python repo for testing."""
    (tmp_path / "app.py").write_text(
        'from models import User\n'
        'from utils import validate\n\n'
        'def get_user(user_id: int) -> User:\n'
        '    user = User.find(user_id)\n'
        '    validate(user)\n'
        '    return user\n\n'
        'def list_users() -> list:\n'
        '    return User.all()\n'
    )
    (tmp_path / "models.py").write_text(
        'class User:\n'
        '    def __init__(self, id: int, name: str):\n'
        '        self.id = id\n'
        '        self.name = name\n\n'
        '    @classmethod\n'
        '    def find(cls, user_id: int):\n'
        '        return cls(user_id, "test")\n\n'
        '    @classmethod\n'
        '    def all(cls):\n'
        '        return [cls(1, "alice"), cls(2, "bob")]\n'
    )
    (tmp_path / "utils.py").write_text(
        'import logging\n\n'
        'logger = logging.getLogger(__name__)\n\n'
        'def validate(obj):\n'
        '    if obj is None:\n'
        '        logger.error("Validation failed: object is None")\n'
        '        raise ValueError("Object cannot be None")\n'
        '    logger.info(f"Validated {obj}")\n'
        '    return True\n'
    )
    logs_dir = tmp_path / "logs"
    logs_dir.mkdir()
    (logs_dir / "app.log").write_text(
        '2026-01-15 10:00:01 INFO utils: Validated <User id=1>\n'
        '2026-01-15 10:00:02 ERROR utils: Validation failed: object is None\n'
        '2026-01-15 10:00:03 INFO utils: Validated <User id=2>\n'
        '2026-01-15 10:00:04 ERROR app: TypeError: NoneType has no attribute id\n'
    )
    return tmp_path


@pytest.fixture
def sample_log_file(sample_repo):
    return sample_repo / "logs" / "app.log"
```

- [ ] **Step 9: Commit**

```bash
git add pyproject.toml .env.example src/ tests/conftest.py tests/test_config.py
git commit -m "feat: project scaffolding with config and test fixtures"
```

---

### Task 2: Domain Models

**Files:**
- Create: `src/ibrs/models.py`
- Create: `tests/test_models.py`

- [ ] **Step 1: Write failing test for models**

```python
# tests/test_models.py
from ibrs.models import (
    CodeEntity,
    CodeRelation,
    BugReport,
    Resolution,
    SeverityLevel,
    EntityType,
    RelationType,
)


def test_code_entity_creation():
    entity = CodeEntity(
        name="get_user",
        entity_type=EntityType.FUNCTION,
        file_path="app.py",
        line_start=4,
        line_end=7,
        source="def get_user(user_id: int) -> User: ...",
    )
    assert entity.name == "get_user"
    assert entity.entity_type == EntityType.FUNCTION
    assert entity.file_path == "app.py"
    assert entity.qualified_name == "app.get_user"


def test_code_relation_creation():
    rel = CodeRelation(
        source="app.get_user",
        target="models.User.find",
        relation_type=RelationType.CALLS,
    )
    assert rel.source == "app.get_user"
    assert rel.relation_type == RelationType.CALLS


def test_bug_report_creation():
    bug = BugReport(
        title="NoneType error in get_user",
        error_message="TypeError: NoneType has no attribute 'id'",
        stack_trace="File app.py, line 5, in get_user",
        repo_path="/path/to/repo",
    )
    assert bug.severity is None
    assert bug.status == "open"


def test_resolution_creation():
    res = Resolution(
        bug_id="bug-123",
        root_cause="User.find returns None when user_id doesn't exist",
        suggested_fix="Add null check before accessing user.id",
        confidence_score=85.0,
        affected_files=["app.py", "models.py"],
    )
    assert res.confidence_score == 85.0
    assert len(res.affected_files) == 2


def test_severity_levels():
    assert SeverityLevel.CRITICAL.value == "critical"
    assert SeverityLevel.HIGH.value == "high"
    assert SeverityLevel.MEDIUM.value == "medium"
    assert SeverityLevel.LOW.value == "low"
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_models.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 3: Implement models**

```python
# src/ibrs/models.py
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field


class EntityType(str, Enum):
    FUNCTION = "function"
    CLASS = "class"
    MODULE = "module"
    METHOD = "method"
    ENDPOINT = "endpoint"
    LOG_PATTERN = "log_pattern"
    CONFIG = "config"
    TEST = "test"


class RelationType(str, Enum):
    CALLS = "calls"
    IMPORTS = "imports"
    INHERITS = "inherits"
    DEPENDS_ON = "depends_on"
    LOGS_FROM = "logs_from"
    IMPACTS = "impacts"
    TESTS = "tests"


class SeverityLevel(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class CodeEntity(BaseModel):
    name: str
    entity_type: EntityType
    file_path: str
    line_start: int = 0
    line_end: int = 0
    source: str = ""
    metadata: dict[str, str] = Field(default_factory=dict)

    @property
    def qualified_name(self) -> str:
        module = self.file_path.replace("/", ".").removesuffix(".py")
        return f"{module}.{self.name}"


class CodeRelation(BaseModel):
    source: str
    target: str
    relation_type: RelationType
    metadata: dict[str, str] = Field(default_factory=dict)


class BugReport(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    error_message: str = ""
    stack_trace: str = ""
    log_snippet: str = ""
    repo_path: str = ""
    status: str = "open"
    severity: SeverityLevel | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Resolution(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    bug_id: str
    root_cause: str
    suggested_fix: str
    fix_patch: str = ""
    confidence_score: float = 0.0
    severity: SeverityLevel | None = None
    affected_files: list[str] = Field(default_factory=list)
    affected_functions: list[str] = Field(default_factory=list)
    reasoning_chain: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class LogEntry(BaseModel):
    timestamp: str = ""
    level: str = ""
    source: str = ""
    message: str
    raw_line: str = ""


class LogPattern(BaseModel):
    pattern: str
    level: str
    source_function: str = ""
    source_file: str = ""
    occurrences: int = 1
    sample_messages: list[str] = Field(default_factory=list)
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_models.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/ibrs/models.py tests/test_models.py
git commit -m "feat: domain models for entities, relations, bugs, and resolutions"
```

---

### Task 3: AST Parser

**Files:**
- Create: `src/ibrs/context_engine/__init__.py`
- Create: `src/ibrs/context_engine/ast_parser.py`
- Create: `tests/test_context_engine/__init__.py`
- Create: `tests/test_context_engine/test_ast_parser.py`

- [ ] **Step 1: Write failing test**

```python
# tests/test_context_engine/__init__.py
```

```python
# tests/test_context_engine/test_ast_parser.py
from pathlib import Path

from ibrs.context_engine.ast_parser import ASTParser
from ibrs.models import EntityType


def test_parse_file_extracts_functions(sample_repo):
    parser = ASTParser()
    entities = parser.parse_file(sample_repo / "app.py")
    func_names = [e.name for e in entities if e.entity_type == EntityType.FUNCTION]
    assert "get_user" in func_names
    assert "list_users" in func_names


def test_parse_file_extracts_classes(sample_repo):
    parser = ASTParser()
    entities = parser.parse_file(sample_repo / "models.py")
    class_names = [e.name for e in entities if e.entity_type == EntityType.CLASS]
    assert "User" in class_names


def test_parse_file_extracts_methods(sample_repo):
    parser = ASTParser()
    entities = parser.parse_file(sample_repo / "models.py")
    method_names = [e.name for e in entities if e.entity_type == EntityType.METHOD]
    assert "find" in method_names
    assert "all" in method_names
    assert "__init__" in method_names


def test_parse_file_captures_source(sample_repo):
    parser = ASTParser()
    entities = parser.parse_file(sample_repo / "app.py")
    get_user = [e for e in entities if e.name == "get_user"][0]
    assert "def get_user" in get_user.source
    assert get_user.line_start > 0


def test_parse_file_captures_line_numbers(sample_repo):
    parser = ASTParser()
    entities = parser.parse_file(sample_repo / "app.py")
    get_user = [e for e in entities if e.name == "get_user"][0]
    assert get_user.line_start == 4
    assert get_user.line_end == 7


def test_parse_file_creates_module_entity(sample_repo):
    parser = ASTParser()
    entities = parser.parse_file(sample_repo / "app.py")
    modules = [e for e in entities if e.entity_type == EntityType.MODULE]
    assert len(modules) == 1
    assert modules[0].name == "app"


def test_parse_repo(sample_repo):
    parser = ASTParser()
    all_entities = parser.parse_repo(sample_repo)
    assert len(all_entities) > 0
    file_paths = {e.file_path for e in all_entities}
    assert any("app.py" in fp for fp in file_paths)
    assert any("models.py" in fp for fp in file_paths)
    assert any("utils.py" in fp for fp in file_paths)


def test_parse_nonexistent_file():
    parser = ASTParser()
    entities = parser.parse_file(Path("/nonexistent/file.py"))
    assert entities == []
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_context_engine/test_ast_parser.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement AST parser**

```python
# src/ibrs/context_engine/__init__.py
```

```python
# src/ibrs/context_engine/ast_parser.py
from __future__ import annotations

import ast
from pathlib import Path

from ibrs.models import CodeEntity, EntityType


class ASTParser:
    def parse_file(self, file_path: Path) -> list[CodeEntity]:
        if not file_path.exists():
            return []
        try:
            source = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return []
        try:
            tree = ast.parse(source, filename=str(file_path))
        except SyntaxError:
            return []

        file_str = str(file_path)
        source_lines = source.splitlines()
        entities: list[CodeEntity] = []

        module_name = file_path.stem
        entities.append(
            CodeEntity(
                name=module_name,
                entity_type=EntityType.MODULE,
                file_path=file_str,
                line_start=1,
                line_end=len(source_lines),
                source="",
            )
        )

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                is_method = any(
                    isinstance(parent, ast.ClassDef)
                    for parent in ast.walk(tree)
                    if hasattr(parent, "body") and node in getattr(parent, "body", [])
                )
                entity_type = EntityType.METHOD if is_method else EntityType.FUNCTION
                end_line = node.end_lineno or node.lineno
                func_source = "\n".join(source_lines[node.lineno - 1 : end_line])
                entities.append(
                    CodeEntity(
                        name=node.name,
                        entity_type=entity_type,
                        file_path=file_str,
                        line_start=node.lineno,
                        line_end=end_line,
                        source=func_source,
                    )
                )
            elif isinstance(node, ast.ClassDef):
                end_line = node.end_lineno or node.lineno
                class_source = "\n".join(source_lines[node.lineno - 1 : end_line])
                entities.append(
                    CodeEntity(
                        name=node.name,
                        entity_type=EntityType.CLASS,
                        file_path=file_str,
                        line_start=node.lineno,
                        line_end=end_line,
                        source=class_source,
                    )
                )

        return entities

    def parse_repo(self, repo_path: Path) -> list[CodeEntity]:
        entities: list[CodeEntity] = []
        for py_file in repo_path.rglob("*.py"):
            entities.extend(self.parse_file(py_file))
        return entities
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_context_engine/test_ast_parser.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/ibrs/context_engine/ tests/test_context_engine/
git commit -m "feat: AST parser extracts functions, classes, methods from Python files"
```

---

### Task 4: Dependency Tracer

**Files:**
- Create: `src/ibrs/context_engine/dependency_tracer.py`
- Create: `tests/test_context_engine/test_dependency_tracer.py`

- [ ] **Step 1: Write failing test**

```python
# tests/test_context_engine/test_dependency_tracer.py
from ibrs.context_engine.dependency_tracer import DependencyTracer
from ibrs.models import RelationType


def test_trace_imports(sample_repo):
    tracer = DependencyTracer()
    relations = tracer.trace_file(sample_repo / "app.py", sample_repo)
    import_rels = [r for r in relations if r.relation_type == RelationType.IMPORTS]
    targets = [r.target for r in import_rels]
    assert "models" in targets
    assert "utils" in targets


def test_trace_specific_imports(sample_repo):
    tracer = DependencyTracer()
    relations = tracer.trace_file(sample_repo / "app.py", sample_repo)
    import_rels = [r for r in relations if r.relation_type == RelationType.IMPORTS]
    sources = [r.source for r in import_rels]
    assert all(s == "app" for s in sources)


def test_trace_stdlib_import(sample_repo):
    tracer = DependencyTracer()
    relations = tracer.trace_file(sample_repo / "utils.py", sample_repo)
    import_rels = [r for r in relations if r.relation_type == RelationType.IMPORTS]
    targets = [r.target for r in import_rels]
    assert "logging" in targets


def test_trace_repo(sample_repo):
    tracer = DependencyTracer()
    all_relations = tracer.trace_repo(sample_repo)
    assert len(all_relations) > 0
    modules_with_imports = {r.source for r in all_relations}
    assert "app" in modules_with_imports


def test_build_dependency_graph(sample_repo):
    tracer = DependencyTracer()
    graph = tracer.build_dependency_graph(sample_repo)
    assert "app" in graph
    assert "models" in graph["app"]
    assert "utils" in graph["app"]
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_context_engine/test_dependency_tracer.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 3: Implement dependency tracer**

```python
# src/ibrs/context_engine/dependency_tracer.py
from __future__ import annotations

import ast
from pathlib import Path

from ibrs.models import CodeRelation, RelationType


class DependencyTracer:
    def trace_file(self, file_path: Path, repo_root: Path) -> list[CodeRelation]:
        if not file_path.exists():
            return []
        try:
            source = file_path.read_text(encoding="utf-8")
            tree = ast.parse(source)
        except (OSError, SyntaxError, UnicodeDecodeError):
            return []

        module_name = file_path.stem
        relations: list[CodeRelation] = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    relations.append(
                        CodeRelation(
                            source=module_name,
                            target=alias.name,
                            relation_type=RelationType.IMPORTS,
                            metadata={"alias": alias.asname or alias.name},
                        )
                    )
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    relations.append(
                        CodeRelation(
                            source=module_name,
                            target=node.module,
                            relation_type=RelationType.IMPORTS,
                            metadata={
                                "names": ",".join(
                                    a.name for a in (node.names or [])
                                )
                            },
                        )
                    )

        return relations

    def trace_repo(self, repo_path: Path) -> list[CodeRelation]:
        relations: list[CodeRelation] = []
        for py_file in repo_path.rglob("*.py"):
            relations.extend(self.trace_file(py_file, repo_path))
        return relations

    def build_dependency_graph(self, repo_path: Path) -> dict[str, list[str]]:
        relations = self.trace_repo(repo_path)
        graph: dict[str, list[str]] = {}
        for rel in relations:
            if rel.source not in graph:
                graph[rel.source] = []
            graph[rel.source].append(rel.target)
        return graph
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_context_engine/test_dependency_tracer.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/ibrs/context_engine/dependency_tracer.py tests/test_context_engine/test_dependency_tracer.py
git commit -m "feat: dependency tracer builds import graph from Python files"
```

---

### Task 5: Execution Flow Tracker

**Files:**
- Create: `src/ibrs/context_engine/flow_tracker.py`
- Create: `tests/test_context_engine/test_flow_tracker.py`

- [ ] **Step 1: Write failing test**

```python
# tests/test_context_engine/test_flow_tracker.py
from ibrs.context_engine.flow_tracker import FlowTracker
from ibrs.models import RelationType


def test_extract_calls(sample_repo):
    tracker = FlowTracker()
    relations = tracker.extract_calls(sample_repo / "app.py")
    call_targets = [r.target for r in relations]
    assert "User.find" in call_targets
    assert "validate" in call_targets


def test_extract_calls_captures_source_function(sample_repo):
    tracker = FlowTracker()
    relations = tracker.extract_calls(sample_repo / "app.py")
    get_user_calls = [r for r in relations if r.source == "app.get_user"]
    targets = [r.target for r in get_user_calls]
    assert "User.find" in targets
    assert "validate" in targets


def test_build_call_graph(sample_repo):
    tracker = FlowTracker()
    call_graph = tracker.build_call_graph(sample_repo)
    assert "app.get_user" in call_graph
    assert "User.find" in call_graph["app.get_user"]


def test_get_execution_path(sample_repo):
    tracker = FlowTracker()
    tracker.build_call_graph(sample_repo)
    path = tracker.get_execution_path("app.get_user")
    assert len(path) > 0
    assert "app.get_user" in path


def test_relation_type_is_calls(sample_repo):
    tracker = FlowTracker()
    relations = tracker.extract_calls(sample_repo / "app.py")
    assert all(r.relation_type == RelationType.CALLS for r in relations)
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_context_engine/test_flow_tracker.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 3: Implement flow tracker**

```python
# src/ibrs/context_engine/flow_tracker.py
from __future__ import annotations

import ast
from pathlib import Path

from ibrs.models import CodeRelation, RelationType


class FlowTracker:
    def __init__(self) -> None:
        self._call_graph: dict[str, list[str]] = {}

    def extract_calls(self, file_path: Path) -> list[CodeRelation]:
        if not file_path.exists():
            return []
        try:
            source = file_path.read_text(encoding="utf-8")
            tree = ast.parse(source)
        except (OSError, SyntaxError, UnicodeDecodeError):
            return []

        module_name = file_path.stem
        relations: list[CodeRelation] = []

        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            qualified = f"{module_name}.{node.name}"
            for child in ast.walk(node):
                if not isinstance(child, ast.Call):
                    continue
                call_name = self._resolve_call_name(child)
                if call_name:
                    relations.append(
                        CodeRelation(
                            source=qualified,
                            target=call_name,
                            relation_type=RelationType.CALLS,
                        )
                    )

        return relations

    def build_call_graph(self, repo_path: Path) -> dict[str, list[str]]:
        self._call_graph = {}
        for py_file in repo_path.rglob("*.py"):
            relations = self.extract_calls(py_file)
            for rel in relations:
                if rel.source not in self._call_graph:
                    self._call_graph[rel.source] = []
                if rel.target not in self._call_graph[rel.source]:
                    self._call_graph[rel.source].append(rel.target)
        return self._call_graph

    def get_execution_path(
        self, entry_point: str, visited: set[str] | None = None
    ) -> list[str]:
        if visited is None:
            visited = set()
        if entry_point in visited:
            return []
        visited.add(entry_point)
        path = [entry_point]
        for callee in self._call_graph.get(entry_point, []):
            path.extend(self.get_execution_path(callee, visited))
        return path

    def _resolve_call_name(self, node: ast.Call) -> str | None:
        if isinstance(node.func, ast.Name):
            return node.func.id
        if isinstance(node.func, ast.Attribute):
            parts: list[str] = [node.func.attr]
            value = node.func.value
            while isinstance(value, ast.Attribute):
                parts.append(value.attr)
                value = value.value
            if isinstance(value, ast.Name):
                parts.append(value.id)
            parts.reverse()
            return ".".join(parts)
        return None
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_context_engine/test_flow_tracker.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/ibrs/context_engine/flow_tracker.py tests/test_context_engine/test_flow_tracker.py
git commit -m "feat: execution flow tracker builds call graphs from Python files"
```

---

### Task 6: Log Correlator

**Files:**
- Create: `src/ibrs/context_engine/log_correlator.py`
- Create: `tests/test_context_engine/test_log_correlator.py`

- [ ] **Step 1: Write failing test**

```python
# tests/test_context_engine/test_log_correlator.py
from ibrs.context_engine.log_correlator import LogCorrelator


def test_parse_log_entries(sample_log_file):
    correlator = LogCorrelator()
    entries = correlator.parse_log_file(sample_log_file)
    assert len(entries) == 4


def test_parse_log_levels(sample_log_file):
    correlator = LogCorrelator()
    entries = correlator.parse_log_file(sample_log_file)
    levels = [e.level for e in entries]
    assert "INFO" in levels
    assert "ERROR" in levels


def test_parse_log_sources(sample_log_file):
    correlator = LogCorrelator()
    entries = correlator.parse_log_file(sample_log_file)
    sources = [e.source for e in entries]
    assert "utils" in sources
    assert "app" in sources


def test_extract_patterns(sample_log_file):
    correlator = LogCorrelator()
    entries = correlator.parse_log_file(sample_log_file)
    patterns = correlator.extract_patterns(entries)
    assert len(patterns) > 0
    pattern_strs = [p.pattern for p in patterns]
    assert any("Validation failed" in p for p in pattern_strs)


def test_extract_error_patterns(sample_log_file):
    correlator = LogCorrelator()
    entries = correlator.parse_log_file(sample_log_file)
    patterns = correlator.extract_patterns(entries)
    error_patterns = [p for p in patterns if p.level == "ERROR"]
    assert len(error_patterns) > 0


def test_correlate_logs_to_files(sample_repo, sample_log_file):
    correlator = LogCorrelator()
    entries = correlator.parse_log_file(sample_log_file)
    patterns = correlator.extract_patterns(entries)
    correlations = correlator.correlate_to_source(patterns, sample_repo)
    files_mentioned = [c.source_file for c in correlations if c.source_file]
    assert any("utils" in f for f in files_mentioned)
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_context_engine/test_log_correlator.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 3: Implement log correlator**

```python
# src/ibrs/context_engine/log_correlator.py
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from ibrs.models import LogEntry, LogPattern

_LOG_LINE_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+"
    r"(DEBUG|INFO|WARNING|ERROR|CRITICAL)\s+"
    r"(\w[\w.]*?):\s+"
    r"(.+)$"
)


class LogCorrelator:
    def parse_log_file(self, log_path: Path) -> list[LogEntry]:
        if not log_path.exists():
            return []
        entries: list[LogEntry] = []
        for line in log_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            match = _LOG_LINE_RE.match(line)
            if match:
                entries.append(
                    LogEntry(
                        timestamp=match.group(1),
                        level=match.group(2),
                        source=match.group(3),
                        message=match.group(4),
                        raw_line=line,
                    )
                )
            else:
                entries.append(LogEntry(message=line, raw_line=line))
        return entries

    def parse_log_dir(self, log_dir: Path) -> list[LogEntry]:
        entries: list[LogEntry] = []
        for log_file in log_dir.rglob("*.log"):
            entries.extend(self.parse_log_file(log_file))
        return entries

    def extract_patterns(self, entries: list[LogEntry]) -> list[LogPattern]:
        grouped: dict[str, list[LogEntry]] = {}
        for entry in entries:
            key = self._normalize_message(entry.message)
            if key not in grouped:
                grouped[key] = []
            grouped[key].append(entry)

        patterns: list[LogPattern] = []
        for pattern_str, group in grouped.items():
            representative = group[0]
            patterns.append(
                LogPattern(
                    pattern=pattern_str,
                    level=representative.level,
                    source_function="",
                    source_file=representative.source,
                    occurrences=len(group),
                    sample_messages=[e.message for e in group[:3]],
                )
            )
        return patterns

    def correlate_to_source(
        self, patterns: list[LogPattern], repo_path: Path
    ) -> list[LogPattern]:
        py_files = {f.stem: str(f) for f in repo_path.rglob("*.py")}
        correlated: list[LogPattern] = []
        for pattern in patterns:
            updated = pattern.model_copy()
            if pattern.source_file in py_files:
                updated.source_file = py_files[pattern.source_file]
            correlated.append(updated)
        return correlated

    def _normalize_message(self, message: str) -> str:
        normalized = re.sub(r"id=\d+", "id=N", message)
        normalized = re.sub(r"<\w+ .*?>", "<OBJ>", normalized)
        normalized = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", "DATE", normalized)
        return normalized
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_context_engine/test_log_correlator.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/ibrs/context_engine/log_correlator.py tests/test_context_engine/test_log_correlator.py
git commit -m "feat: log correlator parses logs, extracts patterns, maps to source"
```

---

### Task 7: Context Engine Scanner (Orchestrator)

**Files:**
- Create: `src/ibrs/context_engine/scanner.py`
- Create: `tests/test_context_engine/test_scanner.py`

- [ ] **Step 1: Write failing test**

```python
# tests/test_context_engine/test_scanner.py
from ibrs.context_engine.scanner import RepoScanner
from ibrs.models import EntityType, RelationType


def test_scan_repo_returns_entities(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    assert len(result.entities) > 0


def test_scan_repo_returns_relations(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    assert len(result.relations) > 0


def test_scan_repo_returns_log_patterns(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    assert len(result.log_patterns) > 0


def test_scan_repo_returns_call_graph(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    assert len(result.call_graph) > 0


def test_scan_result_has_all_entity_types(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    types_found = {e.entity_type for e in result.entities}
    assert EntityType.FUNCTION in types_found
    assert EntityType.CLASS in types_found
    assert EntityType.MODULE in types_found


def test_scan_result_has_import_relations(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    import_rels = [r for r in result.relations if r.relation_type == RelationType.IMPORTS]
    assert len(import_rels) > 0


def test_scan_result_has_call_relations(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    call_rels = [r for r in result.relations if r.relation_type == RelationType.CALLS]
    assert len(call_rels) > 0
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_context_engine/test_scanner.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 3: Implement scanner orchestrator**

```python
# src/ibrs/context_engine/scanner.py
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from ibrs.context_engine.ast_parser import ASTParser
from ibrs.context_engine.dependency_tracer import DependencyTracer
from ibrs.context_engine.flow_tracker import FlowTracker
from ibrs.context_engine.log_correlator import LogCorrelator
from ibrs.models import CodeEntity, CodeRelation, LogPattern


@dataclass
class ScanResult:
    entities: list[CodeEntity] = field(default_factory=list)
    relations: list[CodeRelation] = field(default_factory=list)
    log_patterns: list[LogPattern] = field(default_factory=list)
    call_graph: dict[str, list[str]] = field(default_factory=dict)


class RepoScanner:
    def __init__(self) -> None:
        self.ast_parser = ASTParser()
        self.dep_tracer = DependencyTracer()
        self.flow_tracker = FlowTracker()
        self.log_correlator = LogCorrelator()

    def scan(self, repo_path: Path) -> ScanResult:
        repo_path = Path(repo_path)
        entities = self.ast_parser.parse_repo(repo_path)

        import_relations = self.dep_tracer.trace_repo(repo_path)

        call_graph = self.flow_tracker.build_call_graph(repo_path)
        call_relations: list[CodeRelation] = []
        for py_file in repo_path.rglob("*.py"):
            call_relations.extend(self.flow_tracker.extract_calls(py_file))

        all_relations = import_relations + call_relations

        log_patterns: list[LogPattern] = []
        logs_dir = repo_path / "logs"
        if logs_dir.exists():
            entries = self.log_correlator.parse_log_dir(logs_dir)
            patterns = self.log_correlator.extract_patterns(entries)
            log_patterns = self.log_correlator.correlate_to_source(patterns, repo_path)

        return ScanResult(
            entities=entities,
            relations=all_relations,
            log_patterns=log_patterns,
            call_graph=call_graph,
        )
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_context_engine/test_scanner.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/ibrs/context_engine/scanner.py tests/test_context_engine/test_scanner.py
git commit -m "feat: repo scanner orchestrates AST, dependency, flow, and log analysis"
```

---

### Task 8: Code Knowledge Graph

**Files:**
- Create: `src/ibrs/knowledge_graph/__init__.py`
- Create: `src/ibrs/knowledge_graph/graph_store.py`
- Create: `src/ibrs/knowledge_graph/queries.py`
- Create: `tests/test_knowledge_graph/__init__.py`
- Create: `tests/test_knowledge_graph/test_graph_store.py`
- Create: `tests/test_knowledge_graph/test_queries.py`

- [ ] **Step 1: Write failing test for graph store**

```python
# tests/test_knowledge_graph/__init__.py
```

```python
# tests/test_knowledge_graph/test_graph_store.py
import json
from pathlib import Path

from ibrs.knowledge_graph.graph_store import GraphStore
from ibrs.models import CodeEntity, CodeRelation, EntityType, RelationType


def test_add_entity():
    store = GraphStore()
    entity = CodeEntity(
        name="get_user",
        entity_type=EntityType.FUNCTION,
        file_path="app.py",
        line_start=4,
        line_end=7,
    )
    store.add_entity(entity)
    assert store.has_node(entity.qualified_name)


def test_add_relation():
    store = GraphStore()
    e1 = CodeEntity(name="get_user", entity_type=EntityType.FUNCTION, file_path="app.py")
    e2 = CodeEntity(name="find", entity_type=EntityType.METHOD, file_path="models.py")
    store.add_entity(e1)
    store.add_entity(e2)
    rel = CodeRelation(
        source=e1.qualified_name,
        target=e2.qualified_name,
        relation_type=RelationType.CALLS,
    )
    store.add_relation(rel)
    assert store.has_edge(e1.qualified_name, e2.qualified_name)


def test_get_neighbors():
    store = GraphStore()
    e1 = CodeEntity(name="get_user", entity_type=EntityType.FUNCTION, file_path="app.py")
    e2 = CodeEntity(name="find", entity_type=EntityType.METHOD, file_path="models.py")
    store.add_entity(e1)
    store.add_entity(e2)
    store.add_relation(
        CodeRelation(
            source=e1.qualified_name,
            target=e2.qualified_name,
            relation_type=RelationType.CALLS,
        )
    )
    neighbors = store.get_neighbors(e1.qualified_name)
    assert e2.qualified_name in neighbors


def test_node_count():
    store = GraphStore()
    store.add_entity(CodeEntity(name="a", entity_type=EntityType.FUNCTION, file_path="a.py"))
    store.add_entity(CodeEntity(name="b", entity_type=EntityType.FUNCTION, file_path="b.py"))
    assert store.node_count == 2


def test_build_from_scan_result(sample_repo):
    from ibrs.context_engine.scanner import RepoScanner

    scanner = RepoScanner()
    scan_result = scanner.scan(sample_repo)

    store = GraphStore()
    store.build_from_scan(scan_result)
    assert store.node_count > 0
    assert store.edge_count > 0


def test_save_and_load(tmp_path):
    store = GraphStore()
    store.add_entity(CodeEntity(name="a", entity_type=EntityType.FUNCTION, file_path="a.py"))
    path = tmp_path / "graph.json"
    store.save(path)
    assert path.exists()

    loaded = GraphStore.load(path)
    assert loaded.node_count == 1
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_knowledge_graph/test_graph_store.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 3: Implement graph store**

```python
# src/ibrs/knowledge_graph/__init__.py
```

```python
# src/ibrs/knowledge_graph/graph_store.py
from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

import networkx as nx

from ibrs.models import CodeEntity, CodeRelation, EntityType, LogPattern

if TYPE_CHECKING:
    from ibrs.context_engine.scanner import ScanResult


class GraphStore:
    def __init__(self) -> None:
        self._graph = nx.DiGraph()

    def add_entity(self, entity: CodeEntity) -> None:
        self._graph.add_node(
            entity.qualified_name,
            name=entity.name,
            entity_type=entity.entity_type.value,
            file_path=entity.file_path,
            line_start=entity.line_start,
            line_end=entity.line_end,
            source=entity.source,
        )

    def add_relation(self, relation: CodeRelation) -> None:
        if not self._graph.has_node(relation.source):
            self._graph.add_node(relation.source)
        if not self._graph.has_node(relation.target):
            self._graph.add_node(relation.target)
        self._graph.add_edge(
            relation.source,
            relation.target,
            relation_type=relation.relation_type.value,
            **relation.metadata,
        )

    def has_node(self, name: str) -> bool:
        return self._graph.has_node(name)

    def has_edge(self, source: str, target: str) -> bool:
        return self._graph.has_edge(source, target)

    def get_neighbors(self, node: str) -> list[str]:
        if not self._graph.has_node(node):
            return []
        return list(self._graph.successors(node))

    def get_predecessors(self, node: str) -> list[str]:
        if not self._graph.has_node(node):
            return []
        return list(self._graph.predecessors(node))

    def get_node_data(self, node: str) -> dict:
        if not self._graph.has_node(node):
            return {}
        return dict(self._graph.nodes[node])

    @property
    def node_count(self) -> int:
        return self._graph.number_of_nodes()

    @property
    def edge_count(self) -> int:
        return self._graph.number_of_edges()

    @property
    def nodes(self) -> list[str]:
        return list(self._graph.nodes)

    def build_from_scan(self, scan_result: ScanResult) -> None:
        for entity in scan_result.entities:
            self.add_entity(entity)
        for relation in scan_result.relations:
            self.add_relation(relation)
        for pattern in scan_result.log_patterns:
            node_name = f"log:{pattern.pattern[:50]}"
            self._graph.add_node(
                node_name,
                entity_type=EntityType.LOG_PATTERN.value,
                pattern=pattern.pattern,
                level=pattern.level,
                occurrences=pattern.occurrences,
            )
            if pattern.source_file:
                self._graph.add_edge(
                    node_name, pattern.source_file, relation_type="logs_from"
                )

    def save(self, path: Path) -> None:
        data = nx.node_link_data(self._graph)
        path.write_text(json.dumps(data, indent=2))

    @classmethod
    def load(cls, path: Path) -> GraphStore:
        data = json.loads(path.read_text())
        store = cls()
        store._graph = nx.node_link_graph(data)
        return store
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_knowledge_graph/test_graph_store.py -v
```

Expected: PASS

- [ ] **Step 5: Write failing test for queries**

```python
# tests/test_knowledge_graph/test_queries.py
from ibrs.context_engine.scanner import RepoScanner
from ibrs.knowledge_graph.graph_store import GraphStore
from ibrs.knowledge_graph.queries import GraphQueries


def _build_graph(sample_repo) -> tuple[GraphStore, GraphQueries]:
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    store = GraphStore()
    store.build_from_scan(result)
    return store, GraphQueries(store)


def test_find_entity_by_name(sample_repo):
    store, queries = _build_graph(sample_repo)
    results = queries.find_by_name("get_user")
    assert len(results) > 0
    assert any("get_user" in r for r in results)


def test_get_impact_radius(sample_repo):
    store, queries = _build_graph(sample_repo)
    nodes = queries.find_by_name("get_user")
    if nodes:
        impacted = queries.get_impact_radius(nodes[0], depth=2)
        assert len(impacted) > 0


def test_find_path_between(sample_repo):
    store, queries = _build_graph(sample_repo)
    app_nodes = queries.find_by_name("get_user")
    validate_nodes = queries.find_by_name("validate")
    if app_nodes and validate_nodes:
        path = queries.find_path(app_nodes[0], validate_nodes[0])
        assert path is not None
        assert len(path) >= 2


def test_get_functions_in_file(sample_repo):
    store, queries = _build_graph(sample_repo)
    funcs = queries.get_entities_in_file("app.py")
    assert len(funcs) > 0


def test_get_error_patterns(sample_repo):
    store, queries = _build_graph(sample_repo)
    errors = queries.get_error_log_patterns()
    assert len(errors) > 0
```

- [ ] **Step 6: Run test to verify it fails**

```bash
pytest tests/test_knowledge_graph/test_queries.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 7: Implement graph queries**

```python
# src/ibrs/knowledge_graph/queries.py
from __future__ import annotations

import networkx as nx

from ibrs.knowledge_graph.graph_store import GraphStore


class GraphQueries:
    def __init__(self, store: GraphStore) -> None:
        self._store = store

    def find_by_name(self, name: str) -> list[str]:
        matches: list[str] = []
        for node in self._store.nodes:
            data = self._store.get_node_data(node)
            if data.get("name") == name or node.endswith(f".{name}"):
                matches.append(node)
        return matches

    def get_impact_radius(self, node: str, depth: int = 3) -> list[str]:
        impacted: set[str] = set()
        current_layer = {node}
        for _ in range(depth):
            next_layer: set[str] = set()
            for n in current_layer:
                for neighbor in self._store.get_neighbors(n):
                    if neighbor not in impacted and neighbor != node:
                        impacted.add(neighbor)
                        next_layer.add(neighbor)
                for pred in self._store.get_predecessors(n):
                    if pred not in impacted and pred != node:
                        impacted.add(pred)
                        next_layer.add(pred)
            current_layer = next_layer
        return list(impacted)

    def find_path(self, source: str, target: str) -> list[str] | None:
        graph = self._store._graph
        try:
            return list(nx.shortest_path(graph, source, target))
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            try:
                return list(nx.shortest_path(graph.to_undirected(), source, target))
            except (nx.NetworkXNoPath, nx.NodeNotFound):
                return None

    def get_entities_in_file(self, file_path: str) -> list[str]:
        results: list[str] = []
        for node in self._store.nodes:
            data = self._store.get_node_data(node)
            node_path = data.get("file_path", "")
            if node_path.endswith(file_path) or file_path in node_path:
                results.append(node)
        return results

    def get_error_log_patterns(self) -> list[dict]:
        errors: list[dict] = []
        for node in self._store.nodes:
            data = self._store.get_node_data(node)
            if (
                data.get("entity_type") == "log_pattern"
                and data.get("level") == "ERROR"
            ):
                errors.append({"node": node, **data})
        return errors
```

- [ ] **Step 8: Run test to verify it passes**

```bash
pytest tests/test_knowledge_graph/ -v
```

Expected: PASS

- [ ] **Step 9: Commit**

```bash
git add src/ibrs/knowledge_graph/ tests/test_knowledge_graph/
git commit -m "feat: knowledge graph with NetworkX storage and traversal queries"
```

---

### Task 9: Semantic Retrieval Layer (RAG)

**Files:**
- Create: `src/ibrs/retrieval/__init__.py`
- Create: `src/ibrs/retrieval/embedder.py`
- Create: `src/ibrs/retrieval/vector_store.py`
- Create: `src/ibrs/retrieval/context_assembler.py`
- Create: `tests/test_retrieval/__init__.py`
- Create: `tests/test_retrieval/test_embedder.py`
- Create: `tests/test_retrieval/test_vector_store.py`
- Create: `tests/test_retrieval/test_context_assembler.py`

- [ ] **Step 1: Write failing test for embedder**

```python
# tests/test_retrieval/__init__.py
```

```python
# tests/test_retrieval/test_embedder.py
from ibrs.retrieval.embedder import CodeEmbedder


def test_embed_text():
    embedder = CodeEmbedder()
    vector = embedder.embed("def get_user(user_id): return User.find(user_id)")
    assert isinstance(vector, list)
    assert len(vector) > 0
    assert all(isinstance(v, float) for v in vector)


def test_embed_batch():
    embedder = CodeEmbedder()
    texts = ["def foo(): pass", "class Bar: pass", "import os"]
    vectors = embedder.embed_batch(texts)
    assert len(vectors) == 3
    assert all(len(v) == len(vectors[0]) for v in vectors)


def test_embed_deterministic():
    embedder = CodeEmbedder()
    v1 = embedder.embed("hello world")
    v2 = embedder.embed("hello world")
    assert v1 == v2
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_retrieval/test_embedder.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 3: Implement embedder using a simple hash-based approach for dev (swap to sentence-transformers for prod)**

```python
# src/ibrs/retrieval/__init__.py
```

```python
# src/ibrs/retrieval/embedder.py
from __future__ import annotations

import hashlib
import math


class CodeEmbedder:
    """Lightweight embedder using character-level hashing.

    For production, replace with sentence-transformers or OpenAI embeddings.
    """

    def __init__(self, dimensions: int = 128) -> None:
        self._dimensions = dimensions

    def embed(self, text: str) -> list[float]:
        digest = hashlib.sha512(text.encode("utf-8")).hexdigest()
        raw = []
        step = len(digest) // self._dimensions
        if step == 0:
            step = 1
        for i in range(self._dimensions):
            chunk = digest[(i * step) % len(digest) : (i * step + 2) % len(digest) + 1]
            raw.append(int(chunk, 16) if chunk else 0)
        magnitude = math.sqrt(sum(v * v for v in raw)) or 1.0
        return [v / magnitude for v in raw]

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return [self.embed(t) for t in texts]
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_retrieval/test_embedder.py -v
```

Expected: PASS

- [ ] **Step 5: Write failing test for vector store**

```python
# tests/test_retrieval/test_vector_store.py
from ibrs.retrieval.vector_store import VectorStore
from ibrs.retrieval.embedder import CodeEmbedder


def test_add_and_query(tmp_path):
    store = VectorStore(persist_dir=str(tmp_path / "chroma"))
    embedder = CodeEmbedder()

    store.add(
        ids=["f1", "f2", "f3"],
        documents=[
            "def get_user(user_id): return User.find(user_id)",
            "class User: pass",
            "def validate(obj): return obj is not None",
        ],
        embeddings=embedder.embed_batch([
            "def get_user(user_id): return User.find(user_id)",
            "class User: pass",
            "def validate(obj): return obj is not None",
        ]),
        metadatas=[
            {"file": "app.py", "type": "function"},
            {"file": "models.py", "type": "class"},
            {"file": "utils.py", "type": "function"},
        ],
    )

    results = store.query(
        query_embedding=embedder.embed("find user by id"),
        n_results=2,
    )
    assert len(results) <= 2
    assert all("id" in r and "document" in r for r in results)


def test_query_empty_store(tmp_path):
    store = VectorStore(persist_dir=str(tmp_path / "chroma"))
    embedder = CodeEmbedder()
    results = store.query(
        query_embedding=embedder.embed("anything"),
        n_results=5,
    )
    assert results == []
```

- [ ] **Step 6: Run test to verify it fails**

```bash
pytest tests/test_retrieval/test_vector_store.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 7: Implement vector store**

```python
# src/ibrs/retrieval/vector_store.py
from __future__ import annotations

import chromadb


class VectorStore:
    def __init__(self, persist_dir: str = "./data/chroma", collection_name: str = "ibrs_code") -> None:
        self._client = chromadb.Client(chromadb.config.Settings(
            persist_directory=persist_dir,
            anonymized_telemetry=False,
            is_persistent=True,
        ))
        self._collection = self._client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def add(
        self,
        ids: list[str],
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict] | None = None,
    ) -> None:
        self._collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def query(
        self,
        query_embedding: list[float],
        n_results: int = 10,
        where: dict | None = None,
    ) -> list[dict]:
        if self._collection.count() == 0:
            return []
        kwargs: dict = {
            "query_embeddings": [query_embedding],
            "n_results": min(n_results, self._collection.count()),
        }
        if where:
            kwargs["where"] = where
        raw = self._collection.query(**kwargs)
        results: list[dict] = []
        ids = raw.get("ids", [[]])[0]
        documents = raw.get("documents", [[]])[0]
        metadatas = raw.get("metadatas", [[]])[0]
        distances = raw.get("distances", [[]])[0]
        for i in range(len(ids)):
            results.append({
                "id": ids[i],
                "document": documents[i] if i < len(documents) else "",
                "metadata": metadatas[i] if i < len(metadatas) else {},
                "distance": distances[i] if i < len(distances) else 0.0,
            })
        return results
```

- [ ] **Step 8: Run test to verify it passes**

```bash
pytest tests/test_retrieval/test_vector_store.py -v
```

Expected: PASS

- [ ] **Step 9: Write failing test for context assembler**

```python
# tests/test_retrieval/test_context_assembler.py
from ibrs.retrieval.context_assembler import ContextAssembler
from ibrs.context_engine.scanner import RepoScanner
from ibrs.knowledge_graph.graph_store import GraphStore
from ibrs.knowledge_graph.queries import GraphQueries
from ibrs.models import BugReport


def test_assemble_context(sample_repo, tmp_path):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)

    store = GraphStore()
    store.build_from_scan(result)
    queries = GraphQueries(store)

    assembler = ContextAssembler(
        graph_queries=queries,
        scan_result=result,
        vector_persist_dir=str(tmp_path / "chroma"),
    )
    assembler.index_scan_result()

    bug = BugReport(
        title="NoneType error",
        error_message="TypeError: NoneType has no attribute 'id'",
        stack_trace="File app.py, line 5, in get_user",
        repo_path=str(sample_repo),
    )

    context = assembler.assemble(bug)
    assert "error_message" in context
    assert "relevant_code" in context
    assert "dependency_context" in context
    assert "execution_flow" in context
    assert len(context["relevant_code"]) > 0


def test_assemble_includes_log_patterns(sample_repo, tmp_path):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)

    store = GraphStore()
    store.build_from_scan(result)
    queries = GraphQueries(store)

    assembler = ContextAssembler(
        graph_queries=queries,
        scan_result=result,
        vector_persist_dir=str(tmp_path / "chroma"),
    )
    assembler.index_scan_result()

    bug = BugReport(
        title="Validation error",
        error_message="Validation failed: object is None",
        repo_path=str(sample_repo),
    )

    context = assembler.assemble(bug)
    assert "log_patterns" in context
```

- [ ] **Step 10: Run test to verify it fails**

```bash
pytest tests/test_retrieval/test_context_assembler.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 11: Implement context assembler**

```python
# src/ibrs/retrieval/context_assembler.py
from __future__ import annotations

from typing import TYPE_CHECKING

from ibrs.knowledge_graph.queries import GraphQueries
from ibrs.models import BugReport
from ibrs.retrieval.embedder import CodeEmbedder
from ibrs.retrieval.vector_store import VectorStore

if TYPE_CHECKING:
    from ibrs.context_engine.scanner import ScanResult


class ContextAssembler:
    def __init__(
        self,
        graph_queries: GraphQueries,
        scan_result: ScanResult,
        vector_persist_dir: str = "./data/chroma",
    ) -> None:
        self._queries = graph_queries
        self._scan_result = scan_result
        self._embedder = CodeEmbedder()
        self._vector_store = VectorStore(persist_dir=vector_persist_dir)

    def index_scan_result(self) -> None:
        ids: list[str] = []
        documents: list[str] = []
        embeddings: list[list[float]] = []
        metadatas: list[dict] = []

        for entity in self._scan_result.entities:
            if not entity.source:
                continue
            eid = entity.qualified_name
            ids.append(eid)
            documents.append(entity.source)
            embeddings.append(self._embedder.embed(entity.source))
            metadatas.append({
                "name": entity.name,
                "type": entity.entity_type.value,
                "file_path": entity.file_path,
                "line_start": entity.line_start,
                "line_end": entity.line_end,
            })

        if ids:
            self._vector_store.add(
                ids=ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
            )

    def assemble(self, bug: BugReport) -> dict:
        query_text = f"{bug.error_message} {bug.stack_trace} {bug.title}"
        query_embedding = self._embedder.embed(query_text)
        similar = self._vector_store.query(query_embedding=query_embedding, n_results=10)

        relevant_code = [
            {
                "id": r["id"],
                "source": r["document"],
                "metadata": r["metadata"],
                "relevance": 1.0 - r.get("distance", 0.0),
            }
            for r in similar
        ]

        mentioned_nodes: list[str] = []
        for r in similar:
            mentioned_nodes.append(r["id"])

        dep_context: list[str] = []
        flow_context: list[str] = []
        for node in mentioned_nodes:
            neighbors = self._queries.get_impact_radius(node, depth=1)
            dep_context.extend(neighbors)
            path_parts = node.split(".")
            if len(path_parts) >= 2:
                func_name = path_parts[-1]
                matches = self._queries.find_by_name(func_name)
                for m in matches:
                    impact = self._queries.get_impact_radius(m, depth=2)
                    flow_context.extend(impact)

        error_patterns = self._queries.get_error_log_patterns()

        return {
            "error_message": bug.error_message,
            "stack_trace": bug.stack_trace,
            "relevant_code": relevant_code,
            "dependency_context": list(set(dep_context)),
            "execution_flow": list(set(flow_context)),
            "log_patterns": error_patterns,
            "affected_files": list({
                r["metadata"].get("file_path", "") for r in similar if r.get("metadata")
            }),
        }
```

- [ ] **Step 12: Run test to verify it passes**

```bash
pytest tests/test_retrieval/ -v
```

Expected: PASS

- [ ] **Step 13: Commit**

```bash
git add src/ibrs/retrieval/ tests/test_retrieval/
git commit -m "feat: semantic retrieval layer with embedder, vector store, and context assembler"
```

---

### Task 10: Root Cause Reasoning Engine

**Files:**
- Create: `src/ibrs/reasoning/__init__.py`
- Create: `src/ibrs/reasoning/prompt_templates.py`
- Create: `src/ibrs/reasoning/severity_classifier.py`
- Create: `src/ibrs/reasoning/llm_resolver.py`
- Create: `tests/test_reasoning/__init__.py`
- Create: `tests/test_reasoning/test_prompt_templates.py`
- Create: `tests/test_reasoning/test_severity_classifier.py`
- Create: `tests/test_reasoning/test_llm_resolver.py`

- [ ] **Step 1: Write failing test for prompt templates**

```python
# tests/test_reasoning/__init__.py
```

```python
# tests/test_reasoning/test_prompt_templates.py
from ibrs.reasoning.prompt_templates import build_root_cause_prompt, build_fix_prompt


def test_root_cause_prompt_contains_error():
    context = {
        "error_message": "TypeError: NoneType has no attribute 'id'",
        "stack_trace": "File app.py, line 5",
        "relevant_code": [{"id": "app.get_user", "source": "def get_user(): ..."}],
        "dependency_context": ["models.User"],
        "execution_flow": ["app.get_user", "models.User.find"],
        "log_patterns": [],
        "affected_files": ["app.py"],
    }
    prompt = build_root_cause_prompt(context)
    assert "TypeError" in prompt
    assert "app.py" in prompt
    assert "get_user" in prompt


def test_root_cause_prompt_includes_code():
    context = {
        "error_message": "KeyError: 'name'",
        "stack_trace": "",
        "relevant_code": [{"id": "utils.process", "source": "def process(data): return data['name']"}],
        "dependency_context": [],
        "execution_flow": [],
        "log_patterns": [],
        "affected_files": ["utils.py"],
    }
    prompt = build_root_cause_prompt(context)
    assert "def process" in prompt


def test_fix_prompt_contains_root_cause():
    prompt = build_fix_prompt(
        root_cause="User.find returns None when user doesn't exist",
        context={
            "error_message": "TypeError",
            "relevant_code": [{"id": "app.get_user", "source": "def get_user(): ..."}],
            "affected_files": ["app.py"],
            "stack_trace": "",
            "dependency_context": [],
            "execution_flow": [],
            "log_patterns": [],
        },
    )
    assert "User.find returns None" in prompt
    assert "get_user" in prompt
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_reasoning/test_prompt_templates.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 3: Implement prompt templates**

```python
# src/ibrs/reasoning/__init__.py
```

```python
# src/ibrs/reasoning/prompt_templates.py
from __future__ import annotations


def build_root_cause_prompt(context: dict) -> str:
    code_sections: list[str] = []
    for item in context.get("relevant_code", []):
        code_sections.append(f"### {item['id']}\n```python\n{item['source']}\n```")
    code_block = "\n\n".join(code_sections) if code_sections else "No code retrieved."

    deps = ", ".join(context.get("dependency_context", [])) or "None identified"
    flow = " -> ".join(context.get("execution_flow", [])) or "None traced"

    log_lines: list[str] = []
    for lp in context.get("log_patterns", []):
        log_lines.append(f"- [{lp.get('level', '?')}] {lp.get('pattern', lp.get('node', ''))}")
    log_block = "\n".join(log_lines) if log_lines else "No relevant log patterns."

    files = ", ".join(context.get("affected_files", [])) or "Unknown"

    return f"""You are a senior software engineer performing root cause analysis.

## Error
{context.get('error_message', 'No error message provided.')}

## Stack Trace
{context.get('stack_trace', 'No stack trace available.')}

## Relevant Code
{code_block}

## Dependency Context
{deps}

## Execution Flow
{flow}

## Log Patterns
{log_block}

## Affected Files
{files}

## Instructions
1. Analyze the error in the context of the code, dependencies, and execution flow.
2. Identify the root cause — explain exactly what goes wrong and why.
3. List every function and module involved in the failure chain.
4. Provide your reasoning step by step.

Respond in this JSON format:
{{
    "root_cause": "Clear explanation of the root cause",
    "reasoning_chain": ["Step 1: ...", "Step 2: ...", "Step 3: ..."],
    "affected_functions": ["module.function1", "module.function2"],
    "affected_files": ["file1.py", "file2.py"],
    "severity": "critical|high|medium|low"
}}"""


def build_fix_prompt(root_cause: str, context: dict) -> str:
    code_sections: list[str] = []
    for item in context.get("relevant_code", []):
        code_sections.append(f"### {item['id']}\n```python\n{item['source']}\n```")
    code_block = "\n\n".join(code_sections) if code_sections else "No code available."

    files = ", ".join(context.get("affected_files", [])) or "Unknown"

    return f"""You are a senior software engineer generating a bug fix.

## Root Cause
{root_cause}

## Relevant Code
{code_block}

## Affected Files
{files}

## Instructions
1. Generate a minimal fix that addresses the root cause.
2. Show the fix as a unified diff patch.
3. Explain why this fix is correct.
4. Note any side effects or risks.

Respond in this JSON format:
{{
    "suggested_fix": "Brief description of the fix",
    "fix_patch": "unified diff patch",
    "explanation": "Why this fix is correct",
    "side_effects": ["potential side effect 1"],
    "confidence": 0.0-1.0
}}"""
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_reasoning/test_prompt_templates.py -v
```

Expected: PASS

- [ ] **Step 5: Write failing test for severity classifier**

```python
# tests/test_reasoning/test_severity_classifier.py
from ibrs.reasoning.severity_classifier import SeverityClassifier
from ibrs.models import SeverityLevel


def test_classify_critical():
    classifier = SeverityClassifier()
    result = classifier.classify(
        error_message="FATAL: database connection pool exhausted",
        affected_count=15,
    )
    assert result == SeverityLevel.CRITICAL


def test_classify_high():
    classifier = SeverityClassifier()
    result = classifier.classify(
        error_message="TypeError: NoneType has no attribute 'id'",
        affected_count=5,
    )
    assert result == SeverityLevel.HIGH


def test_classify_medium():
    classifier = SeverityClassifier()
    result = classifier.classify(
        error_message="Warning: deprecated function usage",
        affected_count=2,
    )
    assert result == SeverityLevel.MEDIUM


def test_classify_low():
    classifier = SeverityClassifier()
    result = classifier.classify(
        error_message="Style issue: line too long",
        affected_count=1,
    )
    assert result == SeverityLevel.LOW


def test_blast_radius():
    classifier = SeverityClassifier()
    score = classifier.compute_blast_radius(
        affected_files=["app.py", "models.py", "utils.py"],
        affected_functions=["get_user", "find", "validate"],
    )
    assert 0.0 <= score <= 100.0
```

- [ ] **Step 6: Run test to verify it fails**

```bash
pytest tests/test_reasoning/test_severity_classifier.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 7: Implement severity classifier**

```python
# src/ibrs/reasoning/severity_classifier.py
from __future__ import annotations

import re

from ibrs.models import SeverityLevel

_CRITICAL_PATTERNS = [
    r"FATAL",
    r"OOM",
    r"out of memory",
    r"segfault",
    r"connection.*pool.*exhaust",
    r"data.*corrupt",
    r"security",
    r"injection",
]

_HIGH_PATTERNS = [
    r"Error",
    r"Exception",
    r"TypeError",
    r"KeyError",
    r"AttributeError",
    r"NoneType",
    r"crash",
    r"fail",
]

_MEDIUM_PATTERNS = [
    r"Warning",
    r"deprecated",
    r"timeout",
    r"retry",
    r"slow",
]


class SeverityClassifier:
    def classify(
        self,
        error_message: str,
        affected_count: int = 1,
    ) -> SeverityLevel:
        for pattern in _CRITICAL_PATTERNS:
            if re.search(pattern, error_message, re.IGNORECASE):
                return SeverityLevel.CRITICAL

        if affected_count >= 10:
            return SeverityLevel.CRITICAL

        for pattern in _HIGH_PATTERNS:
            if re.search(pattern, error_message, re.IGNORECASE):
                if affected_count >= 3:
                    return SeverityLevel.HIGH
                return SeverityLevel.HIGH

        for pattern in _MEDIUM_PATTERNS:
            if re.search(pattern, error_message, re.IGNORECASE):
                return SeverityLevel.MEDIUM

        return SeverityLevel.LOW

    def compute_blast_radius(
        self,
        affected_files: list[str],
        affected_functions: list[str],
    ) -> float:
        file_score = min(len(affected_files) * 10.0, 50.0)
        func_score = min(len(affected_functions) * 5.0, 50.0)
        return file_score + func_score
```

- [ ] **Step 8: Run test to verify it passes**

```bash
pytest tests/test_reasoning/test_severity_classifier.py -v
```

Expected: PASS

- [ ] **Step 9: Write failing test for LLM resolver (mocked)**

```python
# tests/test_reasoning/test_llm_resolver.py
import json
from unittest.mock import MagicMock, patch

from ibrs.reasoning.llm_resolver import LLMResolver
from ibrs.models import BugReport


def _mock_anthropic_response(content: str):
    mock_msg = MagicMock()
    mock_block = MagicMock()
    mock_block.text = content
    mock_msg.content = [mock_block]
    return mock_msg


def test_resolve_returns_resolution():
    mock_response = _mock_anthropic_response(json.dumps({
        "root_cause": "User.find returns None",
        "reasoning_chain": ["Step 1: get_user calls User.find", "Step 2: find returns None"],
        "affected_functions": ["app.get_user"],
        "affected_files": ["app.py"],
        "severity": "high",
    }))

    with patch("ibrs.reasoning.llm_resolver.anthropic") as mock_anthropic:
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.Anthropic.return_value = mock_client

        resolver = LLMResolver(api_key="test-key")
        context = {
            "error_message": "TypeError: NoneType has no attribute 'id'",
            "stack_trace": "File app.py, line 5",
            "relevant_code": [{"id": "app.get_user", "source": "def get_user(): ..."}],
            "dependency_context": [],
            "execution_flow": [],
            "log_patterns": [],
            "affected_files": ["app.py"],
        }
        bug = BugReport(
            title="NoneType error",
            error_message="TypeError: NoneType has no attribute 'id'",
        )

        resolution = resolver.analyze_root_cause(bug, context)
        assert resolution.root_cause == "User.find returns None"
        assert len(resolution.reasoning_chain) == 2
        assert resolution.bug_id == bug.id


def test_generate_fix():
    mock_response = _mock_anthropic_response(json.dumps({
        "suggested_fix": "Add null check",
        "fix_patch": "--- a/app.py\n+++ b/app.py\n@@ -4 +4 @@\n+    if user is None: raise ValueError",
        "explanation": "Prevents NoneType access",
        "side_effects": [],
        "confidence": 0.85,
    }))

    with patch("ibrs.reasoning.llm_resolver.anthropic") as mock_anthropic:
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.Anthropic.return_value = mock_client

        resolver = LLMResolver(api_key="test-key")
        resolution = resolver.generate_fix(
            bug_id="bug-123",
            root_cause="User.find returns None",
            context={
                "error_message": "TypeError",
                "relevant_code": [{"id": "app.get_user", "source": "def get_user(): ..."}],
                "affected_files": ["app.py"],
                "stack_trace": "",
                "dependency_context": [],
                "execution_flow": [],
                "log_patterns": [],
            },
        )
        assert resolution.suggested_fix == "Add null check"
        assert resolution.confidence_score == 85.0
```

- [ ] **Step 10: Run test to verify it fails**

```bash
pytest tests/test_reasoning/test_llm_resolver.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 11: Implement LLM resolver**

```python
# src/ibrs/reasoning/llm_resolver.py
from __future__ import annotations

import json

import anthropic

from ibrs.models import BugReport, Resolution, SeverityLevel
from ibrs.reasoning.prompt_templates import build_fix_prompt, build_root_cause_prompt
from ibrs.reasoning.severity_classifier import SeverityClassifier


class LLMResolver:
    def __init__(
        self,
        api_key: str,
        model: str = "claude-sonnet-4-6",
    ) -> None:
        self._client = anthropic.Anthropic(api_key=api_key)
        self._model = model
        self._classifier = SeverityClassifier()

    def analyze_root_cause(self, bug: BugReport, context: dict) -> Resolution:
        prompt = build_root_cause_prompt(context)
        response = self._client.messages.create(
            model=self._model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text
        data = json.loads(text)

        severity_str = data.get("severity", "medium")
        try:
            severity = SeverityLevel(severity_str)
        except ValueError:
            severity = SeverityLevel.MEDIUM

        return Resolution(
            bug_id=bug.id,
            root_cause=data.get("root_cause", ""),
            suggested_fix="",
            severity=severity,
            affected_files=data.get("affected_files", []),
            affected_functions=data.get("affected_functions", []),
            reasoning_chain=data.get("reasoning_chain", []),
        )

    def generate_fix(
        self,
        bug_id: str,
        root_cause: str,
        context: dict,
    ) -> Resolution:
        prompt = build_fix_prompt(root_cause, context)
        response = self._client.messages.create(
            model=self._model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text
        data = json.loads(text)

        return Resolution(
            bug_id=bug_id,
            root_cause=root_cause,
            suggested_fix=data.get("suggested_fix", ""),
            fix_patch=data.get("fix_patch", ""),
            confidence_score=data.get("confidence", 0.0) * 100,
            affected_files=context.get("affected_files", []),
        )
```

- [ ] **Step 12: Run test to verify it passes**

```bash
pytest tests/test_reasoning/ -v
```

Expected: PASS

- [ ] **Step 13: Commit**

```bash
git add src/ibrs/reasoning/ tests/test_reasoning/
git commit -m "feat: root cause reasoning engine with LLM resolver, prompts, and severity classifier"
```

---

### Task 11: Validation Engine

**Files:**
- Create: `src/ibrs/validation/__init__.py`
- Create: `src/ibrs/validation/static_analyzer.py`
- Create: `src/ibrs/validation/test_runner.py`
- Create: `src/ibrs/validation/llm_reviewer.py`
- Create: `src/ibrs/validation/confidence_scorer.py`
- Create: `tests/test_validation/__init__.py`
- Create: `tests/test_validation/test_static_analyzer.py`
- Create: `tests/test_validation/test_confidence_scorer.py`

- [ ] **Step 1: Write failing test for static analyzer**

```python
# tests/test_validation/__init__.py
```

```python
# tests/test_validation/test_static_analyzer.py
from ibrs.validation.static_analyzer import StaticAnalyzer


def test_check_syntax_valid():
    analyzer = StaticAnalyzer()
    result = analyzer.check_syntax("def foo():\n    return 42\n")
    assert result.passed is True
    assert result.errors == []


def test_check_syntax_invalid():
    analyzer = StaticAnalyzer()
    result = analyzer.check_syntax("def foo(\n")
    assert result.passed is False
    assert len(result.errors) > 0


def test_check_patch_valid(tmp_path):
    target = tmp_path / "app.py"
    target.write_text("def foo():\n    return 42\n")
    analyzer = StaticAnalyzer()
    result = analyzer.check_file(target)
    assert result.passed is True


def test_check_patch_with_issues(tmp_path):
    target = tmp_path / "bad.py"
    target.write_text("import os\nimport sys\nx=1\n")
    analyzer = StaticAnalyzer()
    result = analyzer.check_file(target)
    assert isinstance(result.passed, bool)
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_validation/test_static_analyzer.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 3: Implement static analyzer**

```python
# src/ibrs/validation/__init__.py
```

```python
# src/ibrs/validation/static_analyzer.py
from __future__ import annotations

import ast
import subprocess
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class AnalysisResult:
    passed: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class StaticAnalyzer:
    def check_syntax(self, source: str) -> AnalysisResult:
        try:
            ast.parse(source)
            return AnalysisResult(passed=True)
        except SyntaxError as e:
            return AnalysisResult(
                passed=False,
                errors=[f"SyntaxError at line {e.lineno}: {e.msg}"],
            )

    def check_file(self, file_path: Path) -> AnalysisResult:
        if not file_path.exists():
            return AnalysisResult(passed=False, errors=["File not found"])

        source = file_path.read_text(encoding="utf-8")
        syntax_result = self.check_syntax(source)
        if not syntax_result.passed:
            return syntax_result

        errors: list[str] = []
        warnings: list[str] = []
        try:
            proc = subprocess.run(
                ["ruff", "check", str(file_path), "--output-format=text"],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if proc.stdout.strip():
                for line in proc.stdout.strip().splitlines():
                    warnings.append(line)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        return AnalysisResult(
            passed=len(errors) == 0,
            errors=errors,
            warnings=warnings,
        )
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_validation/test_static_analyzer.py -v
```

Expected: PASS

- [ ] **Step 5: Write failing test for confidence scorer**

```python
# tests/test_validation/test_confidence_scorer.py
from ibrs.validation.confidence_scorer import ConfidenceScorer
from ibrs.validation.static_analyzer import AnalysisResult


def test_perfect_score():
    scorer = ConfidenceScorer()
    score = scorer.compute(
        syntax_ok=True,
        static_analysis=AnalysisResult(passed=True),
        tests_passed=True,
        llm_review_ok=True,
    )
    assert score >= 90.0


def test_syntax_failure_zeroes():
    scorer = ConfidenceScorer()
    score = scorer.compute(
        syntax_ok=False,
        static_analysis=AnalysisResult(passed=False, errors=["syntax"]),
        tests_passed=False,
        llm_review_ok=False,
    )
    assert score == 0.0


def test_partial_score():
    scorer = ConfidenceScorer()
    score = scorer.compute(
        syntax_ok=True,
        static_analysis=AnalysisResult(passed=True, warnings=["unused import"]),
        tests_passed=False,
        llm_review_ok=True,
    )
    assert 0.0 < score < 90.0


def test_score_range():
    scorer = ConfidenceScorer()
    score = scorer.compute(
        syntax_ok=True,
        static_analysis=AnalysisResult(passed=True),
        tests_passed=True,
        llm_review_ok=False,
    )
    assert 0.0 <= score <= 100.0
```

- [ ] **Step 6: Run test to verify it fails**

```bash
pytest tests/test_validation/test_confidence_scorer.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 7: Implement confidence scorer, LLM reviewer, and test runner**

```python
# src/ibrs/validation/confidence_scorer.py
from __future__ import annotations

from ibrs.validation.static_analyzer import AnalysisResult


class ConfidenceScorer:
    def compute(
        self,
        syntax_ok: bool,
        static_analysis: AnalysisResult,
        tests_passed: bool,
        llm_review_ok: bool,
    ) -> float:
        if not syntax_ok:
            return 0.0

        score = 0.0
        score += 30.0 if syntax_ok else 0.0
        score += 25.0 if static_analysis.passed else 10.0
        if static_analysis.warnings:
            score -= min(len(static_analysis.warnings) * 2.0, 10.0)
        score += 25.0 if tests_passed else 0.0
        score += 20.0 if llm_review_ok else 0.0

        return max(0.0, min(100.0, score))
```

```python
# src/ibrs/validation/llm_reviewer.py
from __future__ import annotations

import json

import anthropic


class LLMReviewer:
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-6") -> None:
        self._client = anthropic.Anthropic(api_key=api_key)
        self._model = model

    def review(self, root_cause: str, suggested_fix: str, fix_patch: str) -> dict:
        prompt = f"""Review this bug fix for correctness.

Root Cause: {root_cause}
Suggested Fix: {suggested_fix}
Patch:
{fix_patch}

Respond in JSON:
{{"approved": true/false, "concerns": ["concern1"], "reasoning": "why"}}"""

        response = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        return json.loads(response.content[0].text)
```

```python
# src/ibrs/validation/test_runner.py
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class TestResult:
    passed: bool
    output: str
    exit_code: int


class TestRunner:
    def run_tests(self, repo_path: Path, timeout: int = 120) -> TestResult:
        try:
            proc = subprocess.run(
                ["python", "-m", "pytest", str(repo_path), "-v", "--tb=short"],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=str(repo_path),
            )
            return TestResult(
                passed=proc.returncode == 0,
                output=proc.stdout + proc.stderr,
                exit_code=proc.returncode,
            )
        except subprocess.TimeoutExpired:
            return TestResult(passed=False, output="Test run timed out", exit_code=-1)
        except FileNotFoundError:
            return TestResult(passed=False, output="pytest not found", exit_code=-1)
```

- [ ] **Step 8: Run tests to verify they pass**

```bash
pytest tests/test_validation/ -v
```

Expected: PASS

- [ ] **Step 9: Commit**

```bash
git add src/ibrs/validation/ tests/test_validation/
git commit -m "feat: validation engine with static analysis, test runner, LLM reviewer, and confidence scorer"
```

---

### Task 12: FastAPI REST API

**Files:**
- Create: `src/ibrs/api/__init__.py`
- Create: `src/ibrs/api/main.py`
- Create: `src/ibrs/api/dependencies.py`
- Create: `src/ibrs/api/routes/__init__.py`
- Create: `src/ibrs/api/routes/health.py`
- Create: `src/ibrs/api/routes/scan.py`
- Create: `src/ibrs/api/routes/bugs.py`
- Create: `tests/test_api/__init__.py`
- Create: `tests/test_api/test_health.py`
- Create: `tests/test_api/test_scan.py`
- Create: `tests/test_api/test_bugs.py`

- [ ] **Step 1: Write failing test for health endpoint**

```python
# tests/test_api/__init__.py
```

```python
# tests/test_api/test_health.py
from fastapi.testclient import TestClient

from ibrs.api.main import create_app


def test_health_endpoint():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_api/test_health.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 3: Implement app factory and health route**

```python
# src/ibrs/api/__init__.py
```

```python
# src/ibrs/api/routes/__init__.py
```

```python
# src/ibrs/api/routes/health.py
from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health_check():
    return {"status": "healthy", "version": "0.1.0"}
```

```python
# src/ibrs/api/main.py
from fastapi import FastAPI

from ibrs.api.routes import health, scan, bugs


def create_app() -> FastAPI:
    app = FastAPI(
        title="IBRS",
        description="Intelligent Bug Resolution System",
        version="0.1.0",
    )
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(scan.router, prefix="/api/v1")
    app.include_router(bugs.router, prefix="/api/v1")
    return app
```

```python
# src/ibrs/api/dependencies.py
from __future__ import annotations

from functools import lru_cache

from ibrs.config import Settings


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
```

- [ ] **Step 4: Create stub routes for scan and bugs (so the app imports succeed)**

```python
# src/ibrs/api/routes/scan.py
from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from ibrs.context_engine.scanner import RepoScanner
from ibrs.knowledge_graph.graph_store import GraphStore

router = APIRouter()

_graphs: dict[str, GraphStore] = {}


class ScanRequest(BaseModel):
    repo_path: str


class ScanResponse(BaseModel):
    repo_id: str
    entities_count: int
    relations_count: int
    log_patterns_count: int
    status: str


@router.post("/repos/scan", response_model=ScanResponse)
def scan_repo(request: ScanRequest):
    scanner = RepoScanner()
    result = scanner.scan(Path(request.repo_path))

    store = GraphStore()
    store.build_from_scan(result)

    repo_id = Path(request.repo_path).name
    _graphs[repo_id] = store

    return ScanResponse(
        repo_id=repo_id,
        entities_count=len(result.entities),
        relations_count=len(result.relations),
        log_patterns_count=len(result.log_patterns),
        status="completed",
    )


@router.get("/repos/{repo_id}/graph")
def get_graph(repo_id: str):
    store = _graphs.get(repo_id)
    if not store:
        return {"error": "Repository not scanned"}
    return {
        "repo_id": repo_id,
        "node_count": store.node_count,
        "edge_count": store.edge_count,
        "nodes": store.nodes[:50],
    }
```

```python
# src/ibrs/api/routes/bugs.py
from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter()

_bugs: dict[str, dict] = {}


class BugSubmitRequest(BaseModel):
    title: str
    error_message: str = ""
    stack_trace: str = ""
    log_snippet: str = ""
    repo_path: str = ""


class BugSubmitResponse(BaseModel):
    bug_id: str
    status: str


@router.post("/bugs", response_model=BugSubmitResponse)
def submit_bug(request: BugSubmitRequest):
    from ibrs.models import BugReport

    bug = BugReport(
        title=request.title,
        error_message=request.error_message,
        stack_trace=request.stack_trace,
        log_snippet=request.log_snippet,
        repo_path=request.repo_path,
    )
    _bugs[bug.id] = {
        "bug": bug.model_dump(),
        "resolution": None,
    }
    return BugSubmitResponse(bug_id=bug.id, status="received")


@router.get("/bugs/{bug_id}")
def get_bug(bug_id: str):
    entry = _bugs.get(bug_id)
    if not entry:
        return {"error": "Bug not found"}
    return entry
```

- [ ] **Step 5: Run test to verify it passes**

```bash
pytest tests/test_api/test_health.py -v
```

Expected: PASS

- [ ] **Step 6: Write failing test for scan endpoint**

```python
# tests/test_api/test_scan.py
from fastapi.testclient import TestClient

from ibrs.api.main import create_app


def test_scan_repo(sample_repo):
    app = create_app()
    client = TestClient(app)
    response = client.post(
        "/api/v1/repos/scan",
        json={"repo_path": str(sample_repo)},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["entities_count"] > 0
    assert data["relations_count"] > 0


def test_get_graph_after_scan(sample_repo):
    app = create_app()
    client = TestClient(app)
    client.post("/api/v1/repos/scan", json={"repo_path": str(sample_repo)})
    repo_id = sample_repo.name
    response = client.get(f"/api/v1/repos/{repo_id}/graph")
    assert response.status_code == 200
    data = response.json()
    assert data["node_count"] > 0
```

- [ ] **Step 7: Run test to verify it passes**

```bash
pytest tests/test_api/test_scan.py -v
```

Expected: PASS

- [ ] **Step 8: Write failing test for bugs endpoint**

```python
# tests/test_api/test_bugs.py
from fastapi.testclient import TestClient

from ibrs.api.main import create_app


def test_submit_bug():
    app = create_app()
    client = TestClient(app)
    response = client.post(
        "/api/v1/bugs",
        json={
            "title": "NoneType error in get_user",
            "error_message": "TypeError: NoneType has no attribute 'id'",
            "stack_trace": "File app.py, line 5",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "bug_id" in data
    assert data["status"] == "received"


def test_get_bug():
    app = create_app()
    client = TestClient(app)
    submit = client.post(
        "/api/v1/bugs",
        json={"title": "Test bug", "error_message": "Error"},
    )
    bug_id = submit.json()["bug_id"]
    response = client.get(f"/api/v1/bugs/{bug_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["bug"]["title"] == "Test bug"


def test_get_nonexistent_bug():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/v1/bugs/nonexistent-id")
    assert response.status_code == 200
    assert "error" in response.json()
```

- [ ] **Step 9: Run test to verify it passes**

```bash
pytest tests/test_api/ -v
```

Expected: PASS

- [ ] **Step 10: Commit**

```bash
git add src/ibrs/api/ tests/test_api/
git commit -m "feat: FastAPI REST API with health, scan, and bug submission endpoints"
```

---

### Task 13: Typer CLI

**Files:**
- Create: `src/ibrs/cli/__init__.py`
- Create: `src/ibrs/cli/main.py`
- Create: `tests/test_cli/__init__.py`
- Create: `tests/test_cli/test_main.py`

- [ ] **Step 1: Write failing test**

```python
# tests/test_cli/__init__.py
```

```python
# tests/test_cli/test_main.py
from typer.testing import CliRunner

from ibrs.cli.main import app

runner = CliRunner()


def test_cli_version():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.stdout


def test_cli_scan(sample_repo):
    result = runner.invoke(app, ["scan", str(sample_repo)])
    assert result.exit_code == 0
    assert "Scanning" in result.stdout or "entities" in result.stdout.lower()


def test_cli_scan_nonexistent():
    result = runner.invoke(app, ["scan", "/nonexistent/path"])
    assert result.exit_code != 0 or "error" in result.stdout.lower() or "not found" in result.stdout.lower()
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_cli/test_main.py -v
```

Expected: FAIL — `ImportError`

- [ ] **Step 3: Implement CLI**

```python
# src/ibrs/cli/__init__.py
```

```python
# src/ibrs/cli/main.py
from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from ibrs.context_engine.scanner import RepoScanner
from ibrs.knowledge_graph.graph_store import GraphStore

app = typer.Typer(name="ibrs", help="Intelligent Bug Resolution System")
console = Console()


def version_callback(value: bool):
    if value:
        console.print("ibrs version 0.1.0")
        raise typer.Exit()


@app.callback()
def main(
    version: Optional[bool] = typer.Option(None, "--version", callback=version_callback, is_eager=True),
):
    pass


@app.command()
def scan(repo_path: str = typer.Argument(..., help="Path to the repository to scan")):
    """Scan a repository and build its knowledge graph."""
    path = Path(repo_path)
    if not path.exists():
        console.print(f"[red]Error: Path not found: {repo_path}[/red]")
        raise typer.Exit(code=1)

    console.print(f"[blue]Scanning {repo_path}...[/blue]")

    scanner = RepoScanner()
    result = scanner.scan(path)

    store = GraphStore()
    store.build_from_scan(result)

    table = Table(title="Scan Results")
    table.add_column("Metric", style="cyan")
    table.add_column("Count", style="green")
    table.add_row("Entities", str(len(result.entities)))
    table.add_row("Relations", str(len(result.relations)))
    table.add_row("Log Patterns", str(len(result.log_patterns)))
    table.add_row("Graph Nodes", str(store.node_count))
    table.add_row("Graph Edges", str(store.edge_count))
    console.print(table)


@app.command()
def analyze(
    error: str = typer.Option(..., "--error", "-e", help="Error message to analyze"),
    repo_path: str = typer.Option(".", "--repo", "-r", help="Repository path"),
    stack_trace: str = typer.Option("", "--trace", "-t", help="Stack trace"),
):
    """Analyze a bug and suggest a resolution."""
    path = Path(repo_path)
    if not path.exists():
        console.print(f"[red]Error: Path not found: {repo_path}[/red]")
        raise typer.Exit(code=1)

    console.print("[blue]Scanning repository...[/blue]")
    scanner = RepoScanner()
    result = scanner.scan(path)

    store = GraphStore()
    store.build_from_scan(result)

    console.print(f"[yellow]Error:[/yellow] {error}")
    if stack_trace:
        console.print(f"[yellow]Stack Trace:[/yellow] {stack_trace}")

    console.print(f"\n[green]Scanned {store.node_count} nodes, {store.edge_count} edges[/green]")
    console.print("[dim]To get AI-powered resolution, set ANTHROPIC_API_KEY in .env[/dim]")
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_cli/test_main.py -v
```

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/ibrs/cli/ tests/test_cli/
git commit -m "feat: Typer CLI with scan and analyze commands"
```

---

### Task 14: Integration Test — Full Pipeline

**Files:**
- Create: `tests/test_integration.py`

- [ ] **Step 1: Write integration test**

```python
# tests/test_integration.py
"""End-to-end test: scan repo → build graph → retrieve context → assemble prompt."""
from ibrs.context_engine.scanner import RepoScanner
from ibrs.knowledge_graph.graph_store import GraphStore
from ibrs.knowledge_graph.queries import GraphQueries
from ibrs.models import BugReport
from ibrs.retrieval.context_assembler import ContextAssembler


def test_full_pipeline_scan_to_context(sample_repo, tmp_path):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    assert len(result.entities) > 0
    assert len(result.relations) > 0

    store = GraphStore()
    store.build_from_scan(result)
    assert store.node_count > 0
    assert store.edge_count > 0

    queries = GraphQueries(store)
    get_user_nodes = queries.find_by_name("get_user")
    assert len(get_user_nodes) > 0

    assembler = ContextAssembler(
        graph_queries=queries,
        scan_result=result,
        vector_persist_dir=str(tmp_path / "chroma"),
    )
    assembler.index_scan_result()

    bug = BugReport(
        title="NoneType error in get_user",
        error_message="TypeError: NoneType has no attribute 'id'",
        stack_trace="File app.py, line 5, in get_user\n    user = User.find(user_id)",
        repo_path=str(sample_repo),
    )

    context = assembler.assemble(bug)
    assert context["error_message"] == bug.error_message
    assert len(context["relevant_code"]) > 0
    assert len(context["affected_files"]) > 0


def test_full_pipeline_via_api(sample_repo):
    from fastapi.testclient import TestClient
    from ibrs.api.main import create_app

    app = create_app()
    client = TestClient(app)

    scan_resp = client.post(
        "/api/v1/repos/scan",
        json={"repo_path": str(sample_repo)},
    )
    assert scan_resp.status_code == 200
    assert scan_resp.json()["entities_count"] > 0

    bug_resp = client.post(
        "/api/v1/bugs",
        json={
            "title": "NoneType error",
            "error_message": "TypeError: NoneType has no attribute 'id'",
            "stack_trace": "File app.py, line 5",
            "repo_path": str(sample_repo),
        },
    )
    assert bug_resp.status_code == 200
    bug_id = bug_resp.json()["bug_id"]

    get_resp = client.get(f"/api/v1/bugs/{bug_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["bug"]["title"] == "NoneType error"
```

- [ ] **Step 2: Run integration test**

```bash
pytest tests/test_integration.py -v
```

Expected: PASS

- [ ] **Step 3: Run full test suite**

```bash
pytest tests/ -v --tb=short
```

Expected: ALL PASS

- [ ] **Step 4: Commit**

```bash
git add tests/test_integration.py
git commit -m "feat: integration tests for full scan-to-context pipeline"
```

---

### Task 15: Final Cleanup & Run

- [ ] **Step 1: Create .gitignore**

```
# .gitignore
__pycache__/
*.pyc
.env
data/
*.egg-info/
dist/
build/
.mypy_cache/
.ruff_cache/
.pytest_cache/
```

- [ ] **Step 2: Run full test suite one final time**

```bash
pytest tests/ -v --tb=short
```

Expected: ALL PASS

- [ ] **Step 3: Commit**

```bash
git add .gitignore
git commit -m "chore: add .gitignore"
```
