"""
Main FastAPI application
Multimodal AI-Generated Content Detection API
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.api.routes import router
from app.core.config import get_settings
from app import __version__

# Get settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title="AI-Generated Content Detection API",
    description="""
    ## Multimodal AI-Generated Content Detection System
    
    This API provides comprehensive detection of AI-generated content across three modalities:
    
    ### Text Detection
    - Perplexity-based analysis using GPT-2
    - Transformer-based classification
    - Linguistic feature analysis
    - Ensemble voting for high accuracy
    
    ### Image Detection
    - CNN-based visual analysis
    - Frequency domain analysis
    - Metadata inspection
    - Deepfake and GAN-generated image detection
    
    ### Video Detection
    - Frame-by-frame analysis
    - Temporal consistency checking
    - Audio analysis
    - Deepfake detection
    
    All endpoints use ensemble methods combining multiple detection engines
    for robust and explainable results.
    """,
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api/v1", tags=["Detection API"])


@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    print(f"🚀 AI Content Detection API v{__version__} starting...")
    print(f"📝 Documentation available at: http://{settings.API_HOST}:{settings.API_PORT}/docs")
    print(f"🔍 Detection modalities: Text, Image, Video")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    print("🛑 AI Content Detection API shutting down...")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": str(exc) if settings.DEBUG else "An error occurred"
        }
    )


def main():
    """Run the API server"""
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
        log_level="info"
    )


if __name__ == "__main__":
    main()

