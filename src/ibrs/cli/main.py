from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from ibrs.context_engine.scanner import RepoScanner
from ibrs.knowledge_graph.graph_store import GraphStore

app = typer.Typer(name="ibrs", help="Intelligent Bug Resolution System")
console = Console()


def version_callback(value: bool):
    if value:
        console.print("ibrs version 0.1.0")
        raise typer.Exit()


@app.callback()
def main(
    version: Optional[bool] = typer.Option(None, "--version", callback=version_callback, is_eager=True),
):
    pass


@app.command()
def scan(repo_path: str = typer.Argument(..., help="Path to the repository to scan")):
    """Scan a repository and build its knowledge graph."""
    path = Path(repo_path)
    if not path.exists():
        console.print(f"[red]Error: Path not found: {repo_path}[/red]")
        raise typer.Exit(code=1)

    console.print(f"[blue]Scanning {repo_path}...[/blue]")

    scanner = RepoScanner()
    result = scanner.scan(path)

    store = GraphStore()
    store.build_from_scan(result)

    table = Table(title="Scan Results")
    table.add_column("Metric", style="cyan")
    table.add_column("Count", style="green")
    table.add_row("Entities", str(len(result.entities)))
    table.add_row("Relations", str(len(result.relations)))
    table.add_row("Log Patterns", str(len(result.log_patterns)))
    table.add_row("Graph Nodes", str(store.node_count))
    table.add_row("Graph Edges", str(store.edge_count))
    console.print(table)


@app.command()
def analyze(
    error: str = typer.Option(..., "--error", "-e", help="Error message to analyze"),
    repo_path: str = typer.Option(".", "--repo", "-r", help="Repository path"),
    stack_trace: str = typer.Option("", "--trace", "-t", help="Stack trace"),
):
    """Analyze a bug and suggest a resolution."""
    path = Path(repo_path)
    if not path.exists():
        console.print(f"[red]Error: Path not found: {repo_path}[/red]")
        raise typer.Exit(code=1)

    console.print("[blue]Scanning repository...[/blue]")
    scanner = RepoScanner()
    result = scanner.scan(path)

    store = GraphStore()
    store.build_from_scan(result)

    console.print(f"[yellow]Error:[/yellow] {error}")
    if stack_trace:
        console.print(f"[yellow]Stack Trace:[/yellow] {stack_trace}")

    console.print(f"\n[green]Scanned {store.node_count} nodes, {store.edge_count} edges[/green]")
    console.print("[dim]To get AI-powered resolution, set ANTHROPIC_API_KEY in .env[/dim]")
