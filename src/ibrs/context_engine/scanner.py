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
