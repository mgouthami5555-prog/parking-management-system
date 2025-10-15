from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "Parking Management System Demo"
    secret_key: str = "dev-secret-key-change-me"
    access_token_expire_minutes: int = 60 * 8
    algorithm: str = "HS256"
    database_url: str = "sqlite:///./parking.db"

    class Config:
        env_file = ".env"

settings = Settings()
