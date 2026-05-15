# tests/test_integration.py
"""End-to-end test: scan repo -> build graph -> retrieve context -> assemble prompt."""
from ibrs.context_engine.scanner import RepoScanner
from ibrs.knowledge_graph.graph_store import GraphStore
from ibrs.knowledge_graph.queries import GraphQueries
from ibrs.models import BugReport
from ibrs.retrieval.context_assembler import ContextAssembler


def test_full_pipeline_scan_to_context(sample_repo, tmp_path):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    assert len(result.entities) > 0
    assert len(result.relations) > 0

    store = GraphStore()
    store.build_from_scan(result)
    assert store.node_count > 0
    assert store.edge_count > 0

    queries = GraphQueries(store)
    get_user_nodes = queries.find_by_name("get_user")
    assert len(get_user_nodes) > 0

    assembler = ContextAssembler(
        graph_queries=queries,
        scan_result=result,
        vector_persist_dir=str(tmp_path / "chroma"),
    )
    assembler.index_scan_result()

    bug = BugReport(
        title="NoneType error in get_user",
        error_message="TypeError: NoneType has no attribute 'id'",
        stack_trace="File app.py, line 5, in get_user\n    user = User.find(user_id)",
        repo_path=str(sample_repo),
    )

    context = assembler.assemble(bug)
    assert context["error_message"] == bug.error_message
    assert len(context["relevant_code"]) > 0
    assert len(context["affected_files"]) > 0


def test_full_pipeline_via_api(sample_repo):
    from fastapi.testclient import TestClient
    from ibrs.api.main import create_app

    app = create_app()
    client = TestClient(app)

    scan_resp = client.post(
        "/api/v1/repos/scan",
        json={"repo_path": str(sample_repo)},
    )
    assert scan_resp.status_code == 200
    assert scan_resp.json()["entities_count"] > 0

    bug_resp = client.post(
        "/api/v1/bugs",
        json={
            "title": "NoneType error",
            "error_message": "TypeError: NoneType has no attribute 'id'",
            "stack_trace": "File app.py, line 5",
            "repo_path": str(sample_repo),
        },
    )
    assert bug_resp.status_code == 200
    bug_id = bug_resp.json()["bug_id"]

    get_resp = client.get(f"/api/v1/bugs/{bug_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["bug"]["title"] == "NoneType error"
