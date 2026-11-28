import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_production_requires_a_unique_long_jwt_secret():
    with pytest.raises(ValidationError):
        Settings(app_env="production", jwt_secret="change-me-in-production-use-long-random-string")


def test_production_accepts_a_strong_secret_and_explicit_origins():
    settings = Settings(
        app_env="production",
        jwt_secret="a" * 40,
        cors_origins="https://app.example.test",
    )
    assert settings.jwt_secret == "a" * 40


def test_rag_settings_reject_out_of_range_values():
    with pytest.raises(ValidationError):
        Settings(rag_top_k=11)

    with pytest.raises(ValidationError):
        Settings(rag_min_similarity=1.1)
