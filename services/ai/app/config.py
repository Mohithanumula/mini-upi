from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    ollama_url: str = "http://localhost:11434"
    embed_model: str = "nomic-embed-text"
    chat_model: str = "llama3.2:3b"
    docs_dir: str = "docs/help"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
