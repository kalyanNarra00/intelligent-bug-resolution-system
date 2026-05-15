from ibrs.context_engine.flow_tracker import FlowTracker
from ibrs.models import RelationType


def test_extract_calls(sample_repo):
    tracker = FlowTracker()
    relations = tracker.extract_calls(sample_repo / "app.py")
    call_targets = [r.target for r in relations]
    assert "User.find" in call_targets
    assert "validate" in call_targets


def test_extract_calls_captures_source_function(sample_repo):
    tracker = FlowTracker()
    relations = tracker.extract_calls(sample_repo / "app.py")
    get_user_calls = [r for r in relations if r.source == "app.get_user"]
    targets = [r.target for r in get_user_calls]
    assert "User.find" in targets
    assert "validate" in targets


def test_build_call_graph(sample_repo):
    tracker = FlowTracker()
    call_graph = tracker.build_call_graph(sample_repo)
    assert "app.get_user" in call_graph
    assert "User.find" in call_graph["app.get_user"]


def test_get_execution_path(sample_repo):
    tracker = FlowTracker()
    tracker.build_call_graph(sample_repo)
    path = tracker.get_execution_path("app.get_user")
    assert len(path) > 0
    assert "app.get_user" in path


def test_relation_type_is_calls(sample_repo):
    tracker = FlowTracker()
    relations = tracker.extract_calls(sample_repo / "app.py")
    assert all(r.relation_type == RelationType.CALLS for r in relations)
