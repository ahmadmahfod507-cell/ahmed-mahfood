from enum import Enum
from pathlib import Path
from pydantic import SecretStr, FilePath
from pydantic_settings import BaseSettings, SettingsConfigDict


class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    llm_api_key: SecretStr
    llm_base_url: str
    llm_model: str
    log_level: LogLevel = LogLevel.INFO
    clinic_info_path: FilePath = Path("clinic_info.md")
    database_url: str


settings = Settings()
