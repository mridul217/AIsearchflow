from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "SearchFlow.ai"
    API_V1_STR: str = "/api/v1"
    
    # LLM Settings
    OPENAI_API_KEY: Optional[str] = None
    OPENROUTER_API_KEY: Optional[str] = None
    DEFAULT_MODEL: str = "gpt-4o-mini" # or "openrouter/openai/gpt-3.5-turbo"
    
    # Vector DB Settings
    PINECONE_API_KEY: Optional[str] = None
    PINECONE_INDEX_NAME: str = "searchflow-index"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    # Database
    DATABASE_URL: Optional[str] = None # Postgres

    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()
