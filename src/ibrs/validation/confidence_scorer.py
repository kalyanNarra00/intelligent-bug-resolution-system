from __future__ import annotations

from ibrs.validation.static_analyzer import AnalysisResult


class ConfidenceScorer:
    def compute(self, syntax_ok: bool, static_analysis: AnalysisResult, tests_passed: bool, llm_review_ok: bool) -> float:
        if not syntax_ok:
            return 0.0
        score = 0.0
        score += 30.0 if syntax_ok else 0.0
        score += 25.0 if static_analysis.passed else 10.0
        if static_analysis.warnings:
            score -= min(len(static_analysis.warnings) * 2.0, 10.0)
        score += 25.0 if tests_passed else 0.0
        score += 20.0 if llm_review_ok else 0.0
        return max(0.0, min(100.0, score))
