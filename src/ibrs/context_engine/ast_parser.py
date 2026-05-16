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
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                is_method = any(
                    isinstance(parent, ast.ClassDef)
                    for parent in ast.walk(tree)
                    if isinstance(getattr(parent, "body", None), list) and node in parent.body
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
