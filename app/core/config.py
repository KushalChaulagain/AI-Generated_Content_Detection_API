"""
Configuration management for the API
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_VERSION: str = "v1"
    DEBUG: bool = True
    
    # Model Configuration
    MODEL_CACHE_DIR: str = "./models"
    MAX_TEXT_LENGTH: int = 10000
    MAX_IMAGE_SIZE: int = 10485760  # 10MB
    MAX_VIDEO_SIZE: int = 104857600  # 100MB
    MAX_VIDEO_DURATION: int = 300  # 5 minutes
    
    # Detection Thresholds
    TEXT_CONFIDENCE_THRESHOLD: float = 0.6
    IMAGE_CONFIDENCE_THRESHOLD: float = 0.65
    VIDEO_CONFIDENCE_THRESHOLD: float = 0.7
    
    # Ensemble Weights - Text
    TEXT_PERPLEXITY_WEIGHT: float = 0.25
    TEXT_CLASSIFIER_WEIGHT: float = 0.50
    TEXT_LINGUISTIC_WEIGHT: float = 0.25
    
    # Ensemble Weights - Image
    IMAGE_CNN_WEIGHT: float = 0.40
    IMAGE_FREQUENCY_WEIGHT: float = 0.30
    IMAGE_METADATA_WEIGHT: float = 0.30
    
    # Ensemble Weights - Video
    VIDEO_FRAME_WEIGHT: float = 0.50
    VIDEO_TEMPORAL_WEIGHT: float = 0.30
    VIDEO_AUDIO_WEIGHT: float = 0.20
    
    # Database
    DATABASE_URL: str = "sqlite:///./detection_results.db"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()

