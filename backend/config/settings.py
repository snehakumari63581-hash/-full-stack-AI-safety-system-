"""
Application settings — reads from environment variables with sensible defaults.
"""
import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-in-production-super-secret-key")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # MongoDB (optional)
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB: str = "content_safety"

    # File uploads
    MAX_IMAGE_SIZE_MB: int = 10
    MAX_VIDEO_SIZE_MB: int = 200
    UPLOAD_DIR: str = os.path.join(os.path.dirname(__file__), "../../uploads")

    # CORS
    ALLOWED_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173", "*"]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
