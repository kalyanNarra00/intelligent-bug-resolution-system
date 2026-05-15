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
