"""
Schemas for image detection endpoints
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class ImageDetectionRequest(BaseModel):
    """Request schema for image detection"""
    options: Optional[dict] = Field(default={}, description="Additional detection options")
    
    class Config:
        json_schema_extra = {
            "example": {
                "options": {"check_metadata": True}
            }
        }


class ImageScores(BaseModel):
    """Individual scores from image detection engines"""
    cnn_score: float = Field(..., description="Score from CNN-based detection (0-1)")
    frequency_score: float = Field(..., description="Score from frequency analysis (0-1)")
    metadata_score: float = Field(..., description="Score from metadata analysis (0-1)")


class ImageAnalysis(BaseModel):
    """Detailed analysis of image detection"""
    suspicious_patterns: List[str] = Field(default_factory=list)
    explanation: str
    processing_time_ms: float
    image_dimensions: Optional[tuple] = None
    file_format: Optional[str] = None
    has_exif: Optional[bool] = None
    compression_artifacts: Optional[float] = None


class ImageDetectionResponse(BaseModel):
    """Response schema for image detection"""
    is_ai_generated: bool = Field(..., description="Final classification result")
    confidence: float = Field(..., description="Overall confidence score (0-1)", ge=0, le=1)
    scores: ImageScores = Field(..., description="Individual detection engine scores")
    analysis: ImageAnalysis = Field(..., description="Detailed analysis")
    
    class Config:
        json_schema_extra = {
            "example": {
                "is_ai_generated": True,
                "confidence": 0.78,
                "scores": {
                    "cnn_score": 0.82,
                    "frequency_score": 0.75,
                    "metadata_score": 0.76
                },
                "analysis": {
                    "suspicious_patterns": [
                        "Abnormal frequency spectrum detected",
                        "Missing camera metadata"
                    ],
                    "explanation": "Image shows characteristics typical of AI generation",
                    "processing_time_ms": 532.1,
                    "image_dimensions": (1024, 1024),
                    "file_format": "PNG",
                    "has_exif": False,
                    "compression_artifacts": 0.15
                }
            }
        }

