from ibrs.models import (
    CodeEntity,
    CodeRelation,
    BugReport,
    Resolution,
    SeverityLevel,
    EntityType,
    RelationType,
)


def test_code_entity_creation():
    entity = CodeEntity(
        name="get_user",
        entity_type=EntityType.FUNCTION,
        file_path="app.py",
        line_start=4,
        line_end=7,
        source="def get_user(user_id: int) -> User: ...",
    )
    assert entity.name == "get_user"
    assert entity.entity_type == EntityType.FUNCTION
    assert entity.file_path == "app.py"
    assert entity.qualified_name == "app.get_user"


def test_code_relation_creation():
    rel = CodeRelation(
        source="app.get_user",
        target="models.User.find",
        relation_type=RelationType.CALLS,
    )
    assert rel.source == "app.get_user"
    assert rel.relation_type == RelationType.CALLS


def test_bug_report_creation():
    bug = BugReport(
        title="NoneType error in get_user",
        error_message="TypeError: NoneType has no attribute 'id'",
        stack_trace="File app.py, line 5, in get_user",
        repo_path="/path/to/repo",
    )
    assert bug.severity is None
    assert bug.status == "open"


def test_resolution_creation():
    res = Resolution(
        bug_id="bug-123",
        root_cause="User.find returns None when user_id doesn't exist",
        suggested_fix="Add null check before accessing user.id",
        confidence_score=85.0,
        affected_files=["app.py", "models.py"],
    )
    assert res.confidence_score == 85.0
    assert len(res.affected_files) == 2


def test_severity_levels():
    assert SeverityLevel.CRITICAL.value == "critical"
    assert SeverityLevel.HIGH.value == "high"
    assert SeverityLevel.MEDIUM.value == "medium"
    assert SeverityLevel.LOW.value == "low"
