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
