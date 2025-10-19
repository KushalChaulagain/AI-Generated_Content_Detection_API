"""
Schemas for text detection endpoints
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class TextDetectionRequest(BaseModel):
    """Request schema for text detection"""
    text: str = Field(..., description="Text content to analyze", max_length=10000)
    options: Optional[dict] = Field(default={}, description="Additional detection options")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "This is a sample text that needs to be analyzed for AI generation.",
                "options": {}
            }
        }


class TextScores(BaseModel):
    """Individual scores from text detection engines"""
    perplexity_score: float = Field(..., description="Score from perplexity-based detection (0-1)")
    classifier_score: float = Field(..., description="Score from transformer classifier (0-1)")
    linguistic_score: float = Field(..., description="Score from linguistic analysis (0-1)")


class TextAnalysis(BaseModel):
    """Detailed analysis of text detection"""
    suspicious_patterns: List[str] = Field(default_factory=list)
    explanation: str
    processing_time_ms: float
    perplexity_value: Optional[float] = None
    vocabulary_diversity: Optional[float] = None
    avg_sentence_length: Optional[float] = None


class TextDetectionResponse(BaseModel):
    """Response schema for text detection"""
    is_ai_generated: bool = Field(..., description="Final classification result")
    confidence: float = Field(..., description="Overall confidence score (0-1)", ge=0, le=1)
    scores: TextScores = Field(..., description="Individual detection engine scores")
    analysis: TextAnalysis = Field(..., description="Detailed analysis")
    
    class Config:
        json_schema_extra = {
            "example": {
                "is_ai_generated": True,
                "confidence": 0.85,
                "scores": {
                    "perplexity_score": 0.82,
                    "classifier_score": 0.91,
                    "linguistic_score": 0.78
                },
                "analysis": {
                    "suspicious_patterns": [
                        "Low perplexity detected",
                        "Uniform sentence structure"
                    ],
                    "explanation": "Text shows characteristics typical of AI-generated content",
                    "processing_time_ms": 245.5,
                    "perplexity_value": 15.3,
                    "vocabulary_diversity": 0.72,
                    "avg_sentence_length": 18.5
                }
            }
        }

