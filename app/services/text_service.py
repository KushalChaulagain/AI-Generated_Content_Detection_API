"""
Text detection service implementing ensemble logic
Combines perplexity, classifier, and linguistic analysis
"""
from typing import Tuple
import time
from app.models.text import PerplexityDetector, TransformerClassifier, LinguisticAnalyzer
from app.schemas.text import TextDetectionResponse, TextScores, TextAnalysis
from app.core.config import get_settings


class TextDetectionService:
    """Ensemble service for text AI detection"""
    
    def __init__(self):
        """Initialize text detection service"""
        self.settings = get_settings()
        
        # Initialize detection engines (lazy loading)
        self.perplexity_detector = PerplexityDetector(
            cache_dir=self.settings.MODEL_CACHE_DIR
        )
        self.transformer_classifier = TransformerClassifier(
            cache_dir=self.settings.MODEL_CACHE_DIR
        )
        self.linguistic_analyzer = LinguisticAnalyzer()
        
    def detect(self, text: str, options: dict = None) -> TextDetectionResponse:
        """
        Detect if text is AI-generated using ensemble approach
        
        Args:
            text: Input text to analyze
            options: Additional detection options
            
        Returns:
            TextDetectionResponse with results
        """
        start_time = time.time()
        
        # Get individual detector scores
        perplexity_score, perplexity_analysis = self.perplexity_detector.detect(text)
        classifier_score, classifier_analysis = self.transformer_classifier.detect(text)
        linguistic_score, linguistic_analysis = self.linguistic_analyzer.detect(text)
        
        # Apply ensemble weights
        weights = {
            'perplexity': self.settings.TEXT_PERPLEXITY_WEIGHT,
            'classifier': self.settings.TEXT_CLASSIFIER_WEIGHT,
            'linguistic': self.settings.TEXT_LINGUISTIC_WEIGHT
        }
        
        # Calculate weighted confidence
        confidence = (
            perplexity_score * weights['perplexity'] +
            classifier_score * weights['classifier'] +
            linguistic_score * weights['linguistic']
        )
        
        # Make final decision based on threshold
        is_ai_generated = confidence > self.settings.TEXT_CONFIDENCE_THRESHOLD
        
        # Collect suspicious patterns
        suspicious_patterns = []
        
        if perplexity_score > 0.6:
            interpretation = perplexity_analysis.get('interpretation', '')
            if interpretation:
                suspicious_patterns.append(f"Perplexity: {interpretation}")
        
        if classifier_score > 0.6:
            interpretation = classifier_analysis.get('interpretation', '')
            if interpretation:
                suspicious_patterns.append(f"Classifier: {interpretation}")
        
        if linguistic_score > 0.6:
            patterns = linguistic_analysis.get('suspicious_patterns', [])
            suspicious_patterns.extend(patterns)
        
        # Generate explanation
        explanation = self._generate_explanation(
            confidence,
            is_ai_generated,
            perplexity_score,
            classifier_score,
            linguistic_score
        )
        
        # Calculate processing time
        processing_time_ms = (time.time() - start_time) * 1000
        
        # Build response
        response = TextDetectionResponse(
            is_ai_generated=is_ai_generated,
            confidence=confidence,
            scores=TextScores(
                perplexity_score=perplexity_score,
                classifier_score=classifier_score,
                linguistic_score=linguistic_score
            ),
            analysis=TextAnalysis(
                suspicious_patterns=suspicious_patterns,
                explanation=explanation,
                processing_time_ms=processing_time_ms,
                perplexity_value=perplexity_analysis.get('perplexity'),
                vocabulary_diversity=linguistic_analysis.get('features', {}).get('vocabulary_diversity'),
                avg_sentence_length=linguistic_analysis.get('features', {}).get('avg_sentence_length')
            )
        )
        
        return response
    
    def _generate_explanation(
        self,
        confidence: float,
        is_ai_generated: bool,
        perplexity_score: float,
        classifier_score: float,
        linguistic_score: float
    ) -> str:
        """Generate human-readable explanation"""
        
        if is_ai_generated:
            explanation = f"Text is classified as AI-generated with {confidence:.1%} confidence. "
            
            # Add specific indicators
            indicators = []
            if perplexity_score > 0.7:
                indicators.append("low perplexity")
            if classifier_score > 0.7:
                indicators.append("transformer classification")
            if linguistic_score > 0.7:
                indicators.append("linguistic patterns")
            
            if indicators:
                explanation += f"Strong indicators: {', '.join(indicators)}."
        else:
            explanation = f"Text appears to be human-written with {1-confidence:.1%} confidence. "
            explanation += "No strong AI generation indicators detected."
        
        return explanation
    
    def get_models_status(self) -> dict:
        """Get status of loaded models"""
        return {
            "perplexity_detector": self.perplexity_detector.is_loaded(),
            "transformer_classifier": self.transformer_classifier.is_loaded(),
            "linguistic_analyzer": self.linguistic_analyzer.is_loaded()
        }

