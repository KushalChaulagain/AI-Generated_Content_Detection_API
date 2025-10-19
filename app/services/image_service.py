"""
Image detection service implementing ensemble logic
Combines CNN, frequency analysis, and metadata analysis
"""
from typing import Tuple
import time
from app.models.image import CNNDetector, FrequencyAnalyzer, MetadataAnalyzer
from app.schemas.image import ImageDetectionResponse, ImageScores, ImageAnalysis
from app.core.config import get_settings
from PIL import Image


class ImageDetectionService:
    """Ensemble service for image AI detection"""
    
    def __init__(self):
        """Initialize image detection service"""
        self.settings = get_settings()
        
        # Initialize detection engines (lazy loading)
        self.cnn_detector = CNNDetector(
            cache_dir=self.settings.MODEL_CACHE_DIR
        )
        self.frequency_analyzer = FrequencyAnalyzer()
        self.metadata_analyzer = MetadataAnalyzer()
        
    def detect(self, image_path: str, options: dict = None) -> ImageDetectionResponse:
        """
        Detect if image is AI-generated using ensemble approach
        
        Args:
            image_path: Path to image file
            options: Additional detection options
            
        Returns:
            ImageDetectionResponse with results
        """
        start_time = time.time()
        
        # Get individual detector scores
        cnn_score, cnn_analysis = self.cnn_detector.detect(image_path)
        frequency_score, frequency_analysis = self.frequency_analyzer.detect(image_path)
        metadata_score, metadata_analysis = self.metadata_analyzer.detect(image_path)
        
        # Apply ensemble weights
        weights = {
            'cnn': self.settings.IMAGE_CNN_WEIGHT,
            'frequency': self.settings.IMAGE_FREQUENCY_WEIGHT,
            'metadata': self.settings.IMAGE_METADATA_WEIGHT
        }
        
        # Calculate weighted confidence
        confidence = (
            cnn_score * weights['cnn'] +
            frequency_score * weights['frequency'] +
            metadata_score * weights['metadata']
        )
        
        # Make final decision based on threshold
        is_ai_generated = confidence > self.settings.IMAGE_CONFIDENCE_THRESHOLD
        
        # Collect suspicious patterns
        suspicious_patterns = []
        
        if cnn_score > 0.65:
            interpretation = cnn_analysis.get('interpretation', '')
            if interpretation:
                suspicious_patterns.append(f"CNN: {interpretation}")
        
        if frequency_score > 0.65:
            interpretation = frequency_analysis.get('interpretation', '')
            if interpretation:
                suspicious_patterns.append(f"Frequency: {interpretation}")
        
        if metadata_score > 0.65:
            indicators = metadata_analysis.get('suspicious_indicators', [])
            suspicious_patterns.extend(indicators)
        
        # Get image metadata
        try:
            image = Image.open(image_path)
            dimensions = image.size
            file_format = image.format
            has_exif = metadata_analysis.get('has_exif', False)
        except Exception:
            dimensions = None
            file_format = None
            has_exif = False
        
        # Generate explanation
        explanation = self._generate_explanation(
            confidence,
            is_ai_generated,
            cnn_score,
            frequency_score,
            metadata_score
        )
        
        # Calculate processing time
        processing_time_ms = (time.time() - start_time) * 1000
        
        # Build response
        response = ImageDetectionResponse(
            is_ai_generated=is_ai_generated,
            confidence=confidence,
            scores=ImageScores(
                cnn_score=cnn_score,
                frequency_score=frequency_score,
                metadata_score=metadata_score
            ),
            analysis=ImageAnalysis(
                suspicious_patterns=suspicious_patterns,
                explanation=explanation,
                processing_time_ms=processing_time_ms,
                image_dimensions=dimensions,
                file_format=file_format,
                has_exif=has_exif,
                compression_artifacts=frequency_analysis.get('compression_score')
            )
        )
        
        return response
    
    def _generate_explanation(
        self,
        confidence: float,
        is_ai_generated: bool,
        cnn_score: float,
        frequency_score: float,
        metadata_score: float
    ) -> str:
        """Generate human-readable explanation"""
        
        if is_ai_generated:
            explanation = f"Image is classified as AI-generated with {confidence:.1%} confidence. "
            
            # Add specific indicators
            indicators = []
            if cnn_score > 0.75:
                indicators.append("CNN visual analysis")
            if frequency_score > 0.75:
                indicators.append("frequency anomalies")
            if metadata_score > 0.75:
                indicators.append("metadata patterns")
            
            if indicators:
                explanation += f"Strong indicators: {', '.join(indicators)}."
        else:
            explanation = f"Image appears to be authentic with {1-confidence:.1%} confidence. "
            explanation += "No strong AI generation indicators detected."
        
        return explanation
    
    def get_models_status(self) -> dict:
        """Get status of loaded models"""
        return {
            "cnn_detector": self.cnn_detector.is_loaded(),
            "frequency_analyzer": self.frequency_analyzer.is_loaded(),
            "metadata_analyzer": self.metadata_analyzer.is_loaded()
        }

