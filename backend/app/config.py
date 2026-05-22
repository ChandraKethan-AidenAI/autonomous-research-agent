from pydantic_settings import BaseSettings
from typing import Optional
from pathlib import Path
import os

# Resolve .env from project root regardless of cwd.
# Works whether uvicorn runs from backend/ or project root.
_here = Path(__file__).resolve().parent          # backend/app/
_env_candidates = [
    _here / ".env",                               # backend/app/.env  (unlikely)
    _here.parent / ".env",                        # backend/.env
    _here.parent.parent / ".env",                 # project root .env  ← normal case
]
_env_file = next((str(p) for p in _env_candidates if p.exists()), ".env")


class Settings(BaseSettings):
    # Anthropic
    ANTHROPIC_API_KEY: Optional[str] = None
    ANTHROPIC_MODEL: str = "claude-haiku-4-5-20251001"

    # GCP Vertex AI (commented out — restore when switching back to Gemini)
    # GOOGLE_CLOUD_PROJECT: str = "your-gcp-project-id"
    # GOOGLE_CLOUD_LOCATION: str = "us-central1"
    # VERTEX_MODEL: str = "gemini-1.5-pro-preview-0409"
    # GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = None

    # Search
    TAVILY_API_KEY: Optional[str] = None
    SERPAPI_KEY: Optional[str] = None

    # LangSmith
    LANGCHAIN_TRACING_V2: bool = False
    LANGCHAIN_API_KEY: Optional[str] = None
    LANGCHAIN_PROJECT: str = "autonomous-research-agent"
    LANGCHAIN_ENDPOINT: str = "https://api.smith.langchain.com"

    # ChromaDB
    CHROMA_PERSIST_DIR: str = "./chroma_data"
    CHROMA_COLLECTION: str = "research_memory"

    # Agent
    CRITIC_CONFIDENCE_THRESHOLD: float = 0.7
    MAX_RETRY_COUNT: int = 2

    # Mock flags
    USE_MOCK_LLM: bool = True
    USE_MOCK_SEARCH: bool = True

    model_config = {"env_file": _env_file, "extra": "ignore"}


settings = Settings()

# Push LangSmith env vars so the SDK picks them up
if settings.LANGCHAIN_TRACING_V2:
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_ENDPOINT"] = settings.LANGCHAIN_ENDPOINT
    os.environ["LANGCHAIN_PROJECT"] = settings.LANGCHAIN_PROJECT
    if settings.LANGCHAIN_API_KEY:
        os.environ["LANGCHAIN_API_KEY"] = settings.LANGCHAIN_API_KEY
