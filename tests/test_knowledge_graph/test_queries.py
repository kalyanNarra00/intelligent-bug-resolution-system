from ibrs.context_engine.scanner import RepoScanner
from ibrs.knowledge_graph.graph_store import GraphStore
from ibrs.knowledge_graph.queries import GraphQueries


def _build_graph(sample_repo) -> tuple[GraphStore, GraphQueries]:
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    store = GraphStore()
    store.build_from_scan(result)
    return store, GraphQueries(store)


def test_find_entity_by_name(sample_repo):
    store, queries = _build_graph(sample_repo)
    results = queries.find_by_name("get_user")
    assert len(results) > 0
    assert any("get_user" in r for r in results)


def test_get_impact_radius(sample_repo):
    store, queries = _build_graph(sample_repo)
    nodes = queries.find_by_name("get_user")
    if nodes:
        impacted = queries.get_impact_radius(nodes[0], depth=2)
        assert len(impacted) > 0


def test_find_path_between(sample_repo):
    store, queries = _build_graph(sample_repo)
    app_nodes = queries.find_by_name("get_user")
    validate_nodes = queries.find_by_name("validate")
    if app_nodes and validate_nodes:
        path = queries.find_path(app_nodes[0], validate_nodes[0])
        assert path is not None
        assert len(path) >= 2


def test_get_functions_in_file(sample_repo):
    store, queries = _build_graph(sample_repo)
    funcs = queries.get_entities_in_file("app.py")
    assert len(funcs) > 0


def test_get_error_patterns(sample_repo):
    store, queries = _build_graph(sample_repo)
    errors = queries.get_error_log_patterns()
    assert len(errors) > 0
