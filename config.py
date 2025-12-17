import logging
from pydantic_settings import BaseSettings, SettingsConfigDict


logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    BOT_TOKEN: str
    API_URL: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def __init__(self, **data):
        super().__init__(**data)
        logger.debug(f"BOT_TOKEN: {'*' * len(self.BOT_TOKEN)}")


settings = Settings()
