from typer.testing import CliRunner
from ibrs.cli.main import app

runner = CliRunner()

def test_cli_version():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.stdout

def test_cli_scan(sample_repo):
    result = runner.invoke(app, ["scan", str(sample_repo)])
    assert result.exit_code == 0
    assert "Scanning" in result.stdout or "entities" in result.stdout.lower() or "Scan" in result.stdout

def test_cli_scan_nonexistent():
    result = runner.invoke(app, ["scan", "/nonexistent/path"])
    assert result.exit_code != 0 or "error" in result.stdout.lower() or "not found" in result.stdout.lower()
