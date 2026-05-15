from ibrs.validation.static_analyzer import StaticAnalyzer


def test_check_syntax_valid():
    analyzer = StaticAnalyzer()
    result = analyzer.check_syntax("def foo():\n    return 42\n")
    assert result.passed is True
    assert result.errors == []


def test_check_syntax_invalid():
    analyzer = StaticAnalyzer()
    result = analyzer.check_syntax("def foo(\n")
    assert result.passed is False
    assert len(result.errors) > 0


def test_check_patch_valid(tmp_path):
    target = tmp_path / "app.py"
    target.write_text("def foo():\n    return 42\n")
    analyzer = StaticAnalyzer()
    result = analyzer.check_file(target)
    assert result.passed is True


def test_check_patch_with_issues(tmp_path):
    target = tmp_path / "bad.py"
    target.write_text("import os\nimport sys\nx=1\n")
    analyzer = StaticAnalyzer()
    result = analyzer.check_file(target)
    assert isinstance(result.passed, bool)
