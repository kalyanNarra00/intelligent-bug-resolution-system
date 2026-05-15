from fastapi.testclient import TestClient

from ibrs.api.main import create_app


def test_submit_bug():
    app = create_app()
    client = TestClient(app)
    response = client.post(
        "/api/v1/bugs",
        json={
            "title": "NoneType error in get_user",
            "error_message": "TypeError: NoneType has no attribute 'id'",
            "stack_trace": "File app.py, line 5",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "bug_id" in data
    assert data["status"] == "received"


def test_get_bug():
    app = create_app()
    client = TestClient(app)
    submit = client.post(
        "/api/v1/bugs", json={"title": "Test bug", "error_message": "Error"}
    )
    bug_id = submit.json()["bug_id"]
    response = client.get(f"/api/v1/bugs/{bug_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["bug"]["title"] == "Test bug"


def test_get_nonexistent_bug():
    app = create_app()
    client = TestClient(app)
    response = client.get("/api/v1/bugs/nonexistent-id")
    assert response.status_code == 200
    assert "error" in response.json()
