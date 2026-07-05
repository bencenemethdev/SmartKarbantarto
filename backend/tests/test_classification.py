import pytest

from app.domain.enums import TicketCategory, TicketPriority
from app.services.ticket_service import classify_with_rules


@pytest.mark.parametrize(
    "title,description,expected_category,expected_priority",
    [
        ("Csöpög a csap", "A konyhában folyamatosan csöpög a víz.", TicketCategory.WATER.value, TicketPriority.MEDIUM.value),
        ("Nincs fűtés", "A radiátor hideg maradt.", TicketCategory.HEATING.value, TicketPriority.HIGH.value),
        ("Villany hiba", "Nincs áram a folyosón.", TicketCategory.ELECTRIC.value, TicketPriority.HIGH.value),
        ("Lift nem megy", "A lift leállt a földszinten.", TicketCategory.COMMON_AREA.value, TicketPriority.URGENT.value),
        ("Egyéb probléma", "Valami furcsa zaj hallatszik.", TicketCategory.OTHER.value, TicketPriority.MEDIUM.value),
    ],
)
def test_classify_with_rules(title, description, expected_category, expected_priority):
    result = classify_with_rules(title, description)
    assert result.category == expected_category
    assert result.priority == expected_priority
    assert result.source == "rules"
    assert 0 <= result.confidence <= 1


def test_classify_metadata_shape():
    result = classify_with_rules("Víz", "Csöpög")
    meta = result.to_metadata()
    assert set(meta.keys()) == {"category", "priority", "summary", "confidence", "source"}


def test_hash_embedding_deterministic():
    from app.services.ticket_service import _hash_embedding

    a = _hash_embedding("hello")
    b = _hash_embedding("hello")
    c = _hash_embedding("world")
    assert a == b
    assert a != c
    assert len(a) == 768


def test_cosine_distance_same_vector():
    from app.services.ticket_service import _cosine_distance

    vector = [1.0, 0.0, 0.0]
    assert _cosine_distance(vector, vector) == pytest.approx(0.0)


def test_cosine_distance_orthogonal():
    from app.services.ticket_service import _cosine_distance

    assert _cosine_distance([1.0, 0.0], [0.0, 1.0]) == pytest.approx(1.0)
