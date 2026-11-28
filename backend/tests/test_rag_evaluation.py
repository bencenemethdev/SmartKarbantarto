from app.api.schemas import ChatMessage
from app.services.assistant_service import build_retrieval_query
from app.services.rag_evaluation import summarize_ranks


def test_summarize_ranks_reports_hit_rates_and_mrr():
    assert summarize_ranks([1, 2, None, 4], top_k=3) == {
        "queries": 4,
        "hit_at_1": 0.25,
        "hit_at_k": 0.5,
        "mrr": 0.438,
    }


def test_summarize_ranks_handles_empty_evaluation_set():
    assert summarize_ranks([], top_k=5) == {
        "queries": 0,
        "hit_at_1": 0.0,
        "hit_at_k": 0.0,
        "mrr": 0.0,
    }


def test_retrieval_query_includes_recent_turns_for_follow_ups():
    history = [
        ChatMessage(role="user", content="A konyhai csap csöpög."),
        ChatMessage(role="assistant", content="Korábban tömítést cseréltek [#1]."),
    ]

    query = build_retrieval_query("Milyen alkatrészt cseréltek?", history)

    assert "A konyhai csap csöpög." in query
    assert "Milyen alkatrészt cseréltek?" in query
