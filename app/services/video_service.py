"""
Video detection service implementing ensemble logic
Combines frame, temporal, and audio analysis
"""
from typing import Tuple
import time
from app.models.video import FrameAnalyzer, TemporalAnalyzer, AudioAnalyzer
from app.schemas.video import VideoDetectionResponse, VideoScores, VideoAnalysis
from app.core.config import get_settings
import cv2


class VideoDetectionService:
    """Ensemble service for video AI/deepfake detection"""
    
    def __init__(self):
        """Initialize video detection service"""
        self.settings = get_settings()
        
        # Initialize detection engines (lazy loading)
        self.frame_analyzer = FrameAnalyzer(
            cache_dir=self.settings.MODEL_CACHE_DIR
        )
        self.temporal_analyzer = TemporalAnalyzer()
        self.audio_analyzer = AudioAnalyzer()
        
    def detect(self, video_path: str, options: dict = None) -> VideoDetectionResponse:
        """
        Detect if video is AI-generated/deepfake using ensemble approach
        
        Args:
            video_path: Path to video file
            options: Additional detection options (e.g., frame_sample_rate, analyze_audio)
            
        Returns:
            VideoDetectionResponse with results
        """
        start_time = time.time()
        options = options or {}
        
        # Get video metadata
        video_duration, frame_count, resolution, fps = self._get_video_metadata(video_path)
        
        # Check duration limit
        if video_duration and video_duration > self.settings.MAX_VIDEO_DURATION:
            return self._error_response(
                "Video exceeds maximum duration limit",
                video_duration,
                frame_count,
                resolution,
                fps,
                time.time() - start_time
            )
        
        # Get detection parameters
        frame_sample_rate = options.get('frame_sample_rate', 5)
        analyze_audio = options.get('analyze_audio', True)
        
        # Get individual analyzer scores
        frame_score, frame_analysis = self.frame_analyzer.detect(video_path, frame_sample_rate)
        temporal_score, temporal_analysis = self.temporal_analyzer.detect(video_path, frame_sample_rate)
        
        if analyze_audio:
            audio_score, audio_analysis = self.audio_analyzer.detect(video_path)
        else:
            audio_score = 0.5
            audio_analysis = {"analyzed": False}
        
        # Apply ensemble weights
        weights = {
            'frame': self.settings.VIDEO_FRAME_WEIGHT,
            'temporal': self.settings.VIDEO_TEMPORAL_WEIGHT,
            'audio': self.settings.VIDEO_AUDIO_WEIGHT if analyze_audio else 0.0
        }
        
        # Normalize weights if audio not analyzed
        if not analyze_audio:
            total = weights['frame'] + weights['temporal']
            weights['frame'] = weights['frame'] / total
            weights['temporal'] = weights['temporal'] / total
        
        # Calculate weighted confidence
        confidence = (
            frame_score * weights['frame'] +
            temporal_score * weights['temporal'] +
            audio_score * weights['audio']
        )
        
        # Make final decision based on threshold
        is_ai_generated = confidence > self.settings.VIDEO_CONFIDENCE_THRESHOLD
        
        # Collect suspicious patterns
        suspicious_patterns = []
        
        if frame_score > 0.7:
            interpretation = frame_analysis.get('interpretation', '')
            if interpretation:
                suspicious_patterns.append(f"Frame: {interpretation}")
        
        if temporal_score > 0.7:
            interpretation = temporal_analysis.get('interpretation', '')
            if interpretation:
                suspicious_patterns.append(f"Temporal: {interpretation}")
        
        if analyze_audio and audio_score > 0.7:
            interpretation = audio_analysis.get('interpretation', '')
            if interpretation:
                suspicious_patterns.append(f"Audio: {interpretation}")
        
        # Add specific suspicious frames
        suspicious_frames = frame_analysis.get('suspicious_frames', [])
        
        # Generate explanation
        explanation = self._generate_explanation(
            confidence,
            is_ai_generated,
            frame_score,
            temporal_score,
            audio_score,
            analyze_audio
        )
        
        # Calculate processing time
        processing_time_ms = (time.time() - start_time) * 1000
        
        # Build response
        response = VideoDetectionResponse(
            is_ai_generated=is_ai_generated,
            confidence=confidence,
            scores=VideoScores(
                frame_score=frame_score,
                temporal_score=temporal_score,
                audio_score=audio_score
            ),
            analysis=VideoAnalysis(
                suspicious_patterns=suspicious_patterns,
                explanation=explanation,
                processing_time_ms=processing_time_ms,
                video_duration=video_duration,
                frame_count=frame_count,
                resolution=resolution,
                fps=fps,
                suspicious_frames=suspicious_frames
            )
        )
        
        return response
    
    def _get_video_metadata(self, video_path: str) -> Tuple:
        """Extract basic video metadata"""
        try:
            cap = cv2.VideoCapture(video_path)
            
            if not cap.isOpened():
                return None, None, None, None
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            duration = frame_count / fps if fps > 0 else None
            
            cap.release()
            
            return duration, frame_count, (width, height), fps
            
        except Exception:
            return None, None, None, None
    
    def _generate_explanation(
        self,
        confidence: float,
        is_ai_generated: bool,
        frame_score: float,
        temporal_score: float,
        audio_score: float,
        analyze_audio: bool
    ) -> str:
        """Generate human-readable explanation"""
        
        if is_ai_generated:
            explanation = f"Video is classified as AI-generated/deepfake with {confidence:.1%} confidence. "
            
            # Add specific indicators
            indicators = []
            if frame_score > 0.75:
                indicators.append("frame analysis")
            if temporal_score > 0.75:
                indicators.append("temporal inconsistencies")
            if analyze_audio and audio_score > 0.75:
                indicators.append("audio anomalies")
            
            if indicators:
                explanation += f"Strong indicators: {', '.join(indicators)}."
        else:
            explanation = f"Video appears to be authentic with {1-confidence:.1%} confidence. "
            explanation += "No strong AI generation or deepfake indicators detected."
        
        return explanation
    
    def _error_response(
        self,
        error_msg: str,
        video_duration: float,
        frame_count: int,
        resolution: tuple,
        fps: float,
        elapsed_time: float
    ) -> VideoDetectionResponse:
        """Create error response"""
        return VideoDetectionResponse(
            is_ai_generated=False,
            confidence=0.5,
            scores=VideoScores(
                frame_score=0.5,
                temporal_score=0.5,
                audio_score=0.5
            ),
            analysis=VideoAnalysis(
                suspicious_patterns=[],
                explanation=f"Error: {error_msg}",
                processing_time_ms=elapsed_time * 1000,
                video_duration=video_duration,
                frame_count=frame_count,
                resolution=resolution,
                fps=fps,
                suspicious_frames=[]
            )
        )
    
    def get_models_status(self) -> dict:
        """Get status of loaded models"""
        return {
            "frame_analyzer": self.frame_analyzer.is_loaded(),
            "temporal_analyzer": self.temporal_analyzer.is_loaded(),
            "audio_analyzer": self.audio_analyzer.is_loaded()
        }

