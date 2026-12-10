from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Miamzy API"
    app_version: str = "1.0.0"
    database_url: str
    test_database_url: str | None = None
    redis_url: str = "redis://localhost:6380/0"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()