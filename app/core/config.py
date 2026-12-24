from pydantic_settings import SettingsConfigDict, BaseSettings
from pydantic import SecretStr
from typing import Literal

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"
    )

    openai_api_key: SecretStr
    chat_model_name: str
    database_url: SecretStr
    app_env: Literal["dev", "prod"]
    dev_password: SecretStr | None = None
    jwt_secret_key: SecretStr
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440
    allowed_origins: list[str] = ["http://localhost:5173"]


    @property
    def sqlalchemy_database_url(self) -> str:
        return self.database_url.get_secret_value().replace(
            "postgresql://",
            "postgresql+psycopg://",
            1,
        )

settings = Settings()