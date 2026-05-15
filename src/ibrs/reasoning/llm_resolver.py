from __future__ import annotations

import json

import anthropic

from ibrs.models import BugReport, Resolution, SeverityLevel
from ibrs.reasoning.prompt_templates import build_fix_prompt, build_root_cause_prompt
from ibrs.reasoning.severity_classifier import SeverityClassifier


class LLMResolver:
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-6") -> None:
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

    def generate_fix(self, bug_id: str, root_cause: str, context: dict) -> Resolution:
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
