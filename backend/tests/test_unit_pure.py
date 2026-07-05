import pytest
from jose import JWTError

from app.core.config import Settings
from app.domain.enums import (
    ACTIVE_TICKET_STATUSES,
    MIN_RESOLUTION_NOTE_LENGTH,
    TicketCategory,
    TicketPriority,
    TicketStatus,
    UserRole,
)
from app.services.ticket_service import (
    ClassificationResult,
    classify_with_rules,
    create_access_token,
    decode_access_token,
)


def test_settings_defaults():
    settings = Settings()
    assert settings.app_name == "SmartKarbantarto"
    assert "postgresql" in settings.database_url


def test_settings_cors_list():
    settings = Settings(cors_origins="http://a.com, http://b.com")
    assert settings.cors_origin_list == ["http://a.com", "http://b.com"]


def test_settings_sync_url():
    settings = Settings(database_url="postgresql+asyncpg://u:p@h/d")
    assert settings.database_url_sync == "postgresql://u:p@h/d"


def test_user_roles():
    assert UserRole.REPORTER.value == "REPORTER"
    assert UserRole.TECHNICIAN.value == "TECHNICIAN"


def test_active_ticket_statuses():
    assert TicketStatus.NEW.value in ACTIVE_TICKET_STATUSES
    assert TicketStatus.RESOLVED.value not in ACTIVE_TICKET_STATUSES


def test_min_resolution_note_length():
    assert MIN_RESOLUTION_NOTE_LENGTH >= 20


def test_ticket_categories_count():
    assert len(TicketCategory) == 5


def test_create_and_decode_token():
    token = create_access_token(42, UserRole.ADMIN.value)
    payload = decode_access_token(token)
    assert payload["sub"] == "42"
    assert payload["role"] == UserRole.ADMIN.value


def test_invalid_token_raises():
    with pytest.raises(JWTError):
        decode_access_token("not-a-valid-token")


def test_classification_result_metadata():
    result = ClassificationResult("WATER", "HIGH", "summary", 0.9, "test")
    meta = result.to_metadata()
    assert meta["source"] == "test"
    assert meta["confidence"] == 0.9


@pytest.mark.parametrize(
    "text,expected",
    [
        ("nincs fűtés otthon", TicketCategory.HEATING.value),
        ("villanykapcsoló hibás", TicketCategory.ELECTRIC.value),
        ("lift beragadt", TicketCategory.COMMON_AREA.value),
    ],
)
def test_classify_rules_keywords(text, expected):
    result = classify_with_rules("Hiba", text)
    assert result.category == expected


def test_classify_rules_default_other():
    result = classify_with_rules("Zaj", "Ismeretlen hang a padlásról")
    assert result.category == TicketCategory.OTHER.value
    assert result.priority == TicketPriority.MEDIUM.value
