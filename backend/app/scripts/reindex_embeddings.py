"""Regenerate resolution-note embeddings with the configured provider."""

import asyncio

from sqlalchemy import select

from app.core.config import settings
from app.infra.database import async_session_factory
from app.infra.models import ResolutionNote, Ticket
from app.services.ticket_service import AIService


async def reindex_embeddings() -> int:
    if not settings.gemini_api_key:
        raise RuntimeError("Set GEMINI_API_KEY in .env before reindexing embeddings.")

    ai = AIService()
    async with async_session_factory() as session:
        rows = (
            await session.execute(
                select(ResolutionNote, Ticket)
                .join(Ticket, Ticket.id == ResolutionNote.ticket_id)
                .order_by(ResolutionNote.id)
            )
        ).all()
        if not rows:
            return 0

        updates = []
        for note, ticket in rows:
            embedding = await ai.embed_text(
                f"{ticket.description}. {note.note_text}",
                task_type="RETRIEVAL_DOCUMENT",
                title=ticket.title,
            )
            if embedding is None:
                raise RuntimeError(f"Could not create an embedding for resolution note {note.id}; no changes saved.")
            updates.append((note, embedding))

        for note, embedding in updates:
            note.embedding = embedding
            note.embedding_model = settings.gemini_embedding_model
        await session.commit()
        return len(updates)


if __name__ == "__main__":
    print(f"Reindexed {asyncio.run(reindex_embeddings())} resolution notes.")
