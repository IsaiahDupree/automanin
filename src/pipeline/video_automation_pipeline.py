#!/usr/bin/env python3
"""
Video Content Automation Pipeline
Transforms educational videos into bite-sized Manim animations with TTS narration
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import subprocess
import tempfile

# Video processing
import cv2
import moviepy.editor as mp
from moviepy.video.io.VideoFileClip import VideoFileClip

# Audio processing
# Make Whisper optional so this module can be imported without it
try:
    import whisper  # type: ignore
except Exception:
    whisper = None  # type: ignore
import librosa
import numpy as np

# AI and TTS
from openai import OpenAI
import pyttsx3
from gtts import gTTS

# Manim integration
from manim import *

class VideoFormat(Enum):
    """Social media video formats"""
    YOUTUBE = "16:9"      # 1920x1080
    INSTAGRAM = "1:1"     # 1080x1080  
    TIKTOK = "9:16"       # 1080x1920
    TWITTER = "16:9"      # 1280x720

class ContentType(Enum):
    """Types of educational content"""
    CONCEPT = "concept"
    FORMULA = "formula"
    PROCESS = "process"
    EXAMPLE = "example"
    SUMMARY = "summary"

@dataclass
class VideoSegment:
    """Represents a segment of educational content"""
    start_time: float
    end_time: float
    transcript: str
    content_type: ContentType
    key_concepts: List[str]
    difficulty_level: str
    estimated_duration: float

@dataclass
class GenerationConfig:
    """Configuration for video generation"""
    format: VideoFormat
    max_duration: int  # seconds
    min_duration: int  # seconds
    quality: str  # "low", "medium", "high"
    include_captions: bool
    tts_voice: str
    background_style: str

class VideoContentProcessor:
    """Processes input videos and extracts educational content"""
    
    def __init__(self, openai_api_key: str):
        self.client = OpenAI(api_key=openai_api_key)
        # Initialize Whisper model only if available
        if whisper is not None:
            self.whisper_model = whisper.load_model("base")
        else:
            self.whisper_model = None
        
    def extract_audio(self, video_path: str) -> str:
        """Extract audio from video file"""
        video = VideoFileClip(video_path)
        audio_path = tempfile.mktemp(suffix=".wav")
        video.audio.write_audiofile(audio_path, verbose=False, logger=None)
        video.close()
        return audio_path
    
    def transcribe_audio(self, audio_path: str) -> Dict[str, Any]:
        """Transcribe audio using Whisper"""
        if self.whisper_model is None:
            raise RuntimeError(
                "Whisper is not installed. Please install 'openai-whisper' to use transcription features."
            )
        result = self.whisper_model.transcribe(audio_path)
        return result
    
    def segment_content(self, transcript: Dict[str, Any]) -> List[VideoSegment]:
        """Break transcript into educational segments using AI"""
        
        full_text = transcript["text"]
        segments_data = transcript["segments"]
        
        # Use AI to identify educational segments
        prompt = f"""
        Analyze this educational transcript and break it into bite-sized learning segments.
        Each segment should be 30-90 seconds of content that teaches one clear concept.
        
        Transcript: {full_text}
        
        For each segment, identify:
        1. Start and end timestamps
        2. Main concept being taught
        3. Content type (concept/formula/process/example/summary)
        4. Key learning points
        5. Difficulty level (beginner/intermediate/advanced)
        
        Return as JSON array of segments.
        """
        
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000
        )
        
        # Parse AI response and create VideoSegment objects
        try:
            ai_segments = json.loads(response.choices[0].message.content)
            video_segments = []
            
            for seg in ai_segments:
                video_segments.append(VideoSegment(
                    start_time=seg.get("start_time", 0),
                    end_time=seg.get("end_time", 30),
                    transcript=seg.get("transcript", ""),
                    content_type=ContentType(seg.get("content_type", "concept")),
                    key_concepts=seg.get("key_concepts", []),
                    difficulty_level=seg.get("difficulty_level", "beginner"),
                    estimated_duration=seg.get("estimated_duration", 30)
                ))
            
            return video_segments
            
        except Exception as e:
            print(f"Error parsing AI segments: {e}")
            return self._fallback_segmentation(segments_data)
    
    def _fallback_segmentation(self, segments_data: List[Dict]) -> List[VideoSegment]:
        """Fallback segmentation if AI parsing fails"""
        video_segments = []
        current_segment = []
        segment_duration = 0
        
        for seg in segments_data:
            current_segment.append(seg)
            segment_duration += seg["end"] - seg["start"]
            
            # Create segment when we reach 30-60 seconds
            if segment_duration >= 30:
                transcript = " ".join([s["text"] for s in current_segment])
                video_segments.append(VideoSegment(
                    start_time=current_segment[0]["start"],
                    end_time=current_segment[-1]["end"],
                    transcript=transcript,
                    content_type=ContentType.CONCEPT,
                    key_concepts=[],
                    difficulty_level="beginner",
                    estimated_duration=segment_duration
                ))
                current_segment = []
                segment_duration = 0
        
        return video_segments

class TTSNarrationGenerator:
    """Generates TTS narration for video segments"""
    
    def __init__(self):
        self.tts_engine = pyttsx3.init()
        
    def generate_narration_script(self, segment: VideoSegment, client: OpenAI) -> str:
        """Generate engaging narration script for segment"""
        
        prompt = f"""
        Create an engaging, educational narration script for this content segment.
        Make it clear, concise, and perfect for a short educational video.
        
        Original content: {segment.transcript}
        Key concepts: {', '.join(segment.key_concepts)}
        Content type: {segment.content_type.value}
        Difficulty: {segment.difficulty_level}
        Target duration: {segment.estimated_duration} seconds
        
        Requirements:
        - Clear, conversational tone
        - Explain complex concepts simply
        - Include smooth transitions
        - Perfect for TTS narration
        - Engaging and educational
        
        Return only the narration script.
        """
        
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800
        )
        
        return response.choices[0].message.content
    
    def generate_audio(self, script: str, output_path: str, voice: str = "default") -> str:
        """Generate TTS audio from script"""
        
        if voice == "gtts":
            # Use Google TTS
            tts = gTTS(text=script, lang='en', slow=False)
            tts.save(output_path)
        else:
            # Use pyttsx3
            self.tts_engine.save_to_file(script, output_path)
            self.tts_engine.runAndWait()
        
        return output_path

class ManImAnimationGenerator:
    """Generates Manim animations for video segments"""
    
    def __init__(self, openai_api_key: str):
        self.client = OpenAI(api_key=openai_api_key)
    
    def generate_animation_code(self, segment: VideoSegment, config: GenerationConfig) -> str:
        """Generate Manim code for segment"""
        
        # Get format dimensions
        dimensions = self._get_format_dimensions(config.format)
        
        prompt = f"""
        Generate a complete Manim animation for this educational content.
        
        Content: {segment.transcript}
        Key concepts: {', '.join(segment.key_concepts)}
        Content type: {segment.content_type.value}
        Duration: {segment.estimated_duration} seconds
        Video format: {config.format.value} ({dimensions})
        Quality: {config.quality}
        
        Requirements:
        - Professional educational animation
        - Clear visual hierarchy and spacing
        - Smooth animations and transitions
        - Appropriate for {config.format.name} format
        - Duration matches segment timing
        - Include proper imports and scene class
        - Use engaging colors and typography
        - No overlapping text or elements
        
        Return complete, runnable Manim code.
        """
        
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=3000
        )
        
        return response.choices[0].message.content
    
    def _get_format_dimensions(self, format: VideoFormat) -> str:
        """Get pixel dimensions for video format"""
        dimensions = {
            VideoFormat.YOUTUBE: "1920x1080",
            VideoFormat.INSTAGRAM: "1080x1080",
            VideoFormat.TIKTOK: "1080x1920",
            VideoFormat.TWITTER: "1280x720"
        }
        return dimensions[format]
    
    def render_animation(self, code: str, output_path: str, config: GenerationConfig) -> str:
        """Render Manim animation"""
        
        # Save code to temporary file
        code_file = tempfile.mktemp(suffix=".py")
        with open(code_file, 'w') as f:
            f.write(code)
        
        # Determine quality flag
        quality_flags = {
            "low": "-pql",
            "medium": "-pqm", 
            "high": "-pqh"
        }
        quality_flag = quality_flags.get(config.quality, "-pqm")
        
        # Render with Manim
        try:
            result = subprocess.run([
                "python", "-m", "manim", quality_flag, code_file, 
                "--output_file", output_path
            ], capture_output=True, text=True, check=True)
            
            return output_path
            
        except subprocess.CalledProcessError as e:
            print(f"Manim rendering failed: {e}")
            return None

class VideoAutomationPipeline:
    """Main automation pipeline orchestrator"""
    
    def __init__(self, openai_api_key: str):
        self.processor = VideoContentProcessor(openai_api_key)
        self.tts_generator = TTSNarrationGenerator()
        self.animation_generator = ManImAnimationGenerator(openai_api_key)
        
    def process_video(self, 
                     video_path: str, 
                     output_dir: str,
                     configs: List[GenerationConfig]) -> List[str]:
        """
        Complete pipeline: video -> segments -> animations
        
        Args:
            video_path: Path to input video
            output_dir: Directory for output files
            configs: List of generation configurations
            
        Returns:
            List of generated video file paths
        """
        
        print(f"Processing video: {video_path}")
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Step 1: Extract and transcribe audio
        print("Extracting audio...")
        audio_path = self.processor.extract_audio(video_path)
        
        print("Transcribing audio...")
        transcript = self.processor.transcribe_audio(audio_path)
        
        # Step 2: Segment content
        print("Segmenting content...")
        segments = self.processor.segment_content(transcript)
        print(f"Created {len(segments)} content segments")
        
        # Step 3: Generate animations for each config
        generated_videos = []
        
        for config in configs:
            config_dir = output_path / f"{config.format.name.lower()}_{config.quality}"
            config_dir.mkdir(exist_ok=True)
            
            print(f"Generating {config.format.name} videos...")
            
            for i, segment in enumerate(segments):
                segment_name = f"segment_{i+1:02d}"
                
                # Generate narration script
                narration_script = self.tts_generator.generate_narration_script(
                    segment, self.processor.client
                )
                
                # Generate TTS audio
                audio_file = config_dir / f"{segment_name}_narration.wav"
                self.tts_generator.generate_audio(
                    narration_script, str(audio_file), config.tts_voice
                )
                
                # Generate animation code
                animation_code = self.animation_generator.generate_animation_code(
                    segment, config
                )
                
                # Save animation code
                code_file = config_dir / f"{segment_name}_animation.py"
                with open(code_file, 'w') as f:
                    f.write(animation_code)
                
                # Render animation
                video_file = config_dir / f"{segment_name}.mp4"
                rendered_video = self.animation_generator.render_animation(
                    animation_code, str(video_file), config
                )
                
                if rendered_video:
                    generated_videos.append(rendered_video)
                    print(f"Generated: {segment_name}")
        
        # Cleanup
        os.unlink(audio_path)
        
        print(f"Pipeline complete! Generated {len(generated_videos)} videos")
        return generated_videos

def create_default_configs() -> List[GenerationConfig]:
    """Create default generation configurations"""
    return [
        GenerationConfig(
            format=VideoFormat.YOUTUBE,
            max_duration=90,
            min_duration=30,
            quality="high",
            include_captions=True,
            tts_voice="default",
            background_style="professional"
        ),
        GenerationConfig(
            format=VideoFormat.TIKTOK,
            max_duration=60,
            min_duration=15,
            quality="medium",
            include_captions=True,
            tts_voice="gtts",
            background_style="engaging"
        ),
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

if __name__ == "__main__":
    # Example usage
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Please set OPENAI_API_KEY environment variable")
        exit(1)
    
    pipeline = VideoAutomationPipeline(api_key)
    configs = create_default_configs()
    
    # Process a video
    input_video = "path/to/educational_video.mp4"
    output_directory = "generated_content"
    
    generated_videos = pipeline.process_video(
        input_video, 
        output_directory, 
        configs
    )
    
    print(f"Generated {len(generated_videos)} educational videos!")
    for video in generated_videos:
        print(f"  - {video}")
