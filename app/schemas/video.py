"""
Schemas for video detection endpoints
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class VideoDetectionRequest(BaseModel):
    """Request schema for video detection"""
    options: Optional[dict] = Field(default={}, description="Additional detection options")
    
    class Config:
        json_schema_extra = {
            "example": {
                "options": {"analyze_audio": True, "frame_sample_rate": 5}
            }
        }


class VideoScores(BaseModel):
    """Individual scores from video detection engines"""
    frame_score: float = Field(..., description="Score from frame-by-frame analysis (0-1)")
    temporal_score: float = Field(..., description="Score from temporal consistency (0-1)")
    audio_score: float = Field(..., description="Score from audio analysis (0-1)")


class VideoAnalysis(BaseModel):
    """Detailed analysis of video detection"""
    suspicious_patterns: List[str] = Field(default_factory=list)
    explanation: str
    processing_time_ms: float
    video_duration: Optional[float] = None
    frame_count: Optional[int] = None
    resolution: Optional[tuple] = None
    fps: Optional[float] = None
    suspicious_frames: Optional[List[int]] = Field(default_factory=list)


class VideoDetectionResponse(BaseModel):
    """Response schema for video detection"""
    is_ai_generated: bool = Field(..., description="Final classification result")
    confidence: float = Field(..., description="Overall confidence score (0-1)", ge=0, le=1)
    scores: VideoScores = Field(..., description="Individual detection engine scores")
    analysis: VideoAnalysis = Field(..., description="Detailed analysis")
    
    class Config:
        json_schema_extra = {
            "example": {
                "is_ai_generated": True,
                "confidence": 0.82,
                "scores": {
                    "frame_score": 0.85,
                    "temporal_score": 0.80,
                    "audio_score": 0.78
                },
                "analysis": {
                    "suspicious_patterns": [
                        "Temporal inconsistencies detected",
                        "Unnatural facial movements",
                        "Audio-visual sync anomalies"
                    ],
                    "explanation": "Video shows characteristics of deepfake/AI generation",
                    "processing_time_ms": 3542.8,
                    "video_duration": 15.5,
                    "frame_count": 465,
                    "resolution": (1920, 1080),
                    "fps": 30.0,
                    "suspicious_frames": [45, 78, 134, 256]
                }
            }
        }

