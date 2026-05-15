from ibrs.context_engine.scanner import RepoScanner
from ibrs.models import EntityType, RelationType


def test_scan_repo_returns_entities(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    assert len(result.entities) > 0


def test_scan_repo_returns_relations(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    assert len(result.relations) > 0


def test_scan_repo_returns_log_patterns(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    assert len(result.log_patterns) > 0


def test_scan_repo_returns_call_graph(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    assert len(result.call_graph) > 0


def test_scan_result_has_all_entity_types(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    types_found = {e.entity_type for e in result.entities}
    assert EntityType.FUNCTION in types_found
    assert EntityType.CLASS in types_found
    assert EntityType.MODULE in types_found


def test_scan_result_has_import_relations(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    import_rels = [r for r in result.relations if r.relation_type == RelationType.IMPORTS]
    assert len(import_rels) > 0


def test_scan_result_has_call_relations(sample_repo):
    scanner = RepoScanner()
    result = scanner.scan(sample_repo)
    call_rels = [r for r in result.relations if r.relation_type == RelationType.CALLS]
    assert len(call_rels) > 0
