from pydantic_settings import BaseSettings
import os
from typing import Optional


class Settings(BaseSettings):
    # Database settings
    database_url: str = os.getenv("DATABASE_URL", "postgresql://neondb_owner:npg_5ZR1GUIixTyJ@ep-lively-star-adp208l7-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require")
    
    # Auth settings
    secret_key: str = os.getenv("SECRET_KEY", "aiofhiodfhio34hhfigh@hjgiogh$gihergirogihgn9898")
    algorithm: str = os.getenv("ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    
    # OpenAI settings
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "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")
    
    # OpenRouter settings (fallback if OpenAI not available)
    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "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")
    openrouter_model: str = os.getenv("OPENROUTER_MODEL", "openai/gpt-3.5-turbo")
    
    # Application settings
    app_name: str = "Conversational Todo AI"
    app_version: str = "0.1.0"
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    environment: str = os.getenv("ENVIRONMENT", "development")
    
    # Server settings
    server_host: str = os.getenv("SERVER_HOST", "0.0.0.0")
    server_port: int = int(os.getenv("SERVER_PORT", "8000"))
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": True,
        "extra": "ignore"  # This will ignore extra environment variables
    }


# Create a single instance of settings
settings = Settings()


def get_settings():
    """Get the application settings."""
    return settings