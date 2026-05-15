from __future__ import annotations

import json

import anthropic


class LLMReviewer:
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-6") -> None:
        self._client = anthropic.Anthropic(api_key=api_key)
        self._model = model

    def review(self, root_cause: str, suggested_fix: str, fix_patch: str) -> dict:
        prompt = f"""Review this bug fix for correctness.

Root Cause: {root_cause}
Suggested Fix: {suggested_fix}
Patch:
{fix_patch}

Respond in JSON:
{{"approved": true/false, "concerns": ["concern1"], "reasoning": "why"}}"""

        response = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        return json.loads(response.content[0].text)
