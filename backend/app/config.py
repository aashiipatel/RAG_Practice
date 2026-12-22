import os
from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
    env_file=Path(__file__).resolve().parents[1] / ".env",
    extra="ignore"
)

    groq_api_key: str = ""
    llm_model: str = "llama-3.1-8b-instant"
    embedding_model: str = "all-MiniLM-L6-v2"

    chunk_size: int = 1000
    chunk_overlap: int = 200
    retrieval_top_k: int = 5

    upload_dir: str = os.path.join("backend", "storage", "uploads")
    vector_store_dir: str = os.path.join("backend", "storage", "vector_store")
    registry_path: str = os.path.join("backend", "storage", "documents.json")
    history_path: str = os.path.join("backend", "storage", "chat_history.json")

    cors_allow_origins: str = "http://localhost:5173,http://localhost:3000"

    max_history_turns: int = 6  # how many prior turns are folded into conversational context


@lru_cache
def get_settings() -> Settings:
    return Settings()
