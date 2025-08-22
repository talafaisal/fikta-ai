from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    app_name: str = "Fikta.AI"
    app_version: str = "1.0.0"
    debug: bool = True
    openai_api_key: str = ""
    temp_dir: str = "./temp"
    
    class Config:
        env_file = ".env"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        os.makedirs(self.temp_dir, exist_ok=True)

settings = Settings()