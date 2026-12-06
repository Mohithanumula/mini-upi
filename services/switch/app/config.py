from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = ""
    bank_a_url: str = "http://localhost:8000"
    bank_b_url: str = "http://localhost:8002"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
