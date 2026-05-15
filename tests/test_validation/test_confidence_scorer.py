from ibrs.validation.confidence_scorer import ConfidenceScorer
from ibrs.validation.static_analyzer import AnalysisResult


def test_perfect_score():
    scorer = ConfidenceScorer()
    score = scorer.compute(
        syntax_ok=True,
        static_analysis=AnalysisResult(passed=True),
        tests_passed=True,
        llm_review_ok=True,
    )
    assert score >= 90.0


def test_syntax_failure_zeroes():
    scorer = ConfidenceScorer()
    score = scorer.compute(
        syntax_ok=False,
        static_analysis=AnalysisResult(passed=False, errors=["syntax"]),
        tests_passed=False,
        llm_review_ok=False,
    )
    assert score == 0.0


def test_partial_score():
    scorer = ConfidenceScorer()
    score = scorer.compute(
        syntax_ok=True,
        static_analysis=AnalysisResult(passed=True, warnings=["unused import"]),
        tests_passed=False,
        llm_review_ok=True,
    )
    assert 0.0 < score < 90.0


def test_score_range():
    scorer = ConfidenceScorer()
    score = scorer.compute(
        syntax_ok=True,
        static_analysis=AnalysisResult(passed=True),
        tests_passed=True,
        llm_review_ok=False,
    )
    assert 0.0 <= score <= 100.0
