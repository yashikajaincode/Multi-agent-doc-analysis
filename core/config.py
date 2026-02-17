from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

# Loads all config from .env file. Add new settings here as fields.
# Access anywhere with: from core.config import get_settings; settings = get_settings()

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    groq_api_key: str = ""
    llm_model: str = "llama-3.3-70b-versatile"

    mcp_server_host: str = "127.0.0.1"
    mcp_server_port: int = 8000
    mcp_server_url: str = "http://127.0.0.1:8000"

    knowledge_base_dir: str = "./knowledge_base"
    chroma_persist_dir: str = "./chroma_db"
    retrieval_top_k: int = 5
    chunk_size: int = 400
    chunk_overlap: int = 80

    manager_max_tokens: int = 512
    specialist_max_tokens: int = 1024
    llm_temperature: float = 0.2

    log_level: str = "INFO"
    log_format: str = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
