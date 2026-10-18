#!/usr/bin/env python3
"""
Video Automation Pipeline Demo
Demonstrates the complete video-to-animations workflow
"""

import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent / "src"))

try:
    from pipeline.video_automation_pipeline import (
        VideoAutomationPipeline, 
        GenerationConfig, 
        VideoFormat,
        create_default_configs
    )
except ImportError:
    # Fallback for demo purposes
    print("Note: Video automation pipeline not fully installed yet")
    
    class VideoFormat:
        YOUTUBE = "16:9"
        TIKTOK = "9:16" 
        INSTAGRAM = "1:1"
        TWITTER = "16:9"
    
    class GenerationConfig:
        def __init__(self, format, max_duration, min_duration, quality, include_captions, tts_voice, background_style):
            self.format = format
            self.max_duration = max_duration
            self.min_duration = min_duration
            self.quality = quality
            self.include_captions = include_captions
            self.tts_voice = tts_voice
            self.background_style = background_style

def setup_demo_environment():
    """Setup demo environment and check dependencies"""
    
    print("Video Automation Pipeline Demo")
    print("=" * 50)
    
    # Check OpenAI API key
    api_key = None
    env_file = Path(__file__).parent.parent / "leap" / ".env"
    
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                if line.startswith("OPENAI_API_KEY="):
                    api_key = line.split("=", 1)[1].strip()
                    break
    
    if not api_key or api_key == "your_openai_api_key_here":
        print("[X] OpenAI API key not found!")
        print("Please set up your API key in leap/.env")
        return None
    
    print("[OK] OpenAI API key configured")
    return api_key

def create_sample_configs():
    """Create sample configurations for different social media formats"""
    
    configs = [
        # YouTube format - longer, detailed content
        GenerationConfig(
            format=VideoFormat.YOUTUBE,
            max_duration=90,
            min_duration=45,
            quality="high",
            include_captions=True,
            tts_voice="default",
            background_style="professional"
        ),
        
        # TikTok format - short, engaging content
        GenerationConfig(
            format=VideoFormat.TIKTOK,
            max_duration=60,
            min_duration=15,
            quality="medium",
            include_captions=True,
            tts_voice="gtts",
            background_style="dynamic"
        ),
        
        # Instagram format - square, visual content
        GenerationConfig(
            format=VideoFormat.INSTAGRAM,
            max_duration=60,
            min_duration=20,
            quality="medium",
            include_captions=True,
            tts_voice="default",
            background_style="clean"
        )
    ]
    
    return configs

def demonstrate_pipeline_features():
    """Demonstrate key pipeline features"""
    
    print("\nPipeline Features:")
    print("=" * 30)
    
    features = [
        "* Video content extraction and analysis",
        "* Audio transcription with Whisper AI",
        "* AI-powered content segmentation",
        "* TTS narration generation",
        "* Automated Manim animation creation",
        "* Multi-format social media optimization",
        "* Configurable video dimensions and quality",
        "* Batch processing for multiple formats"
    ]
    
    for feature in features:
        print(f"  {feature}")
    
    print("\nSupported Formats:")
    print("  - YouTube (16:9) - 1920x1080")
    print("  - TikTok (9:16) - 1080x1920") 
    print("  - Instagram (1:1) - 1080x1080")
    print("  - Twitter (16:9) - 1280x720")

def create_sample_workflow():
    """Create a sample workflow demonstration"""
    
    print("\nSample Workflow:")
    print("=" * 25)
    
    workflow_steps = [
        "1. Input: Educational video file",
        "2. Extract audio track",
        "3. Transcribe with Whisper AI",
        "4. Segment into bite-sized concepts",
        "5. Generate narration scripts with GPT-4",
        "6. Create TTS audio for each segment",
        "7. Generate Manim animation code",
        "8. Render high-quality videos",
        "9. Output multiple social media formats"
    ]
    
    for step in workflow_steps:
        print(f"  {step}")

def show_example_usage():
    """Show example usage code"""
    
    print("\nExample Usage:")
    print("=" * 20)
    
    example_code = '''
# Initialize pipeline
api_key = "your_openai_api_key"
pipeline = VideoAutomationPipeline(api_key)

# Configure output formats
configs = [
    GenerationConfig(format=VideoFormat.YOUTUBE, quality="high"),
    GenerationConfig(format=VideoFormat.TIKTOK, quality="medium"),
    GenerationConfig(format=VideoFormat.INSTAGRAM, quality="medium")
]

# Process video
generated_videos = pipeline.process_video(
    video_path="lecture.mp4",
    output_dir="generated_content", 
    configs=configs
)

# Result: Multiple bite-sized educational videos
# - YouTube format: 3-5 detailed segments
# - TikTok format: 8-12 short engaging clips  
# - Instagram format: 5-8 visual explanations
'''
    
    print(example_code)

def main():
    """Main demo function"""
    
    # Setup
    api_key = setup_demo_environment()
    if not api_key:
        return
    
    # Show features
    demonstrate_pipeline_features()
    
    # Show workflow
    create_sample_workflow()
    
    # Show usage
    show_example_usage()
    
    print("\nReady to Transform Educational Content!")
    print("=" * 45)
    print("This pipeline can take any educational video and automatically")
    print("generate multiple engaging, bite-sized animations perfect for")
    print("social media platforms with professional TTS narration.")
    
    print("\nNext Steps:")
    print("1. Install dependencies: pip install -r requirements-video-automation.txt")
    print("2. Provide an educational video file")
    print("3. Run the pipeline with your desired configurations")
    print("4. Get multiple optimized videos for different platforms!")
    
    # Create sample configs for reference
    configs = create_sample_configs()
    print(f"\nCreated {len(configs)} sample configurations")
    for config in configs:
        print(f"  - {config.format}: {config.quality} quality, {config.min_duration}-{config.max_duration}s")

if __name__ == "__main__":
    main()
