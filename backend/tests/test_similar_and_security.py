import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes import maintenance_assistant
from app.core.config import settings
from app.infra.models import ResolutionNote
from app.scripts.seed import clear_data, seed_data
from app.services.assistant_service import constrain_citations
from app.services.ticket_service import (
    AIService,
    SimilarCaseService,
    hash_password,
    verify_password,
)


def test_password_hash_and_verify():
    hashed = hash_password("demo1234")
    assert verify_password("demo1234", hashed)
    assert not verify_password("wrong", hashed)


@pytest.mark.asyncio
async def test_embed_text_without_api_key(monkeypatch):
    monkeypatch.setattr("app.services.ticket_service.settings.gemini_api_key", "")
    ai = AIService()
    embedding = await ai.embed_text("Teszt szöveg embeddinghez.")
    assert embedding is None


@pytest.mark.asyncio
async def test_similar_cases_returns_resolved(db_session: AsyncSession, monkeypatch):
    async def fake_embed_text(self, text: str, task_type: str = "RETRIEVAL_QUERY") -> list[float]:
        return [1.0, *([0.0] * 767)]

    monkeypatch.setattr(AIService, "embed_text", fake_embed_text)
    notes = (await db_session.scalars(select(ResolutionNote))).all()
    for note in notes:
        note.embedding = [1.0, *([0.0] * 767)]
        note.embedding_model = settings.gemini_embedding_model
    await db_session.commit()

    service = SimilarCaseService()
    results = await service.find_similar(
        db_session,
        category="WATER",
        title="Csöpög a csap",
        description="A konyhai csaptelep alatt víz gyűlik.",
        limit=3,
    )
    assert len(results) >= 1
    assert "note_text" in results[0]


@pytest.mark.asyncio
async def test_similar_cases_excludes_embeddings_from_other_models(db_session: AsyncSession, monkeypatch):
    async def fake_embed_text(self, text: str, task_type: str = "RETRIEVAL_QUERY") -> list[float]:
        return [1.0, *([0.0] * 767)]

    monkeypatch.setattr(AIService, "embed_text", fake_embed_text)
    notes = (await db_session.scalars(select(ResolutionNote))).all()
    for note in notes:
        note.embedding = [1.0, *([0.0] * 767)]
        note.embedding_model = "retired-embedding-model"
    await db_session.commit()

    results = await SimilarCaseService().find_similar(
        db_session,
        category="WATER",
        title="Csöpög a csap",
        description="A konyhai csap alatt víz gyűlik.",
    )
    assert results == []


@pytest.mark.asyncio
async def test_seed_records_model_for_real_embeddings(db_session: AsyncSession, monkeypatch):
    vector = [1.0, *([0.0] * 767)]

    async def fake_embed_text(self, text: str, task_type: str = "RETRIEVAL_QUERY", title=None) -> list[float]:
        return vector

    monkeypatch.setattr(AIService, "embed_text", fake_embed_text)
    await clear_data(db_session)
    await seed_data(db_session)

    notes = (await db_session.scalars(select(ResolutionNote))).all()
    assert len(notes) == 5
    assert all(note.embedding is not None for note in notes)
    assert all(note.embedding_model == settings.gemini_embedding_model for note in notes)


@pytest.mark.asyncio
async def test_ai_classify_fallback_without_key():
    ai = AIService()
    result = await ai.classify("Csöpög a csap", "Víz folyik a mosogató alatt.", "A/01")
    assert result.category == "WATER"
    assert result.source == "rules"


@pytest.mark.asyncio
async def test_assistant_requires_authentication(client):
    response = await client.post("/api/v1/assistant/chat", json={"question": "Mit tegyek a csöpögő csappal?"})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_assistant_reports_missing_api_key(client, monkeypatch):
    from tests.conftest import login

    token = await login(client, "lako1@demo.local")
    monkeypatch.setattr("app.services.assistant_service.settings.gemini_api_key", "")
    response = await client.post(
        "/api/v1/assistant/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"question": "Mit tegyek a csöpögő csappal?"},
    )
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "AI_NOT_CONFIGURED"


@pytest.mark.asyncio
async def test_assistant_returns_retrieved_case_as_source(client, db_session, monkeypatch):
    vector = [1.0, *([0.0] * 767)]

    async def fake_embed_text(text: str, task_type: str = "QUESTION_ANSWERING") -> list[float]:
        return vector

    async def fake_generate_answer(question, history, sources):
        return f"A korábbi megoldás szerint ellenőrizd a tömítést [#{sources[0].ticket_id}]."

    note = await db_session.scalar(select(ResolutionNote))
    assert note is not None
    expected_ticket_id = note.ticket_id
    note.embedding = vector
    note.embedding_model = settings.gemini_embedding_model
    await db_session.commit()
    monkeypatch.setattr(settings, "gemini_api_key", "test-key")
    monkeypatch.setattr(maintenance_assistant.ai, "embed_text", fake_embed_text)
    monkeypatch.setattr(maintenance_assistant, "_generate_answer", fake_generate_answer)

    from tests.conftest import login

    token = await login(client, "lako1@demo.local")
    response = await client.post(
        "/api/v1/assistant/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"question": "Mit tegyek a csöpögő csappal?"},
    )

    assert response.status_code == 200
    body = response.json()
    assert f"[#{expected_ticket_id}]" in body["answer"]
    assert body["sources"][0]["ticket_id"] == expected_ticket_id
    assert body["sources"][0]["similarity"] == 1.0


def test_assistant_removes_unretrieved_citations_and_adds_real_sources():
    from app.api.schemas import AssistantSource

    sources = [
        AssistantSource(ticket_id=7, title="Csöpög a csap", category="WATER", note_text="Tömítéscsere", similarity=0.9)
    ]
    answer = constrain_citations("A csapot javították [#999].", sources)
    assert "[#999]" not in answer
    assert "[#7]" in answer
