"""
Tests for text detection models
"""
import pytest
from app.models.text import PerplexityDetector, TransformerClassifier, LinguisticAnalyzer


def test_linguistic_analyzer():
    """Test linguistic analyzer (no model loading required)"""
    analyzer = LinguisticAnalyzer()
    
    text = "This is a test sentence. It has multiple sentences. They vary in length."
    score, analysis = analyzer.detect(text)
    
    assert 0.0 <= score <= 1.0
    assert "features" in analysis
    assert "interpretation" in analysis


def test_linguistic_analyzer_features():
    """Test feature extraction"""
    analyzer = LinguisticAnalyzer()
    
    text = "Short sentence. Another short one. And one more."
    features = analyzer.extract_features(text)
    
    assert "avg_sentence_length" in features
    assert "vocabulary_diversity" in features
    assert "lexical_density" in features
    assert features["avg_sentence_length"] > 0


def test_linguistic_analyzer_empty():
    """Test with empty text"""
    analyzer = LinguisticAnalyzer()
    
    score, analysis = analyzer.detect("")
    
    assert score >= 0.0
    assert "features" in analysis

