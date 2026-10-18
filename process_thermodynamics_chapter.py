#!/usr/bin/env python3
"""
Process the extracted thermodynamics chapter into educational video segments
"""

import os
import sys
import json
from pathlib import Path
from typing import List, Dict, Any

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from pipeline.video_automation_pipeline import (
    VideoAutomationPipeline, 
    GenerationConfig, 
    VideoFormat,
    VideoSegment,
    ContentType
)
from openai import OpenAI

def setup_api_key():
    """Get OpenAI API key from environment"""
    env_file = Path(__file__).parent / "leap" / ".env"
    
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                if line.startswith("OPENAI_API_KEY="):
                    api_key = line.split("=", 1)[1].strip()
                    if api_key and api_key != "your_openai_api_key_here":
                        return api_key
    return None

def load_chapter_content():
    """Load the extracted thermodynamics chapter"""
    
    chapter_file = Path(__file__).parent / "extracted_content" / "chapter_3_properties.json"
    
    if not chapter_file.exists():
        print("Error: Chapter file not found. Please run extract_specific_chapter.py first.")
        return None
    
    with open(chapter_file, 'r', encoding='utf-8') as f:
        chapter_data = json.load(f)
    
    return chapter_data

def segment_thermodynamics_content(chapter_data: Dict[str, Any], client: OpenAI) -> List[VideoSegment]:
    """Segment thermodynamics chapter into educational video segments"""
    
    content = chapter_data['content']
    
    # Break content into smaller chunks for processing
    chunk_size = 8000
    chunks = [content[i:i+chunk_size] for i in range(0, len(content), chunk_size)]
    
    all_segments = []
    
    for i, chunk in enumerate(chunks[:5]):  # Process first 5 chunks to avoid API limits
        print(f"Processing chunk {i+1}/{min(5, len(chunks))}...")
        
        prompt = f"""
        Analyze this thermodynamics textbook content about "Properties of Pure Substances" and create educational video segments.
        
        Each segment should be 30-90 seconds of content that teaches one clear concept.
        Focus on fundamental thermodynamics principles, phase diagrams, property tables, and equations.
        
        Content chunk: {chunk}
        
        Create 3-5 segments from this content. For each segment, provide:
        1. title: Clear, engaging title
        2. content: Main educational content (2-3 sentences)
        3. key_concepts: List of 2-3 key learning points
        4. content_type: "concept", "formula", "process", "example", or "summary"
        5. difficulty_level: "beginner", "intermediate", or "advanced"
        6. estimated_duration: Duration in seconds (30-90)
        
        Return as JSON array of segments.
        """
        
        try:
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000
            )
            
            segments_text = response.choices[0].message.content
            
            # Try to parse JSON
            try:
                segments_data = json.loads(segments_text)
                
                for seg_data in segments_data:
                    segment = VideoSegment(
                        start_time=0,  # Will be set during video processing
                        end_time=seg_data.get('estimated_duration', 60),
                        transcript=seg_data.get('content', ''),
                        content_type=ContentType(seg_data.get('content_type', 'concept')),
                        key_concepts=seg_data.get('key_concepts', []),
                        difficulty_level=seg_data.get('difficulty_level', 'intermediate'),
                        estimated_duration=seg_data.get('estimated_duration', 60)
                    )
                    all_segments.append(segment)
                    
            except json.JSONDecodeError:
                print(f"Failed to parse JSON for chunk {i+1}")
                continue
                
        except Exception as e:
            print(f"Error processing chunk {i+1}: {e}")
            continue
    
    return all_segments

def create_thermodynamics_configs() -> List[GenerationConfig]:
    """Create configurations optimized for thermodynamics content"""
    
    return [
        # YouTube - Detailed explanations
        GenerationConfig(
            format=VideoFormat.YOUTUBE,
            max_duration=90,
            min_duration=45,
            quality="high",
            include_captions=True,
            tts_voice="default",
            background_style="academic"
        ),
        
        # TikTok - Quick concepts
        GenerationConfig(
            format=VideoFormat.TIKTOK,
            max_duration=60,
            min_duration=30,
            quality="medium",
            include_captions=True,
            tts_voice="gtts",
            background_style="engaging"
        ),
        
        # Instagram - Visual concepts
        GenerationConfig(
            format=VideoFormat.INSTAGRAM,
            max_duration=60,
            min_duration=30,
            quality="medium",
            include_captions=True,
            tts_voice="default",
            background_style="clean"
        )
    ]

def generate_thermodynamics_animations(segments: List[VideoSegment], configs: List[GenerationConfig], api_key: str):
    """Generate Manim animations for thermodynamics concepts"""
    
    from pipeline.video_automation_pipeline import ManImAnimationGenerator, TTSNarrationGenerator
    
    animation_generator = ManImAnimationGenerator(api_key)
    tts_generator = TTSNarrationGenerator()
    client = OpenAI(api_key=api_key)
    
    output_dir = Path(__file__).parent / "thermodynamics_animations"
    output_dir.mkdir(exist_ok=True)
    
    generated_files = []
    
    for config in configs:
        format_dir = output_dir / f"{config.format.name.lower()}"
        format_dir.mkdir(exist_ok=True)
        
        print(f"\nGenerating {config.format.name} format animations...")
        
        for i, segment in enumerate(segments[:6]):  # Limit to 6 segments per format
            segment_name = f"thermo_segment_{i+1:02d}"
            
            print(f"  Creating: {segment_name}")
            
            # Generate enhanced narration script
            narration_prompt = f"""
            Create an engaging educational narration script for this thermodynamics concept.
            Make it perfect for a {config.format.name} video format.
            
            Topic: Properties of Pure Substances
            Content: {segment.transcript}
            Key concepts: {', '.join(segment.key_concepts)}
            Duration: {segment.estimated_duration} seconds
            Difficulty: {segment.difficulty_level}
            
            Requirements:
            - Clear, conversational tone
            - Explain thermodynamics concepts simply
            - Include relevant examples (steam, water, refrigerants)
            - Perfect for TTS narration
            - Engaging for students
            
            Return only the narration script.
            """
            
            try:
                narration_response = client.chat.completions.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": narration_prompt}],
                    max_tokens=600
                )
                
                narration_script = narration_response.choices[0].message.content
                
                # Generate TTS audio
                audio_file = format_dir / f"{segment_name}_narration.wav"
                tts_generator.generate_audio(narration_script, str(audio_file), config.tts_voice)
                
                # Generate Manim animation code
                animation_code = animation_generator.generate_animation_code(segment, config)
                
                # Save animation code
                code_file = format_dir / f"{segment_name}.py"
                with open(code_file, 'w', encoding='utf-8') as f:
                    f.write(animation_code)
                
                # Save narration script
                script_file = format_dir / f"{segment_name}_script.txt"
                with open(script_file, 'w', encoding='utf-8') as f:
                    f.write(narration_script)
                
                generated_files.extend([str(audio_file), str(code_file), str(script_file)])
                
                print(f"    [OK] Generated animation code and narration")
                
            except Exception as e:
                print(f"    [ERROR] Error generating {segment_name}: {e}")
                continue
    
    return generated_files

def main():
    """Main processing function"""
    
    print("Thermodynamics Chapter Video Processor")
    print("=" * 45)
    
    # Setup
    api_key = setup_api_key()
    if not api_key:
        print("Error: OpenAI API key not found!")
        return
    
    client = OpenAI(api_key=api_key)
    
    # Load chapter content
    print("Loading extracted chapter...")
    chapter_data = load_chapter_content()
    if not chapter_data:
        return
    
    print(f"Loaded: {chapter_data['title']}")
    print(f"Content length: {chapter_data['content_length']} characters")
    
    # Segment content for videos
    print("\nSegmenting content into video-ready pieces...")
    segments = segment_thermodynamics_content(chapter_data, client)
    
    if not segments:
        print("No segments created. Check API connection and content.")
        return
    
    print(f"Created {len(segments)} educational segments:")
    for i, segment in enumerate(segments):
        print(f"  {i+1:2d}. {segment.content_type.value.title()}: {segment.transcript[:60]}...")
        print(f"      Duration: {segment.estimated_duration}s, Level: {segment.difficulty_level}")
    
    # Create configurations
    configs = create_thermodynamics_configs()
    
    # Generate animations
    print(f"\nGenerating animations for {len(configs)} formats...")
    generated_files = generate_thermodynamics_animations(segments, configs, api_key)
    
    print(f"\nProcessing Complete!")
    print(f"Generated {len(generated_files)} files")
    print(f"Output directory: thermodynamics_animations/")
    
    print(f"\nGenerated Content:")
    print(f"  • {len(segments)} educational segments")
    print(f"  • {len(configs)} video formats (YouTube, TikTok, Instagram)")
    print(f"  • Manim animation code for each segment")
    print(f"  • TTS narration scripts and audio")
    print(f"  • Ready for rendering with: python -m manim -pqh [filename].py")
    
    # Save segment summary
    summary_file = Path(__file__).parent / "thermodynamics_animations" / "segments_summary.json"
    summary_data = {
        "chapter_title": chapter_data['title'],
        "total_segments": len(segments),
        "segments": [
            {
                "index": i+1,
                "content_type": seg.content_type.value,
                "key_concepts": seg.key_concepts,
                "difficulty": seg.difficulty_level,
                "duration": seg.estimated_duration,
                "preview": seg.transcript[:100] + "..."
            }
            for i, seg in enumerate(segments)
        ]
    }
    
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary_data, f, indent=2, ensure_ascii=False)
    
    print(f"\nSegment summary saved to: {summary_file}")

if __name__ == "__main__":
    main()
