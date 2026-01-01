from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://teampulse:teampulse@postgres:5432/teampulse"
    redis_url: str = "redis://redis:6379/0"
    mongo_url: str = "mongodb://mongo:27017"
    api_key: str = "dev-key"
    cache_ttl_seconds: int = 45
    aggregation_interval_seconds: int = 60


settings = Settings()
