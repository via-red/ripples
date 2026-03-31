from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Ripples"

    # CORS Settings
    BACKEND_CORS_ORIGINS: list = ["*"]

    # Database Settings
    POSTGRES_SERVER: str = "postgres"
    POSTGRES_USER: str = "ripples"
    POSTGRES_PASSWORD: str = "ripples123"
    POSTGRES_DB: str = "ripples"
    DATABASE_URL: Optional[str] = None

    # Neo4j Settings
    NEO4J_URI: str = "bolt://neo4j:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "ripples123"

    # Redis Settings
    REDIS_URL: str = "redis://redis:6379/0"

    # Celery Settings
    CELERY_BROKER_URL: str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/0"

    # LLM Settings
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: Optional[str] = None
    LLM_MODEL: str = "gpt-4o-mini"

    # Tushare Settings
    TUSHARE_TOKEN: Optional[str] = None

    # DataFlow Settings
    DATAFLOW_URL: str = "http://localhost:8080"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()