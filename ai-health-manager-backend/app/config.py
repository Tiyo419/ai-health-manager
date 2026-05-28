import secrets

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # DeepSeek
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    # JWT
    jwt_secret_key: str = secrets.token_urlsafe(32)
    jwt_algorithm: str = "HS256"
    jwt_expire_hours: int = 24

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/health.db"

    # Rate limiting
    rate_limit_general: int = 100
    rate_limit_window_minutes: int = 15
    rate_limit_llm: int = 20
    rate_limit_llm_window_minutes: int = 60

    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:8000"

    # Environment
    environment: str = "development"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
