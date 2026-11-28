from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "SmartKarbantarto"
    app_env: str = "development"
    log_level: str = "INFO"

    database_url: str = "postgresql+asyncpg://smartcare:smartcare@localhost:5432/smartcare"
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = Field(default=480, gt=0)

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_embedding_model: str = "gemini-embedding-001"
    ai_classification_enabled: bool = True
    rag_top_k: int = Field(default=5, ge=1, le=10)
    rag_min_similarity: float = Field(default=0.35, ge=0, le=1)

    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_from: str = "noreply@smartkarbantarto.local"
    smtp_use_tls: bool = False

    cors_origins: str = "http://localhost:5173"
    default_technician_max_capacity: int = 5

    @model_validator(mode="after")
    def validate_production_security(self) -> "Settings":
        if self.app_env.lower() in {"prod", "production"}:
            if len(self.jwt_secret) < 32 or "change-me" in self.jwt_secret.lower() or "insecure" in self.jwt_secret.lower():
                raise ValueError("Production requires a unique JWT_SECRET of at least 32 characters.")
            if "*" in self.cors_origin_list:
                raise ValueError("Production CORS origins must be explicit; wildcard origins are not allowed.")
        return self

    @property
    def database_url_sync(self) -> str:
        return self.database_url.replace("+asyncpg", "")

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
