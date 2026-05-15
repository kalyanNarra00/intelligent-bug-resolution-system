from __future__ import annotations

import re

from ibrs.models import SeverityLevel

_CRITICAL_PATTERNS = [
    r"FATAL", r"OOM", r"out of memory", r"segfault",
    r"connection.*pool.*exhaust", r"data.*corrupt", r"security", r"injection",
]

_HIGH_PATTERNS = [
    r"Error", r"Exception", r"TypeError", r"KeyError",
    r"AttributeError", r"NoneType", r"crash", r"fail",
]

_MEDIUM_PATTERNS = [
    r"Warning", r"deprecated", r"timeout", r"retry", r"slow",
]


class SeverityClassifier:
    def classify(self, error_message: str, affected_count: int = 1) -> SeverityLevel:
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

    def compute_blast_radius(self, affected_files: list[str], affected_functions: list[str]) -> float:
        file_score = min(len(affected_files) * 10.0, 50.0)
        func_score = min(len(affected_functions) * 5.0, 50.0)
        return file_score + func_score
