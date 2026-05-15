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
