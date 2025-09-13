"""
Configuration Management for AI Health Chatbot
"""

import os
from typing import List, Optional
from pydantic import BaseSettings, validator


class Settings(BaseSettings):
    """Application settings"""
    
    # Application Configuration
    APP_NAME: str = "AI-Health-Chatbot-Odisha"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    
    # Database Configuration
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "health_chatbot"
    POSTGRES_USER: str = "chatbot_user"
    POSTGRES_PASSWORD: str = ""
    
    # Redis Configuration
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    
    # Rasa Configuration
    RASA_SERVER_URL: str = "http://localhost:5005"
    RASA_MODEL_PATH: str = "./models/trained"
    RASA_LOG_LEVEL: str = "INFO"
    
    # WhatsApp Business API
    WHATSAPP_ACCESS_TOKEN: Optional[str] = None
    WHATSAPP_PHONE_NUMBER_ID: Optional[str] = None
    WHATSAPP_VERIFY_TOKEN: Optional[str] = None
    WHATSAPP_WEBHOOK_URL: Optional[str] = None
    
    # SMS Integration
    SMS_PROVIDER: str = "twilio"
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    TWILIO_PHONE_NUMBER: Optional[str] = None
    
    # Government Health Database Integration
    HEALTH_DB_API_URL: str = "https://api.odisha-health.gov.in"
    HEALTH_DB_API_KEY: Optional[str] = None
    HEALTH_DB_CLIENT_ID: Optional[str] = None
    HEALTH_DB_CLIENT_SECRET: Optional[str] = None
    
    # Language Configuration
    DEFAULT_LANGUAGE: str = "odia"
    SUPPORTED_LANGUAGES: List[str] = ["odia", "hindi", "english"]
    TRANSLATION_API_KEY: Optional[str] = None
    
    # Security
    JWT_SECRET_KEY: Optional[str] = None
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    ENCRYPTION_KEY: Optional[str] = None
    
    # Monitoring & Analytics
    PROMETHEUS_PORT: int = 8000
    GRAFANA_URL: str = "http://localhost:3000"
    ANALYTICS_DB_URL: Optional[str] = None
    
    # Deployment
    DOCKER_REGISTRY: Optional[str] = None
    KUBERNETES_NAMESPACE: str = "health-chatbot"
    CLOUD_PROVIDER: str = "aws"
    REGION: str = "ap-south-1"
    
    # External APIs
    WEATHER_API_KEY: Optional[str] = None
    DISEASE_OUTBREAK_API_URL: str = "https://disease-surveillance-api.gov.in"
    VACCINATION_SCHEDULE_API_URL: str = "https://vaccination-api.gov.in"
    
    @validator("SUPPORTED_LANGUAGES", pre=True)
    def parse_languages(cls, v):
        if isinstance(v, str):
            return [lang.strip() for lang in v.split(",")]
        return v
    
    @property
    def database_url(self) -> str:
        """Get database URL"""
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    @property
    def redis_url(self) -> str:
        """Get Redis URL"""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()