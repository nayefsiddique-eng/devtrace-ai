import secrets
from functools import lru_cache
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict

_ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", str(_ROOT_ENV)),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "DEVTRACE AI"
    app_env: str = "development"
    log_level: str = "INFO"
    allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    database_url: str = "sqlite:///./devtrace_ai.db"

    hindsight_base_url: str = "http://localhost:8888"
    hindsight_api_key: str = ""
    hindsight_bank_prefix: str = "devtrace"
    hindsight_timeout_seconds: float = 15.0
    hindsight_strict_live: bool = False

    llm_provider: str = "groq"
    llm_model: str = "openai/gpt-oss-120b"
    groq_api_key: str = ""
    openai_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434"
    github_token: str = ""

    max_upload_size_mb: int = 10
    rate_limit_requests_per_minute: int = 120
    default_org_id: str = "org-acme-engineering"
    auth_secret_key: str = secrets.token_urlsafe(32)
    session_ttl_seconds: int = 86400
    allow_demo_auth: bool = True

    @property
    def cors_origins(self) -> List[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
