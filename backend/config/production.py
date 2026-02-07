"""
Production configuration for the AI-powered Todo Chatbot.
"""
import os
from pydantic_settings import BaseSettings


class ProductionConfig(BaseSettings):
    """
    Configuration settings for production environment.
    """
    # Database settings
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")

    # OpenAI settings
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    # Authentication settings
    BETTER_AUTH_SECRET: str = os.getenv("BETTER_AUTH_SECRET", "")

    # Application settings
    APP_NAME: str = "AI-Powered Todo Chatbot API"
    DEBUG: bool = False
    VERSION: str = "1.0.0"

    # Security settings
    ALLOWED_HOSTS: list = ["todo-chatbot.example.com", "www.todo-chatbot.example.com"]

    # CORS settings
    BACKEND_CORS_ORIGINS: list = [
        "https://todo-chatbot.example.com",
        "https://www.todo-chatbot.example.com"
    ]

    # Performance settings
    MAX_CONCURRENT_REQUESTS: int = 100
    REQUEST_TIMEOUT: int = 30  # seconds

    # Logging settings
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 60  # requests per minute per IP

    # Cache settings
    REDIS_URL: str = os.getenv("REDIS_URL", "")
    CACHE_TTL_SECONDS: int = 3600  # 1 hour

    class Config:
        env_file = ".env"


# Create instance of config
config = ProductionConfig()