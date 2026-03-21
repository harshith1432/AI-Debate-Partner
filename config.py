import os
from dotenv import load_dotenv
import re

load_dotenv()


def _clean_db_url(url: str) -> str:
    """Remove channel_binding from URL since psycopg2 doesn't support it."""
    if not url:
        return url
    url = re.sub(r'[&?]channel_binding=[^&]*', '', url)
    url = re.sub(r'\?&', '?', url)
    return url.rstrip('?&')


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "fallback-secret-key")
    SQLALCHEMY_DATABASE_URI = _clean_db_url(os.getenv("DATABASE_URL", ""))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
        "connect_args": {
            "sslmode": "require",
        }
    }
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "jwt-secret-fallback")
    JWT_ACCESS_TOKEN_EXPIRES = False
    HF_API_KEY = os.getenv("HF_API_KEY")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@debatepartner.ai")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin@123")


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig
}
