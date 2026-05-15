from pathlib import Path

from ibrs.context_engine.ast_parser import ASTParser
from ibrs.models import EntityType


def test_parse_file_extracts_functions(sample_repo):
    parser = ASTParser()
    entities = parser.parse_file(sample_repo / "app.py")
    func_names = [e.name for e in entities if e.entity_type == EntityType.FUNCTION]
    assert "get_user" in func_names
    assert "list_users" in func_names


def test_parse_file_extracts_classes(sample_repo):
    parser = ASTParser()
    entities = parser.parse_file(sample_repo / "models.py")
    class_names = [e.name for e in entities if e.entity_type == EntityType.CLASS]
    assert "User" in class_names


def test_parse_file_extracts_methods(sample_repo):
    parser = ASTParser()
    entities = parser.parse_file(sample_repo / "models.py")
    method_names = [e.name for e in entities if e.entity_type == EntityType.METHOD]
    assert "find" in method_names
    assert "all" in method_names
    assert "__init__" in method_names


def test_parse_file_captures_source(sample_repo):
    parser = ASTParser()
    entities = parser.parse_file(sample_repo / "app.py")
    get_user = [e for e in entities if e.name == "get_user"][0]
    assert "def get_user" in get_user.source
    assert get_user.line_start > 0


def test_parse_file_captures_line_numbers(sample_repo):
    parser = ASTParser()
    entities = parser.parse_file(sample_repo / "app.py")
    get_user = [e for e in entities if e.name == "get_user"][0]
    assert get_user.line_start == 4
    assert get_user.line_end == 7


def test_parse_file_creates_module_entity(sample_repo):
    parser = ASTParser()
    entities = parser.parse_file(sample_repo / "app.py")
    modules = [e for e in entities if e.entity_type == EntityType.MODULE]
    assert len(modules) == 1
    assert modules[0].name == "app"


def test_parse_repo(sample_repo):
    parser = ASTParser()
    all_entities = parser.parse_repo(sample_repo)
    assert len(all_entities) > 0
    file_paths = {e.file_path for e in all_entities}
    assert any("app.py" in fp for fp in file_paths)
    assert any("models.py" in fp for fp in file_paths)
    assert any("utils.py" in fp for fp in file_paths)


def test_parse_nonexistent_file():
    parser = ASTParser()
    entities = parser.parse_file(Path("/nonexistent/file.py"))
    assert entities == []
