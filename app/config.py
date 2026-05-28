from typing import Optional

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    APP_ENV: str = "development"
    APP_NAME: str = "Product Management API"

    
     # WSO2 OAuth2
    WSO2_JWKS_URL: str
    WSO2_ISSUER: str
    WSO2_AUDIENCE: Optional[str] = None
    
    class Config:
        env_file = ".env"

settings = Settings()