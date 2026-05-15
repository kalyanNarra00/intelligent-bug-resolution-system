from fastapi.testclient import TestClient

from ibrs.api.main import create_app


def test_scan_repo(sample_repo):
    app = create_app()
    client = TestClient(app)
    response = client.post(
        "/api/v1/repos/scan", json={"repo_path": str(sample_repo)}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["entities_count"] > 0
    assert data["relations_count"] > 0


def test_get_graph_after_scan(sample_repo):
    app = create_app()
    client = TestClient(app)
    client.post("/api/v1/repos/scan", json={"repo_path": str(sample_repo)})
    repo_id = sample_repo.name
    response = client.get(f"/api/v1/repos/{repo_id}/graph")
    assert response.status_code == 200
    data = response.json()
    assert data["node_count"] > 0
