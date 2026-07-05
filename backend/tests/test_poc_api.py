from fastapi.testclient import TestClient
from starlette.middleware.cors import CORSMiddleware

from app.poc import app


def _client() -> TestClient:
    return TestClient(app)


def _login(client: TestClient, email: str) -> dict[str, str]:
    response = client.post("/api/v1/auth/login", json={"email": email, "password": "demo1234"})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_poc_health_uses_in_memory_store():
    response = _client().get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["database"] == "in-memory"


def test_poc_login_and_me():
    client = _client()
    headers = _login(client, "lako1@demo.local")
    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["role"] == "REPORTER"


def test_poc_reporter_creates_assigned_ticket_with_ai_metadata():
    client = _client()
    headers = _login(client, "lako1@demo.local")
    response = client.post(
        "/api/v1/tickets",
        headers=headers,
        json={
            "title": "Csopog a csap",
            "description": "A furdoszobai csap alatt gyulik a viz es csopog a szerelveny.",
            "location": "A/15",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ASSIGNED"
    assert body["category"] == "WATER"
    assert body["assigned_to"] == 2
    assert body["similar_cases"]


def test_poc_ticket_filters_and_metrics():
    client = _client()
    reporter_headers = _login(client, "lako1@demo.local")
    filtered = client.get("/api/v1/tickets?status=RESOLVED", headers=reporter_headers)
    assert filtered.status_code == 200
    assert all(ticket["status"] == "RESOLVED" for ticket in filtered.json())

    admin_headers = _login(client, "admin@demo.local")
    metrics = client.get("/api/v1/metrics/summary", headers=admin_headers)
    assert metrics.status_code == 200
    assert metrics.json()["total_tickets"] >= 1


def test_poc_ai_evaluation_endpoint():
    client = _client()
    headers = _login(client, "admin@demo.local")
    response = client.get("/api/v1/ai/evaluation", headers=headers)
    assert response.status_code == 200
    assert response.json()["fallback_source"] == "rules"


def test_poc_technician_resolves_assigned_ticket():
    client = _client()
    headers = _login(client, "szerelo1@demo.local")
    response = client.post(
        "/api/v1/tickets/2/resolve",
        headers=headers,
        json={"note_text": "A radiator szelepet legtelenitettem, utana a futes ujra elindult."},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "RESOLVED"


def test_poc_reporter_cannot_resolve_ticket():
    client = _client()
    headers = _login(client, "lako1@demo.local")
    response = client.post(
        "/api/v1/tickets/3/resolve",
        headers=headers,
        json={"note_text": "Ez eleg hosszu jegyzet lenne, de reporter nem zarhat."},
    )
    assert response.status_code == 403


def test_poc_invalid_login_is_rejected():
    response = _client().post(
        "/api/v1/auth/login",
        json={"email": "lako1@demo.local", "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_poc_allows_vite_dev_server_origin():
    cors_middleware = next(middleware for middleware in app.user_middleware if middleware.cls is CORSMiddleware)
    assert "http://127.0.0.1:5173" in cors_middleware.kwargs["allow_origins"]
