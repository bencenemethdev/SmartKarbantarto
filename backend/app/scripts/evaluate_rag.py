"""Evaluate semantic retrieval against the bundled demo gold set."""

import asyncio
import json

from app.infra.database import async_session_factory
from app.services.rag_evaluation import evaluate_retrieval


async def main() -> None:
    async with async_session_factory() as session:
        results = await evaluate_retrieval(session)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
