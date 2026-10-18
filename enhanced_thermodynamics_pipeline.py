#!/usr/bin/env python3
"""
Enhanced Thermodynamics Video Generation Pipeline
Uses the improved PDF processing with pymupdf4llm for better content extraction
"""

import os
import sys
import json
from pathlib import Path
from typing import List, Dict, Any
import time

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from pipeline.video_automation_pipeline import (
    VideoAutomationPipeline, 
    GenerationConfig, 
    VideoFormat,
    VideoSegment,
    ContentType,
    ManImAnimationGenerator,
    TTSNarrationGenerator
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

def load_enhanced_segments():
    """Load segments from enhanced PDF processing"""
    
    segments_dir = Path(__file__).parent / "extracted_content" / "chapter_3_segments"
    
    if not segments_dir.exists():
        print("Error: Enhanced segments not found. Run enhanced_pdf_processor.py first.")
        return []
    
    segments = []
    segment_files = sorted(segments_dir.glob("segment_*.json"))
    
    for segment_file in segment_files:
        with open(segment_file, 'r', encoding='utf-8') as f:
            segment_data = json.load(f)
            segments.append(segment_data)
    
    return segments

def create_video_segment_from_data(segment_data: Dict[str, Any]) -> VideoSegment:
    """Convert enhanced segment data to VideoSegment object"""
    
    # Map content types
    content_type_map = {
        "concept": ContentType.CONCEPT,
        "formula": ContentType.FORMULA,
        "example": ContentType.EXAMPLE,
        "summary": ContentType.SUMMARY
    }
    
    return VideoSegment(
        start_time=0,
        end_time=segment_data.get('estimated_video_duration', 60),
        transcript=segment_data.get('content', ''),
        content_type=content_type_map.get(segment_data.get('content_type', 'concept'), ContentType.CONCEPT),
        key_concepts=segment_data.get('key_concepts', []),
        difficulty_level=segment_data.get('difficulty_level', 'intermediate'),
        estimated_duration=segment_data.get('estimated_video_duration', 60)
    )

def generate_enhanced_manim_code(segment_data: Dict[str, Any], client: OpenAI) -> str:
    """Generate enhanced Manim code using markdown content and equations with proper layout"""
    
    prompt = f"""
    Create a Manim animation for this thermodynamics concept from "Properties of Pure Substances".
    
    Title: {segment_data['title']}
    Content: {segment_data['content']}
    Content Type: {segment_data['content_type']}
    Key Concepts: {', '.join(segment_data['key_concepts'])}
    Equations: {', '.join(segment_data.get('equations', []))}
    Difficulty: {segment_data['difficulty_level']}
    Duration: {segment_data['estimated_video_duration']} seconds
    
    CRITICAL LAYOUT REQUIREMENTS - PREVENT ALL OVERLAPS:
    1. Title zone: y=3.2, font_size≤32
    2. Main content zone: y=0.5±1.5, font_size≤24
    3. Equation zone: y=-1.5, font_size≤28
    4. Footer zone: y=-3.2, font_size≤20
    5. Use column layout: left elements at x=-3.5, right at x=3.5
    6. Minimum spacing: 0.3 units between elements
    7. Element sizes: diagrams ≤3 units width/height
    
    Layout Management Code Template:
    ```python
    from manim import *
    
    class SimpleLayoutManager:
        def get_title_pos(self): return np.array([0, 3.2, 0])
        def get_main_pos(self, offset=np.array([0,0,0])): return np.array([0, 0.5, 0]) + offset
        def get_equation_pos(self): return np.array([0, -1.5, 0])
        def get_footer_pos(self): return np.array([0, -3.2, 0])
    
    class YourScene(Scene):
        def construct(self):
            layout = SimpleLayoutManager()
            
            # Title - ALWAYS at top
            title = Text("Your Title", font_size=30)
            title.move_to(layout.get_title_pos())
            
            # Main content - use offsets for positioning
            content = Text("Content", font_size=22)
            content.move_to(layout.get_main_pos(np.array([0, 1, 0])))
            
            # Use FadeOut before showing new content
            self.play(FadeOut(previous_elements))
    ```
    
    Create a complete Manim scene that:
    1. Uses the layout manager to prevent overlaps
    2. Positions all elements using the layout functions
    3. Uses proper thermodynamics visualizations
    4. Clears screen between major sections with FadeOut
    5. Uses column layout for complex content
    6. Includes proper imports and scene class
    
    For thermodynamics content, consider:
    - Phase diagrams (P-v, T-s diagrams)
    - Molecular representations for phases
    - Property tables and charts
    - Steam/water examples
    - Temperature and pressure relationships
    
    Return complete Python code with proper Manim syntax and NO OVERLAPPING ELEMENTS.
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2500
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        print(f"Error generating Manim code: {e}")
        return ""

def generate_enhanced_narration(segment_data: Dict[str, Any], client: OpenAI, format_name: str) -> str:
    """Generate enhanced narration script"""
    
    prompt = f"""
    Create an engaging educational narration script for this thermodynamics concept.
    
    Title: {segment_data['title']}
    Content: {segment_data['content']}
    Key Concepts: {', '.join(segment_data['key_concepts'])}
    Difficulty: {segment_data['difficulty_level']}
    Duration: {segment_data['estimated_video_duration']} seconds
    Video Format: {format_name}
    
    Requirements:
    - Clear, conversational tone perfect for TTS
    - Explain thermodynamics concepts simply but accurately
    - Use relatable examples (water boiling, steam engines, refrigerators)
    - Match the {segment_data['difficulty_level']} difficulty level
    - Perfect timing for {segment_data['estimated_video_duration']} seconds
    - Engaging for students learning thermodynamics
    
    Focus on Properties of Pure Substances chapter topics:
    - Phase changes and states of matter
    - Saturation properties
    - Steam tables and property relationships
    - Real-world applications
    
    Return only the narration script text.
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        print(f"Error generating narration: {e}")
        return segment_data['content']

def create_enhanced_configs() -> List[GenerationConfig]:
    """Create enhanced configurations for different platforms"""
    
    return [
        # YouTube - Detailed educational content
        GenerationConfig(
            format=VideoFormat.YOUTUBE,
            max_duration=90,
            min_duration=45,
            quality="high",
            include_captions=True,
            tts_voice="default",
            background_style="academic"
        ),
        
        # TikTok - Quick, engaging concepts
        GenerationConfig(
            format=VideoFormat.TIKTOK,
            max_duration=60,
            min_duration=30,
            quality="medium",
            include_captions=True,
            tts_voice="gtts",
            background_style="modern"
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

def generate_enhanced_animations(segments_data: List[Dict[str, Any]], configs: List[GenerationConfig], api_key: str):
    """Generate enhanced Manim animations with better content processing"""
    
    client = OpenAI(api_key=api_key)
    tts_generator = TTSNarrationGenerator()
    
    output_dir = Path(__file__).parent / "thermodynamics_animations_enhanced"
    output_dir.mkdir(exist_ok=True)
    
    generated_files = []
    
    for config in configs:
        format_dir = output_dir / f"{config.format.name.lower()}"
        format_dir.mkdir(exist_ok=True)
        
        print(f"\nGenerating {config.format.name} format animations...")
        
        # Select best segments for each format
        selected_segments = select_segments_for_format(segments_data, config)
        
        for i, segment_data in enumerate(selected_segments):
            segment_name = f"thermo_enhanced_{i+1:02d}"
            
            print(f"  Creating: {segment_name} - {segment_data['title']}")
            
            try:
                # Generate enhanced narration
                narration_script = generate_enhanced_narration(segment_data, client, config.format.name)
                
                # Generate TTS audio
                audio_file = format_dir / f"{segment_name}_narration.wav"
                tts_generator.generate_audio(narration_script, str(audio_file), config.tts_voice)
                
                # Generate enhanced Manim code
                animation_code = generate_enhanced_manim_code(segment_data, client)
                
                # Save files
                code_file = format_dir / f"{segment_name}.py"
                with open(code_file, 'w', encoding='utf-8') as f:
                    f.write(animation_code)
                
                script_file = format_dir / f"{segment_name}_script.txt"
                with open(script_file, 'w', encoding='utf-8') as f:
                    f.write(narration_script)
                
                # Save segment metadata
                meta_file = format_dir / f"{segment_name}_metadata.json"
                with open(meta_file, 'w', encoding='utf-8') as f:
                    json.dump(segment_data, f, indent=2, ensure_ascii=False)
                
                generated_files.extend([str(audio_file), str(code_file), str(script_file), str(meta_file)])
                
                print(f"    [OK] Generated complete animation package")
                
                # Small delay to avoid API rate limits
                time.sleep(1)
                
            except Exception as e:
                print(f"    [ERROR] Error generating {segment_name}: {e}")
                continue
    
    return generated_files

def select_segments_for_format(segments_data: List[Dict[str, Any]], config: GenerationConfig) -> List[Dict[str, Any]]:
    """Select best segments for each video format"""
    
    if config.format == VideoFormat.YOUTUBE:
        # YouTube: Prefer detailed concepts and examples
        return [seg for seg in segments_data if seg.get('content_type') in ['concept', 'example']][:8]
    
    elif config.format == VideoFormat.TIKTOK:
        # TikTok: Quick concepts and interesting examples
        return [seg for seg in segments_data if seg.get('estimated_video_duration', 60) <= 60][:6]
    
    elif config.format == VideoFormat.INSTAGRAM:
        # Instagram: Visual concepts and beginner-friendly content
        return [seg for seg in segments_data if seg.get('difficulty_level') in ['beginner', 'intermediate']][:6]
    
    return segments_data[:6]

def main():
    """Main enhanced pipeline function"""
    
    print("Enhanced Thermodynamics Video Generation Pipeline")
    print("=" * 50)
    
    # Setup
    api_key = setup_api_key()
    if not api_key:
        print("Error: OpenAI API key not found!")
        return
    
    # Load enhanced segments
    print("Loading enhanced PDF segments...")
    segments_data = load_enhanced_segments()
    
    if not segments_data:
        print("No segments found. Run enhanced_pdf_processor.py first.")
        return
    
    print(f"Loaded {len(segments_data)} enhanced segments")
    
    # Show segment overview
    print("\nSegment Overview:")
    for i, seg in enumerate(segments_data[:10]):  # Show first 10
        print(f"  {i+1:2d}. {seg['title']}")
        print(f"      Type: {seg['content_type']}, Level: {seg['difficulty_level']}, Duration: {seg['estimated_video_duration']}s")
    
    if len(segments_data) > 10:
        print(f"  ... and {len(segments_data) - 10} more segments")
    
    # Create configurations
    configs = create_enhanced_configs()
    
    # Generate animations
    print(f"\nGenerating enhanced animations for {len(configs)} formats...")
    generated_files = generate_enhanced_animations(segments_data, configs, api_key)
    
    print(f"\nEnhanced Processing Complete!")
    print(f"Generated {len(generated_files)} files")
    print(f"Output directory: thermodynamics_animations_enhanced/")
    
    print(f"\nEnhanced Features:")
    print(f"  • Markdown-based content extraction with pymupdf4llm")
    print(f"  • {len(segments_data)} high-quality educational segments")
    print(f"  • Platform-optimized content selection")
    print(f"  • Enhanced Manim code with thermodynamics visualizations")
    print(f"  • Improved narration scripts with real-world examples")
    print(f"  • Complete metadata for each animation")
    
    print(f"\nTo render animations:")
    print(f"  cd thermodynamics_animations_enhanced/youtube/")
    print(f"  python -m manim -pqh thermo_enhanced_01.py")
    
    # Save generation summary
    output_dir = Path(__file__).parent / "thermodynamics_animations_enhanced"
    summary_file = output_dir / "generation_summary.json"
    summary_data = {
        "total_segments_processed": len(segments_data),
        "formats_generated": [config.format.name for config in configs],
        "files_generated": len(generated_files),
        "generation_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "segments_overview": [
            {
                "title": seg['title'],
                "content_type": seg['content_type'],
                "difficulty": seg['difficulty_level'],
                "duration": seg['estimated_video_duration']
            }
            for seg in segments_data
        ]
    }
    
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary_data, f, indent=2, ensure_ascii=False)
    
    print(f"\nGeneration summary saved to: {summary_file}")

if __name__ == "__main__":
    main()
