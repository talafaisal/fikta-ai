import os
from pathlib import Path
from typing import Optional

try:
    from pydantic_settings import BaseSettings
except ImportError:
    # Fallback for older pydantic versions
    from pydantic import BaseSettings

# Load .env file explicitly
from dotenv import load_dotenv

# Find .env file - check current directory and parent directories
env_path = None
current_dir = Path(__file__).parent
for i in range(3):  # Check up to 3 levels up
    potential_env = current_dir / ".env"
    if potential_env.exists():
        env_path = potential_env
        break
    current_dir = current_dir.parent

if env_path:
    load_dotenv(env_path)
    print(f"Loaded .env from: {env_path}")
else:
    load_dotenv()  # Try default locations
    print("Using default .env loading")

class Settings(BaseSettings):
    # LLM
    openai_api_key: str
    openai_model: str = "gpt-4"
    groq_api_key: Optional[str] = None
    groq_model: str = "llama-3.3-70b-versatile"  # 👈 add this

    # App
    app_name: str = "Fikta.AI"
    app_version: str = "1.0.0"
    
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        # Try multiple .env file locations
        env_file_encoding = 'utf-8'

# Initialize settings with error handling
try:
    settings = Settings()
    print("Settings initialized successfully")
    print(f"OpenAI model: {settings.openai_model}")
except Exception as e:
    print(f"Error initializing settings: {e}")
    print("Available environment variables:")
    for key in os.environ:
        if any(x in key.upper() for x in ['OPENAI', 'API', 'APP']):
            print(f"  {key}: {'SET' if os.environ[key] else 'EMPTY'}")
    raise