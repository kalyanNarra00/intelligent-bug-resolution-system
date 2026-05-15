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
