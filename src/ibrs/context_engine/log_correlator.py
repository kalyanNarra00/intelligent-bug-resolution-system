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
