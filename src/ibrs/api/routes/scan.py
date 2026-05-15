from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from ibrs.context_engine.scanner import RepoScanner
from ibrs.knowledge_graph.graph_store import GraphStore

router = APIRouter()
_graphs: dict[str, GraphStore] = {}


class ScanRequest(BaseModel):
    repo_path: str


class ScanResponse(BaseModel):
    repo_id: str
    entities_count: int
    relations_count: int
    log_patterns_count: int
    status: str


@router.post("/repos/scan", response_model=ScanResponse)
def scan_repo(request: ScanRequest):
    scanner = RepoScanner()
    result = scanner.scan(Path(request.repo_path))
    store = GraphStore()
    store.build_from_scan(result)
    repo_id = Path(request.repo_path).name
    _graphs[repo_id] = store
    return ScanResponse(
        repo_id=repo_id,
        entities_count=len(result.entities),
        relations_count=len(result.relations),
        log_patterns_count=len(result.log_patterns),
        status="completed",
    )


@router.get("/repos/{repo_id}/graph")
def get_graph(repo_id: str):
    store = _graphs.get(repo_id)
    if not store:
        return {"error": "Repository not scanned"}
    return {
        "repo_id": repo_id,
        "node_count": store.node_count,
        "edge_count": store.edge_count,
        "nodes": store.nodes[:50],
    }
