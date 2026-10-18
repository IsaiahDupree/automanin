"""
Advanced example demonstrating the full capabilities of the Manim Video Integration System.
Shows audio analysis, custom templates, batch processing, and template management.
"""

import sys
from pathlib import Path
import logging

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from pipeline import AutomationPipeline
from templates import TemplateManager, AnimationTemplate, TriggerType, AnimationType
from core import VideoProcessor, AudioAnalyzer

# Set up logging
logging.basicConfig(level=logging.INFO)

def analyze_media_example():
    """Example of detailed media analysis."""
    print("=== Media Analysis Example ===")
    
    # Example with audio file
    audio_path = "sample_audio.mp3"  # Replace with your audio file
    
    if Path(audio_path).exists():
        print(f"Analyzing audio: {audio_path}")
        
        analyzer = AudioAnalyzer(audio_path)
        metadata = analyzer.load_audio()
        
        print(f"Duration: {metadata.duration:.2f}s")
        print(f"Tempo: {metadata.tempo:.1f} BPM")
        print(f"Key: {metadata.key}")
        
        # Detect different types of keyframes
        beats = analyzer.detect_beats()
        onsets = analyzer.detect_onsets()
        tempo_changes = analyzer.detect_tempo_changes()
        
        print(f"Detected {len(beats)} beats")
        print(f"Detected {len(onsets)} onsets")
        print(f"Detected {len(tempo_changes)} tempo changes")
        
        # Show first few beats
        print("\nFirst 5 beats:")
        for i, beat in enumerate(beats[:5]):
            print(f"  {i+1}. {beat.timestamp:.2f}s (strength: {beat.confidence:.2f})")
    else:
        print(f"Audio file not found: {audio_path}")
    
    print()

def custom_template_example():
    """Example of creating sophisticated custom templates."""
    print("=== Custom Template Creation ===")
    
    template_manager = TemplateManager()
    
    # Create a template for educational content
    edu_template = template_manager.create_custom_template(
        name="Advanced Educational",
        description="Sophisticated template for educational videos with multiple animation types"
    )
    
    # Add complex rules
    from templates.animation_template import AnimationRule
    
    # Rule 1: Strong beats trigger particle explosions
    strong_beat_rule = AnimationRule(
        trigger_type=TriggerType.BEAT,
        animation_type=AnimationType.PARTICLES,
        conditions={"min_strength": 0.8},
        parameters={
            "color": "#FFD700",
            "particle_count": 50,
            "explosion_radius": 2.0,
            "duration": 1.5
        },
        priority=3
    )
    edu_template.add_rule(strong_beat_rule)
    
    # Rule 2: Medium beats trigger pulse animations
    medium_beat_rule = AnimationRule(
        trigger_type=TriggerType.BEAT,
        animation_type=AnimationType.PULSE,
        conditions={"min_strength": 0.4, "max_strength": 0.8},
        parameters={
            "color": "#4ECDC4",
            "scale_factor": 1.3,
            "duration": 0.8
        },
        priority=2
    )
    edu_template.add_rule(medium_beat_rule)
    
    # Rule 3: Visual changes trigger shape morphing
    visual_rule = AnimationRule(
        trigger_type=TriggerType.VISUAL_KEYFRAME,
        animation_type=AnimationType.SHAPE_MORPH,
        conditions={"min_change_score": 0.5},
        parameters={
            "morph_type": "circle_to_square",
            "duration": 2.0,
            "color_shift": True
        },
        priority=1
    )
    edu_template.add_rule(visual_rule)
    
    # Rule 4: Silence periods show educational text
    silence_rule = AnimationRule(
        trigger_type=TriggerType.SILENCE,
        animation_type=AnimationType.TEXT_REVEAL,
        conditions={"min_duration": 2.0},
        parameters={
            "text": "Key Learning Point",
            "font_size": 64,
            "color": "#FFFFFF",
            "reveal_style": "typewriter",
            "duration": 3.0
        },
        priority=4
    )
    edu_template.add_rule(silence_rule)
    
    # Set custom global settings
    edu_template.global_settings.update({
        "background_color": "#1a1a2e",
        "default_animation_duration": 1.2,
        "fade_in_time": 0.3,
        "fade_out_time": 0.5
    })
    
    # Add metadata
    edu_template.metadata.tags = ["education", "advanced", "multi-type"]
    edu_template.metadata.author = "Advanced User"
    
    # Save template
    template_manager.save_template(edu_template)
    print(f"✅ Created advanced template: {edu_template.metadata.name}")
    
    # Validate template
    errors = edu_template.validate()
    if errors:
        print(f"❌ Template validation errors: {errors}")
    else:
        print("✅ Template validation passed")
    
    print()

def batch_processing_example():
    """Example of batch processing multiple files."""
    print("=== Batch Processing Example ===")
    
    pipeline = AutomationPipeline(output_dir="batch_output")
    
    # List of media files to process
    media_files = [
        "video1.mp4",
        "video2.mp4", 
        "audio1.mp3",
        "video3.mov"
    ]
    
    # Filter to only existing files
    existing_files = [f for f in media_files if Path(f).exists()]
    
    if existing_files:
        print(f"Processing {len(existing_files)} files...")
        
        results = pipeline.batch_process(
            media_files=existing_files,
            template_name="Music Video"
        )
        
        # Report results
        successful = sum(1 for r in results if r.success)
        failed = len(results) - successful
        
        print(f"✅ Successfully processed: {successful}")
        print(f"❌ Failed: {failed}")
        
        for i, result in enumerate(results):
            status = "✅" if result.success else "❌"
            print(f"  {status} {existing_files[i]}")
            if not result.success:
                print(f"      Error: {result.error_message}")
    else:
        print("No media files found. Please add some video/audio files to test batch processing.")
    
    print()

def template_management_example():
    """Example of advanced template management."""
    print("=== Template Management Example ===")
    
    template_manager = TemplateManager()
    
    # Show template statistics
    stats = template_manager.get_template_stats()
    print(f"Total templates: {stats['total']}")
    print(f"Templates by tag: {stats.get('by_tags', {})}")
    print(f"Animation types used: {stats.get('animation_types', {})}")
    
    # Search templates
    music_templates = template_manager.search_templates(tags=["music"])
    print(f"\nMusic templates: {[t.metadata.name for t in music_templates]}")
    
    educational_templates = template_manager.search_templates(query="educational")
    print(f"Educational templates: {[t.metadata.name for t in educational_templates]}")
    
    # Export templates
    export_path = Path("exported_templates.json")
    template_manager.export_templates(export_path)
    print(f"✅ Exported templates to {export_path}")
    
    # Clone a template
    original = template_manager.get_template("Music Video")
    if original:
        cloned = original.clone("My Music Template")
        cloned.metadata.description = "My customized version of the music template"
        template_manager.save_template(cloned)
        print(f"✅ Cloned template: {cloned.metadata.name}")
    
    print()

def pipeline_with_custom_settings_example():
    """Example of using the pipeline with custom settings."""
    print("=== Pipeline with Custom Settings ===")
    
    # Create pipeline with custom output directory
    pipeline = AutomationPipeline(output_dir="custom_output")
    
    # Example media file
    media_path = "sample_media.mp4"  # Replace with your file
    
    if Path(media_path).exists():
        print(f"Processing {media_path} with custom template...")
        
        # Use our advanced educational template
        result = pipeline.process_media_file(
            media_path=media_path,
            template_name="Advanced Educational",
            output_name="educational_enhanced"
        )
        
        if result.success:
            print("✅ Processing completed!")
            print(f"Output: {result.output_path}")
            
            # Show detailed stats
            stats = result.processing_stats
            print(f"\nProcessing Statistics:")
            print(f"  Media type: {stats['media_type']}")
            print(f"  Duration: {stats['duration']:.2f}s")
            print(f"  Total keyframes: {stats['keyframes']['total']}")
            print(f"    - Audio keyframes: {stats['keyframes']['audio']}")
            print(f"    - Visual keyframes: {stats['keyframes']['visual']}")
            print(f"  Animation cues: {stats['animation_cues']['total']}")
            print(f"  Cues by type: {stats['animation_cues']['by_type']}")
        else:
            print(f"❌ Processing failed: {result.error_message}")
    else:
        print(f"Media file not found: {media_path}")
        print("Please replace with the path to your media file.")
    
    print()

def main():
    """Run all advanced examples."""
    print("🎬 Advanced Manim Video Integration Examples")
    print("=" * 50)
    
    # Run examples
    analyze_media_example()
    custom_template_example()
    batch_processing_example()
    template_management_example()
    pipeline_with_custom_settings_example()
    
    print("🎉 All examples completed!")
    print("\nNext steps:")
    print("1. Replace sample file paths with your actual media files")
    print("2. Experiment with different templates and settings")
    print("3. Create your own custom templates")
    print("4. Try batch processing multiple files")

if __name__ == "__main__":
    main()
