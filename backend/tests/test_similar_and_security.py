import pytest
from sqlalchemy.ext.asyncio import AsyncSession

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
async def test_embed_text_without_api_key():
    ai = AIService()
    embedding = await ai.embed_text("Teszt szöveg embeddinghez.")
    assert embedding is not None
    assert len(embedding) == 768


@pytest.mark.asyncio
async def test_similar_cases_returns_resolved(db_session: AsyncSession):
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
async def test_ai_classify_fallback_without_key():
    ai = AIService()
    result = await ai.classify("Csöpög a csap", "Víz folyik a mosogató alatt.", "A/01")
    assert result.category == "WATER"
    assert result.source == "rules"
