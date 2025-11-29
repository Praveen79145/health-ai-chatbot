from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    NLP_ENGINE_URL: str = "http://localhost:9000"

    # pydantic v2 style config
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

settings = Settings()
