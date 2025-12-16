from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    database_url: str
    
    # Redis
    redis_url: str
    
    # Celery
    celery_broker_url: str
    celery_result_backend: str
    
    # JWT
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # AWS
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_s3_bucket: str = "goclean-data"
    aws_region: str = "us-east-1"
    
    # Stripe
    stripe_secret_key: Optional[str] = None
    
    # CORS
    allowed_origins: list = ["http://localhost:3000"]
    
    # App
    env: str = "development"
    debug: bool = True
    
    class Config:
        env_file = ".env"

settings = Settings()
