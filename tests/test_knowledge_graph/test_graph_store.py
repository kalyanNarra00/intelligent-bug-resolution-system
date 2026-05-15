import json
from pathlib import Path

from ibrs.knowledge_graph.graph_store import GraphStore
from ibrs.models import CodeEntity, CodeRelation, EntityType, RelationType


def test_add_entity():
    store = GraphStore()
    entity = CodeEntity(
        name="get_user",
        entity_type=EntityType.FUNCTION,
        file_path="app.py",
        line_start=4,
        line_end=7,
    )
    store.add_entity(entity)
    assert store.has_node(entity.qualified_name)


def test_add_relation():
    store = GraphStore()
    e1 = CodeEntity(name="get_user", entity_type=EntityType.FUNCTION, file_path="app.py")
    e2 = CodeEntity(name="find", entity_type=EntityType.METHOD, file_path="models.py")
    store.add_entity(e1)
    store.add_entity(e2)
    rel = CodeRelation(
        source=e1.qualified_name,
        target=e2.qualified_name,
        relation_type=RelationType.CALLS,
    )
    store.add_relation(rel)
    assert store.has_edge(e1.qualified_name, e2.qualified_name)


def test_get_neighbors():
    store = GraphStore()
    e1 = CodeEntity(name="get_user", entity_type=EntityType.FUNCTION, file_path="app.py")
    e2 = CodeEntity(name="find", entity_type=EntityType.METHOD, file_path="models.py")
    store.add_entity(e1)
    store.add_entity(e2)
    store.add_relation(
        CodeRelation(
            source=e1.qualified_name,
            target=e2.qualified_name,
            relation_type=RelationType.CALLS,
        )
    )
    neighbors = store.get_neighbors(e1.qualified_name)
    assert e2.qualified_name in neighbors


def test_node_count():
    store = GraphStore()
    store.add_entity(CodeEntity(name="a", entity_type=EntityType.FUNCTION, file_path="a.py"))
    store.add_entity(CodeEntity(name="b", entity_type=EntityType.FUNCTION, file_path="b.py"))
    assert store.node_count == 2


def test_build_from_scan_result(sample_repo):
    from ibrs.context_engine.scanner import RepoScanner

    scanner = RepoScanner()
    scan_result = scanner.scan(sample_repo)

    store = GraphStore()
    store.build_from_scan(scan_result)
    assert store.node_count > 0
    assert store.edge_count > 0


def test_save_and_load(tmp_path):
    store = GraphStore()
    store.add_entity(CodeEntity(name="a", entity_type=EntityType.FUNCTION, file_path="a.py"))
    path = tmp_path / "graph.json"
    store.save(path)
    assert path.exists()

    loaded = GraphStore.load(path)
    assert loaded.node_count == 1
