from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[3]

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

LOCAL_DATABASE_URL = f"sqlite:///{DATA_DIR / 'campusconnect.db'}"


class Settings(BaseSettings):

    APP_NAME: str = "CampusConnect"

    DATABASE_URL: str = LOCAL_DATABASE_URL

    SECRET_KEY: str

    ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()
