"""
Basic usage example of the Manim Video Integration System.
Demonstrates how to process a video file and generate enhanced animations.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from pipeline import AutomationPipeline
from templates import TemplateManager

def main():
    """Main example function."""
    
    # Initialize the automation pipeline
    pipeline = AutomationPipeline(output_dir="output")
    
    # Example 1: List available templates
    print("Available Templates:")
    templates = pipeline.get_available_templates()
    for template in templates:
        print(f"  - {template}")
    print()
    
    # Example 2: Process a video file (replace with actual file path)
    video_path = "sample_video.mp4"  # Replace with your video file
    
    if Path(video_path).exists():
        print(f"Processing {video_path}...")
        
        # Process with default music video template
        result = pipeline.process_media_file(
            media_path=video_path,
            template_name="Music Video",
            output_name="enhanced_video"
        )
        
        if result.success:
            print(f"✅ Processing successful!")
            print(f"   Output: {result.output_path}")
            print(f"   Animation: {result.animation_path}")
            print(f"   Stats: {result.processing_stats}")
        else:
            print(f"❌ Processing failed: {result.error_message}")
    else:
        print(f"Video file not found: {video_path}")
        print("Please replace 'sample_video.mp4' with the path to your video file.")
    
    # Example 3: Create a custom template
    print("\nCreating custom template...")
    template_manager = TemplateManager()
    
    custom_template = template_manager.create_custom_template(
        name="My Custom Template",
        description="A custom template for my specific needs"
    )
    
    # Add some rules to the custom template
    custom_template.add_beat_pulse_rule(min_strength=0.5, color="#00FF00")
    custom_template.add_visual_transition_rule(min_change_score=0.3)
    
    # Save the custom template
    template_manager.save_template(custom_template)
    print(f"✅ Created and saved custom template: {custom_template.metadata.name}")

if __name__ == "__main__":
    main()
