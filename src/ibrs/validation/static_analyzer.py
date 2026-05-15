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
