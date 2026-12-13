from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    google_api_key: str = ""
    abuseipdb_key: str
    virustotal_key: str
    db_path: str = "data/checkpoints.sqlite"
    llm_model: str = "gemini-3.8-flash"
    request_timeout: int = 10
    llm_timeout: int = 60
    llm_max_retries: int = 2

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
