from fastapi.testclient import TestClient

from text_to_video_mvp.app import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_create_job_validation_rejects_empty_prompt():
    response = client.post("/api/jobs", json={"prompt": "", "duration_seconds": 8, "style": "cinematic"})
    assert response.status_code == 422


def test_unknown_job_404():
    response = client.get("/api/jobs/not-real")
    assert response.status_code == 404
