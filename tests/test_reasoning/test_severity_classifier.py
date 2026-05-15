from ibrs.reasoning.severity_classifier import SeverityClassifier
from ibrs.models import SeverityLevel


def test_classify_critical():
    classifier = SeverityClassifier()
    result = classifier.classify(
        error_message="FATAL: database connection pool exhausted",
        affected_count=15,
    )
    assert result == SeverityLevel.CRITICAL


def test_classify_high():
    classifier = SeverityClassifier()
    result = classifier.classify(
        error_message="TypeError: NoneType has no attribute 'id'",
        affected_count=5,
    )
    assert result == SeverityLevel.HIGH


def test_classify_medium():
    classifier = SeverityClassifier()
    result = classifier.classify(
        error_message="Warning: deprecated function usage",
        affected_count=2,
    )
    assert result == SeverityLevel.MEDIUM


def test_classify_low():
    classifier = SeverityClassifier()
    result = classifier.classify(
        error_message="Style issue: line too long",
        affected_count=1,
    )
    assert result == SeverityLevel.LOW


def test_blast_radius():
    classifier = SeverityClassifier()
    score = classifier.compute_blast_radius(
        affected_files=["app.py", "models.py", "utils.py"],
        affected_functions=["get_user", "find", "validate"],
    )
    assert 0.0 <= score <= 100.0
