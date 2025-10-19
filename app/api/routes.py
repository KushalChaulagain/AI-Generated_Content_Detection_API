"""
API routes for the multimodal AI detection system
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Optional
import os
import tempfile
import json
from datetime import datetime

from app.schemas import (
    TextDetectionRequest,
    TextDetectionResponse,
    ImageDetectionResponse,
    VideoDetectionResponse,
    HealthResponse,
    ModelInfo
)
from app.services import TextDetectionService, ImageDetectionService, VideoDetectionService
from app.core.config import get_settings
from app import __version__

# Create router
router = APIRouter()

# Initialize services (singleton pattern)
text_service = TextDetectionService()
image_service = ImageDetectionService()
video_service = VideoDetectionService()

# Get settings
settings = get_settings()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    Returns API status and loaded models
    """
    models_loaded = {
        "text": text_service.get_models_status(),
        "image": image_service.get_models_status(),
        "video": video_service.get_models_status()
    }
    
    return HealthResponse(
        status="healthy",
        version=__version__,
        timestamp=datetime.now(),
        models_loaded=models_loaded
    )


@router.get("/models/info")
async def get_models_info():
    """
    Get information about available models
    Returns status of all detection models
    """
    text_status = text_service.get_models_status()
    image_status = image_service.get_models_status()
    video_status = video_service.get_models_status()
    
    models = []
    
    # Text models
    for model_name, loaded in text_status.items():
        models.append({
            "modality": "text",
            "model_name": model_name,
            "loaded": loaded
        })
    
    # Image models
    for model_name, loaded in image_status.items():
        models.append({
            "modality": "image",
            "model_name": model_name,
            "loaded": loaded
        })
    
    # Video models
    for model_name, loaded in video_status.items():
        models.append({
            "modality": "video",
            "model_name": model_name,
            "loaded": loaded
        })
    
    return {
        "models": models,
        "total_models": len(models),
        "loaded_models": sum(1 for m in models if m["loaded"])
    }


@router.post("/detect/text", response_model=TextDetectionResponse)
async def detect_text(request: TextDetectionRequest):
    """
    Detect if text is AI-generated
    
    Args:
        request: TextDetectionRequest containing text and options
        
    Returns:
        TextDetectionResponse with detection results
    """
    try:
        # Validate text length
        if len(request.text) > settings.MAX_TEXT_LENGTH:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Text exceeds maximum length of {settings.MAX_TEXT_LENGTH} characters"
            )
        
        if not request.text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Text cannot be empty"
            )
        
        # Perform detection
        result = text_service.detect(request.text, request.options)
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Detection error: {str(e)}"
        )


@router.post("/detect/image", response_model=ImageDetectionResponse)
async def detect_image(
    file: UploadFile = File(..., description="Image file to analyze"),
    options: Optional[str] = Form(default="{}", description="JSON string of options")
):
    """
    Detect if image is AI-generated
    
    Args:
        file: Uploaded image file
        options: JSON string of detection options
        
    Returns:
        ImageDetectionResponse with detection results
    """
    temp_path = None
    
    try:
        # Parse options
        try:
            options_dict = json.loads(options) if options else {}
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid JSON in options parameter"
            )
        
        # Validate file type
        allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Read file and check size
        contents = await file.read()
        
        if len(contents) > settings.MAX_IMAGE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Image size exceeds maximum of {settings.MAX_IMAGE_SIZE / (1024*1024):.1f}MB"
            )
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
            tmp.write(contents)
            temp_path = tmp.name
        
        # Perform detection
        result = image_service.detect(temp_path, options_dict)
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Detection error: {str(e)}"
        )
    finally:
        # Clean up temporary file
        if temp_path and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except Exception:
                pass


@router.post("/detect/video", response_model=VideoDetectionResponse)
async def detect_video(
    file: UploadFile = File(..., description="Video file to analyze"),
    options: Optional[str] = Form(default="{}", description="JSON string of options")
):
    """
    Detect if video is AI-generated or a deepfake
    
    Args:
        file: Uploaded video file
        options: JSON string of detection options (frame_sample_rate, analyze_audio)
        
    Returns:
        VideoDetectionResponse with detection results
    """
    temp_path = None
    
    try:
        # Parse options
        try:
            options_dict = json.loads(options) if options else {}
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid JSON in options parameter"
            )
        
        # Validate file type
        allowed_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv'}
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Read file and check size
        contents = await file.read()
        
        if len(contents) > settings.MAX_VIDEO_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Video size exceeds maximum of {settings.MAX_VIDEO_SIZE / (1024*1024):.1f}MB"
            )
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
            tmp.write(contents)
            temp_path = tmp.name
        
        # Perform detection
        result = video_service.detect(temp_path, options_dict)
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Detection error: {str(e)}"
        )
    finally:
        # Clean up temporary file
        if temp_path and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except Exception:
                pass


@router.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "AI-Generated Content Detection API",
        "version": __version__,
        "description": "Multimodal API for detecting AI-generated content in text, images, and video",
        "endpoints": {
            "health": "/api/v1/health",
            "models": "/api/v1/models/info",
            "text_detection": "/api/v1/detect/text",
            "image_detection": "/api/v1/detect/image",
            "video_detection": "/api/v1/detect/video"
        },
        "docs": "/docs",
        "redoc": "/redoc"
    }

