from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# .env fica na raiz do projeto (cortex/), três níveis acima deste arquivo
ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    database_url: str
    secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    test_database_url: str = "postgresql+psycopg://cortex:cortex@localhost:5433/cortex_test"
    llm_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_chat_model: str = "llama3.2:3b"   # ou qwen2.5:7b
    ollama_embed_model: str = "nomic-embed-text"

settings = Settings()
