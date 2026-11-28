from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.services.assistant_service import MaintenanceAssistant


@dataclass(frozen=True)
class RetrievalCase:
    question: str
    expected_title: str


RETRIEVAL_CASES = (
    RetrievalCase(
        "Mit javítottak meg, amikor a konyhai csap csöpögött?",
        "Csöpög a konyhai csap",
    ),
    RetrievalCase(
        "Mi volt a megoldás, amikor a hálószobai radiátor hideg maradt?",
        "Radiátor nem fűt a hálószobában",
    ),
    RetrievalCase(
        "Hogyan javították meg a nem működő folyosói kapcsolót?",
        "Folyosói kapcsoló nem működik",
    ),
    RetrievalCase(
        "Mit tettek, amikor a lift ajtaja nem csukódott be?",
        "A lift ajtaja nem csukódik",
    ),
    RetrievalCase(
        "Hogyan rögzítették a meglazult tárolópolcot?",
        "Meglazult a tároló polca",
    ),
)


def summarize_ranks(ranks: list[int | None], top_k: int) -> dict:
    total = len(ranks)
    if not total:
        return {"queries": 0, "hit_at_1": 0.0, "hit_at_k": 0.0, "mrr": 0.0}

    return {
        "queries": total,
        "hit_at_1": round(sum(rank == 1 for rank in ranks) / total, 3),
        "hit_at_k": round(sum(rank is not None and rank <= top_k for rank in ranks) / total, 3),
        "mrr": round(sum(1 / rank for rank in ranks if rank is not None) / total, 3),
    }


async def evaluate_retrieval(
    session: AsyncSession,
    assistant: MaintenanceAssistant | None = None,
) -> dict:
    assistant = assistant or MaintenanceAssistant()
    top_k = settings.rag_top_k
    ranks: list[int | None] = []
    cases = []

    for case in RETRIEVAL_CASES:
        sources = await assistant.retrieve_sources(session, case.question)
        rank = next(
            (index for index, source in enumerate(sources, start=1) if source.title == case.expected_title),
            None,
        )
        ranks.append(rank)
        cases.append(
            {
                "question": case.question,
                "expected_title": case.expected_title,
                "retrieved_titles": [source.title for source in sources],
                "relevant_rank": rank,
            }
        )

    return {**summarize_ranks(ranks, top_k), "top_k": top_k, "cases": cases}
