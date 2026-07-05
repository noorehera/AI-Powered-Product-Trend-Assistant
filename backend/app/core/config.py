from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://trend_user:trend_pass@localhost:5432/trend_assistant"
    database_url_sync: str = "postgresql://trend_user:trend_pass@localhost:5432/trend_assistant"
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"
    app_env: str = "development"
    secret_key: str = "change-me"
    upload_dir: str = "./data/uploads"
    cors_origins: str = "http://localhost:3000"
    dsld_api_base_url: str = "https://api.ods.od.nih.gov/dsld/v9"
    ocr_confidence_threshold: float = 0.6
    llm_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b-instruct"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

settings = Settings()
