# app/core/config.py

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    BOT_TOKEN: str
    WEBHOOK_SECRET_KEY: str
    WEBHOOK_URL: str
    DATABASE_URL: str
    MIGRATION_DATABASE_URL: str
    ADMIN_ID: int
    IS_LOCAL: bool
    SERVER_IP: str
    SERVER_USER: str
    SERVER_PASSWORD: str
    model_config = SettingsConfigDict(env_file=".env")

# MANA SHU QATORNI QO'SHING:
settings = Settings()