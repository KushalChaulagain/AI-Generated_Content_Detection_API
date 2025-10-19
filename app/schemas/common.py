"""
Common schemas shared across different modalities
"""
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: datetime
    models_loaded: Dict[str, bool]


class ModelInfo(BaseModel):
    """Information about loaded models"""
    modality: str
    model_name: str
    version: str
    loaded: bool
    size_mb: Optional[float] = None


class DetectionScores(BaseModel):
    """Base class for detection scores"""
    pass


class DetectionAnalysis(BaseModel):
    """Base class for detection analysis"""
    suspicious_patterns: List[str]
    explanation: str
    processing_time_ms: float

