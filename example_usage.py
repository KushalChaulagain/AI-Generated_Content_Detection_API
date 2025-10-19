"""
Example usage of the AI Content Detection API
"""
import requests
import json


# Base URL
BASE_URL = "http://localhost:8000/api/v1"


def test_text_detection():
    """Example: Detect AI-generated text"""
    print("\n" + "="*60)
    print("TEXT DETECTION EXAMPLE")
    print("="*60)
    
    text = """
    Artificial intelligence has revolutionized numerous industries, 
    from healthcare to finance. Machine learning algorithms can now 
    process vast amounts of data with unprecedented accuracy and speed. 
    These advancements have enabled innovations such as autonomous vehicles, 
    personalized medicine, and intelligent virtual assistants.
    """
    
    response = requests.post(
        f"{BASE_URL}/detect/text",
        json={
            "text": text.strip(),
            "options": {}
        }
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✓ Text analyzed successfully!")
        print(f"  AI Generated: {result['is_ai_generated']}")
        print(f"  Confidence: {result['confidence']:.2%}")
        print(f"\n  Scores:")
        print(f"    - Perplexity: {result['scores']['perplexity_score']:.3f}")
        print(f"    - Classifier: {result['scores']['classifier_score']:.3f}")
        print(f"    - Linguistic: {result['scores']['linguistic_score']:.3f}")
        print(f"\n  Explanation: {result['analysis']['explanation']}")
        print(f"  Processing time: {result['analysis']['processing_time_ms']:.1f}ms")
    else:
        print(f"✗ Error: {response.status_code}")
        print(response.text)


def test_image_detection():
    """Example: Detect AI-generated image"""
    print("\n" + "="*60)
    print("IMAGE DETECTION EXAMPLE")
    print("="*60)
    
    # You need an image file for this example
    image_path = "test_image.jpg"
    
    try:
        with open(image_path, "rb") as f:
            files = {"file": f}
            data = {"options": json.dumps({"check_metadata": True})}
            
            response = requests.post(
                f"{BASE_URL}/detect/image",
                files=files,
                data=data
            )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✓ Image analyzed successfully!")
            print(f"  AI Generated: {result['is_ai_generated']}")
            print(f"  Confidence: {result['confidence']:.2%}")
            print(f"\n  Scores:")
            print(f"    - CNN: {result['scores']['cnn_score']:.3f}")
            print(f"    - Frequency: {result['scores']['frequency_score']:.3f}")
            print(f"    - Metadata: {result['scores']['metadata_score']:.3f}")
            print(f"\n  Explanation: {result['analysis']['explanation']}")
            print(f"  Processing time: {result['analysis']['processing_time_ms']:.1f}ms")
        else:
            print(f"✗ Error: {response.status_code}")
            print(response.text)
            
    except FileNotFoundError:
        print(f"✗ Image file not found: {image_path}")
        print("  Skipping image detection example")


def test_video_detection():
    """Example: Detect AI-generated/deepfake video"""
    print("\n" + "="*60)
    print("VIDEO DETECTION EXAMPLE")
    print("="*60)
    
    # You need a video file for this example
    video_path = "test_video.mp4"
    
    try:
        with open(video_path, "rb") as f:
            files = {"file": f}
            data = {
                "options": json.dumps({
                    "frame_sample_rate": 10,
                    "analyze_audio": True
                })
            }
            
            response = requests.post(
                f"{BASE_URL}/detect/video",
                files=files,
                data=data
            )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✓ Video analyzed successfully!")
            print(f"  AI Generated/Deepfake: {result['is_ai_generated']}")
            print(f"  Confidence: {result['confidence']:.2%}")
            print(f"\n  Scores:")
            print(f"    - Frame: {result['scores']['frame_score']:.3f}")
            print(f"    - Temporal: {result['scores']['temporal_score']:.3f}")
            print(f"    - Audio: {result['scores']['audio_score']:.3f}")
            print(f"\n  Explanation: {result['analysis']['explanation']}")
            print(f"  Video duration: {result['analysis']['video_duration']:.1f}s")
            print(f"  Processing time: {result['analysis']['processing_time_ms']:.1f}ms")
        else:
            print(f"✗ Error: {response.status_code}")
            print(response.text)
            
    except FileNotFoundError:
        print(f"✗ Video file not found: {video_path}")
        print("  Skipping video detection example")


def test_health():
    """Check API health"""
    print("\n" + "="*60)
    print("HEALTH CHECK")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/health")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✓ API Status: {result['status']}")
        print(f"  Version: {result['version']}")
        print(f"  Timestamp: {result['timestamp']}")
        print(f"\n  Models Loaded:")
        for modality, models in result['models_loaded'].items():
            print(f"    {modality.upper()}:")
            for model_name, loaded in models.items():
                status = "✓" if loaded else "✗"
                print(f"      {status} {model_name}")
    else:
        print(f"✗ API not responding: {response.status_code}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("AI CONTENT DETECTION API - USAGE EXAMPLES")
    print("="*60)
    print("\nMake sure the API is running on http://localhost:8000")
    print("Start it with: python run.py or docker-compose up")
    
    try:
        # Test health first
        test_health()
        
        # Test text detection
        test_text_detection()
        
        # Test image detection (if image available)
        test_image_detection()
        
        # Test video detection (if video available)
        test_video_detection()
        
        print("\n" + "="*60)
        print("✓ All examples completed!")
        print("="*60 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Cannot connect to API")
        print("  Make sure the API is running on http://localhost:8000")
        print("  Start it with: python run.py or docker-compose up\n")

