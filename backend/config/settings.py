from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
import os

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Fikta.AI"
    app_version: str = "0.3.0"
    debug: bool = True

    # Global defaults
    default_locale: str = "en_US"
    max_rows: int = 100_000

    # Groq (LLM-only)
    groq_api_key: str = ""                         # <-- add in .env
    groq_model_rows: str = "llama3-8b-8192"          # fast + good JSON
    groq_model_schema: str ="llama3-8b-8192"  
    llm_temperature: float = 1
    llm_batch_size: int = 50                       # rows per parallel batch (tune 20–100)
    top_p: float = 0.85
    frequency_penalty: float = 0.3
    presence_penalty: float = 0.3
    
    # Files
    temp_dir: str = "./temp"

    # CORS
    cors_allow_origins: list[str] = Field(default_factory=lambda: ["*"])

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        os.makedirs(self.temp_dir, exist_ok=True)

settings = Settings()
