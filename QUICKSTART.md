# Quick Start Guide

## 5-Minute Setup

### 1. Install with Docker (Easiest)

```bash
# Clone repository
git clone <repo-url>
cd ai_generated_content_detector

# Start API
docker-compose up -d

# Check status
curl http://localhost:8000/api/v1/health
```

### 2. Test the API

**Detect AI-Generated Text:**
```bash
curl -X POST http://localhost:8000/api/v1/detect/text \
  -H "Content-Type: application/json" \
  -d '{"text": "Your text here"}'
```

**Detect AI-Generated Image:**
```bash
curl -X POST http://localhost:8000/api/v1/detect/image \
  -F "file=@image.jpg"
```

**Detect Deepfake Video:**
```bash
curl -X POST http://localhost:8000/api/v1/detect/video \
  -F "file=@video.mp4"
```

### 3. Interactive Documentation

Open your browser: http://localhost:8000/docs

Try out the API directly from the Swagger UI!

## Python Example

```python
import requests

# Detect text
response = requests.post(
    "http://localhost:8000/api/v1/detect/text",
    json={"text": "Sample text to analyze"}
)
print(response.json())

# Detect image
with open("image.jpg", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/detect/image",
        files={"file": f}
    )
print(response.json())
```

## What Gets Detected?

### Text
- AI-written articles
- ChatGPT/GPT-4 generated content
- Bot-generated social media posts
- Synthetic reviews and comments

### Images
- DALL-E, Midjourney, Stable Diffusion outputs
- GAN-generated images
- Manipulated photos
- Synthetic faces

### Videos
- Deepfakes
- Face-swap videos
- AI-generated avatars
- Manipulated footage

## Configuration

Edit `.env` file to customize:

```bash
# Adjust detection sensitivity
TEXT_CONFIDENCE_THRESHOLD=0.6    # Lower = more sensitive
IMAGE_CONFIDENCE_THRESHOLD=0.65
VIDEO_CONFIDENCE_THRESHOLD=0.7

# Adjust file size limits
MAX_IMAGE_SIZE=10485760          # 10MB
MAX_VIDEO_SIZE=104857600         # 100MB
```

## Troubleshooting

**API not starting?**
```bash
# Check logs
docker-compose logs -f

# Restart
docker-compose restart
```

**Out of memory?**
```bash
# Edit docker-compose.yml
# Increase memory limit or reduce to 2G if needed
```

**Slow processing?**
```bash
# For video: increase frame_sample_rate
# For text: process in smaller chunks
```

## Next Steps

1. Read [README.md](README.md) for complete documentation
2. Check [example_usage.py](example_usage.py) for more examples
3. Run tests: `pytest tests/`
4. Customize detection thresholds in `.env`

## Support

- 📖 Full Docs: http://localhost:8000/docs
- 🐛 Issues: GitHub Issues
- 💬 Questions: Open a discussion

Enjoy detecting AI content! 🚀

