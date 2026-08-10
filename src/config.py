from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str
    openai_organization: str | None = None
    openai_project_name: str | None = None

    embedding_model: str

    database_url: str

    chunk_max_tokens: int = 512
    chunk_overlap_tokens: int = 64


settings = Settings()  # type: ignore[call-arg]
