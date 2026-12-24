"""Application settings, read from environment variables or .env"""
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    PROJECT_NAME: str = "RAG IT Assistant"
    LOG_LEVEL: str = "INFO"

    # Security
    SECRET_KEY: str = Field(min_length=32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    # Comma-separated accounts allowed on /users and /admin/reindex
    ADMIN_EMAILS: str = ""

    DATABASE_URL: str

    # Retrieval
    PDF_PATH: str = "/app/data/raw/data.pdf"
    CHROMA_PERSIST_DIR: str = "data/vector_db/chroma"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    CHUNK_SIZE: int = 300
    CHUNK_OVERLAP: int = 50
    N_RESULTS: int = Field(default=10, ge=1, le=50)

    # Generation
    LLM_MODEL: str = "gemini-2.5-flash"
    GEMINI_API_KEY: str
    HF_TOKEN: str | None = None

    @property
    def admin_emails(self) -> set[str]:
        return {e.strip().lower() for e in self.ADMIN_EMAILS.split(",") if e.strip()}


settings = Settings()
