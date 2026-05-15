from ibrs.retrieval.context_assembler import ContextAssembler
from ibrs.context_engine.scanner import RepoScanner
from ibrs.knowledge_graph.graph_store import GraphStore
from ibrs.knowledge_graph.queries import GraphQueries
from ibrs.models import BugReport


def test_assemble_context(sample_repo, tmp_path):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)

    store = GraphStore()
    store.build_from_scan(result)
    queries = GraphQueries(store)

    assembler = ContextAssembler(
        graph_queries=queries,
        scan_result=result,
        vector_persist_dir=str(tmp_path / "chroma"),
    )
    assembler.index_scan_result()

    bug = BugReport(
        title="NoneType error",
        error_message="TypeError: NoneType has no attribute 'id'",
        stack_trace="File app.py, line 5, in get_user",
        repo_path=str(sample_repo),
    )

    context = assembler.assemble(bug)
    assert "error_message" in context
    assert "relevant_code" in context
    assert "dependency_context" in context
    assert "execution_flow" in context
    assert len(context["relevant_code"]) > 0


def test_assemble_includes_log_patterns(sample_repo, tmp_path):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)

    store = GraphStore()
    store.build_from_scan(result)
    queries = GraphQueries(store)

    assembler = ContextAssembler(
        graph_queries=queries,
        scan_result=result,
        vector_persist_dir=str(tmp_path / "chroma"),
    )
    assembler.index_scan_result()

    bug = BugReport(
        title="Validation error",
        error_message="Validation failed: object is None",
        repo_path=str(sample_repo),
    )

    context = assembler.assemble(bug)
    assert "log_patterns" in context
