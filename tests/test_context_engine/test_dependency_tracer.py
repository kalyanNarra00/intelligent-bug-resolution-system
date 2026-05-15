from ibrs.context_engine.dependency_tracer import DependencyTracer
from ibrs.models import RelationType


def test_trace_imports(sample_repo):
    tracer = DependencyTracer()
    relations = tracer.trace_file(sample_repo / "app.py", sample_repo)
    import_rels = [r for r in relations if r.relation_type == RelationType.IMPORTS]
    targets = [r.target for r in import_rels]
    assert "models" in targets
    assert "utils" in targets


def test_trace_specific_imports(sample_repo):
    tracer = DependencyTracer()
    relations = tracer.trace_file(sample_repo / "app.py", sample_repo)
    import_rels = [r for r in relations if r.relation_type == RelationType.IMPORTS]
    sources = [r.source for r in import_rels]
    assert all(s == "app" for s in sources)


def test_trace_stdlib_import(sample_repo):
    tracer = DependencyTracer()
    relations = tracer.trace_file(sample_repo / "utils.py", sample_repo)
    import_rels = [r for r in relations if r.relation_type == RelationType.IMPORTS]
    targets = [r.target for r in import_rels]
    assert "logging" in targets


def test_trace_repo(sample_repo):
    tracer = DependencyTracer()
    all_relations = tracer.trace_repo(sample_repo)
    assert len(all_relations) > 0
    modules_with_imports = {r.source for r in all_relations}
    assert "app" in modules_with_imports


def test_build_dependency_graph(sample_repo):
    tracer = DependencyTracer()
    graph = tracer.build_dependency_graph(sample_repo)
    assert "app" in graph
    assert "models" in graph["app"]
    assert "utils" in graph["app"]
