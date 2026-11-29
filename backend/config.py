import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-this-development-secret")
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///janaseva.db")
    SQLALCHEMY_DATABASE_URI = (
        f"sqlite:///{PROJECT_ROOT / 'janaseva.db'}"
        if DATABASE_URL == "sqlite:///janaseva.db"
        else DATABASE_URL
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
    GROQ_TEXT_MODEL = os.getenv("GROQ_TEXT_MODEL", "openai/gpt-oss-20b")
    GROQ_AUDIO_MODEL = os.getenv("GROQ_AUDIO_MODEL", "whisper-large-v3-turbo")
    AI_ENABLED = os.getenv("AI_ENABLED", "true").lower() == "true"

    DEMO_USERNAME = os.getenv("DEMO_USERNAME", "municipality")
    DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "Demo@12345")

    MAX_CONTENT_LENGTH = 15 * 1024 * 1024  
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False  
