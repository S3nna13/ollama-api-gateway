"""Configuration."""
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    API_KEYS: str = ""
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_DAY: int = 1000
    DB_PATH: str = "./data/usage.db"
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: str = "*"

    @property
    def api_keys_list(self):
        return [k.strip() for k in self.API_KEYS.split(",") if k.strip()]

    class Config:
        env_file = ".env"

settings = Settings()
