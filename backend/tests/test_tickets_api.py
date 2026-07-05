import pytest
from httpx import AsyncClient

from tests.conftest import login


@pytest.mark.asyncio
async def test_reporter_can_create_ticket(client: AsyncClient):
    token = await login(client, "lako1@demo.local")
    response = await client.post(
        "/api/v1/tickets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Csöpög a fürdő csap",
            "description": "A fürdőszobában állandóan csöpög a csaptelep.",
            "location": "A/15",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["category"] == "WATER"
    assert data["status"] in {"ASSIGNED", "NEW"}


@pytest.mark.asyncio
async def test_technician_cannot_create_ticket(client: AsyncClient):
    token = await login(client, "szerelo1@demo.local")
    response = await client.post(
        "/api/v1/tickets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Teszt",
            "description": "Technikus nem hozhat létre jegyet.",
            "location": "X/01",
        },
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_ticket_validation_error(client: AsyncClient):
    token = await login(client, "lako1@demo.local")
    response = await client.post(
        "/api/v1/tickets",
        headers={"Authorization": f"Bearer {token}"},
        json={"title": "Rövid", "description": "kicsi", "location": "A"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_reporter_sees_own_tickets(client: AsyncClient):
    token = await login(client, "lako1@demo.local")
    response = await client.get("/api/v1/tickets", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    tickets = response.json()
    assert all(t["reporter_id"] == tickets[0]["reporter_id"] for t in tickets)


@pytest.mark.asyncio
async def test_technician_lists_assigned_tickets(client: AsyncClient):
    token = await login(client, "szerelo1@demo.local")
    response = await client.get("/api/v1/tickets", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert len(response.json()) >= 1


@pytest.mark.asyncio
async def test_list_tickets_supports_status_filter(client: AsyncClient):
    token = await login(client, "lako1@demo.local")
    response = await client.get(
        "/api/v1/tickets?status=RESOLVED",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert all(ticket["status"] == "RESOLVED" for ticket in response.json())


@pytest.mark.asyncio
async def test_admin_metrics_summary(client: AsyncClient):
    token = await login(client, "admin@demo.local")
    response = await client.get(
        "/api/v1/metrics/summary",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total_tickets"] >= 1
    assert "technician_load" in body


@pytest.mark.asyncio
async def test_reporter_cannot_read_metrics(client: AsyncClient):
    token = await login(client, "lako1@demo.local")
    response = await client.get(
        "/api/v1/metrics/summary",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_ai_evaluation_endpoint(client: AsyncClient):
    token = await login(client, "admin@demo.local")
    response = await client.get(
        "/api/v1/ai/evaluation",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["fallback_source"] == "rules"


@pytest.mark.asyncio
async def test_get_ticket_includes_similar_cases(client: AsyncClient):
    token = await login(client, "lako1@demo.local")
    create = await client.post(
        "/api/v1/tickets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Csöpög a mosogató csap",
            "description": "A konyhai csaptelep alatt víz gyűlik.",
            "location": "A/12",
        },
    )
    ticket_id = create.json()["id"]
    response = await client.get(
        f"/api/v1/tickets/{ticket_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert "similar_cases" in response.json()


@pytest.mark.asyncio
async def test_resolve_ticket_success(client: AsyncClient):
    token = await login(client, "szerelo1@demo.local")
    tickets = await client.get("/api/v1/tickets", headers={"Authorization": f"Bearer {token}"})
    ticket_id = next(t["id"] for t in tickets.json() if t["status"] != "RESOLVED")
    response = await client.post(
        f"/api/v1/tickets/{ticket_id}/resolve",
        headers={"Authorization": f"Bearer {token}"},
        json={"note_text": "A hibát a szerelvény cseréjével javítottam, tesztelve rendben."},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "RESOLVED"


@pytest.mark.asyncio
async def test_resolve_ticket_short_note_rejected(client: AsyncClient):
    token = await login(client, "szerelo1@demo.local")
    tickets = await client.get("/api/v1/tickets", headers={"Authorization": f"Bearer {token}"})
    ticket_id = next(t["id"] for t in tickets.json() if t["status"] != "RESOLVED")
    response = await client.post(
        f"/api/v1/tickets/{ticket_id}/resolve",
        headers={"Authorization": f"Bearer {token}"},
        json={"note_text": "rövid"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_reporter_cannot_resolve(client: AsyncClient):
    token = await login(client, "lako1@demo.local")
    response = await client.post(
        "/api/v1/tickets/1/resolve",
        headers={"Authorization": f"Bearer {token}"},
        json={"note_text": "Ez nem mehetne, mert bejelentő vagyok."},
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_forbidden_ticket_access(client: AsyncClient):
    reporter_token = await login(client, "lako2@demo.local")
    response = await client.get(
        "/api/v1/tickets/9999",
        headers={"Authorization": f"Bearer {reporter_token}"},
    )
    assert response.status_code == 404
