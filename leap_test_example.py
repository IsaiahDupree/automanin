#!/usr/bin/env python3
"""
Simple test example to try out LEAP functionality without full setup.
This demonstrates the core concepts and shows how to integrate with your existing manim project.
"""

import sys
import os
from pathlib import Path

# Add LEAP to path
leap_backend = Path(__file__).parent / "leap" / "backend"
if leap_backend.exists():
    sys.path.insert(0, str(leap_backend))

def test_leap_import():
    """Test if we can import LEAP components."""
    try:
        # Try importing core LEAP components
        from leap.workflow.state import GraphState
        from leap.core.config import GENERATED_DIR
        print("✓ Successfully imported LEAP core components")
        return True
    except ImportError as e:
        print(f"✗ Could not import LEAP: {e}")
        print("Run: pip install -r leap/backend/requirements.txt")
        return False

def create_sample_animation_prompt():
    """Create a sample animation using LEAP concepts."""
    
    # Sample prompts that work well with LEAP
    sample_prompts = [
        "Explain how derivatives work in calculus with visual examples",
        "Show the concept of limits approaching infinity",
        "Demonstrate the Pythagorean theorem with animated proof",
        "Visualize how sine and cosine waves are related to circles",
        "Explain the concept of integration as area under curves"
    ]
    
    print("Sample animation prompts you can try with LEAP:")
    for i, prompt in enumerate(sample_prompts, 1):
        print(f"{i}. {prompt}")
    
    return sample_prompts[0]  # Return first as default

def demonstrate_leap_workflow():
    """Demonstrate how LEAP workflow would work."""
    
    print("\nLEAP Workflow Demonstration:")
    print("=" * 50)
    
    # Step 1: Input Processing
    user_input = create_sample_animation_prompt()
    print(f"1. User Input: {user_input}")
    
    # Step 2: AI Processing (simulated)
    print("2. AI Processing:")
    print("   - Analyzing prompt for key concepts")
    print("   - Generating manim code structure")
    print("   - Creating narration script")
    print("   - Planning animation sequences")
    
    # Step 3: Code Generation (simulated)
    print("3. Generated Manim Code Structure:")
    sample_code = '''
class DerivativeExplanation(Scene):
    def construct(self):
        # Title
        title = Text("Understanding Derivatives")
        self.play(Write(title))
        
        # Function graph
        axes = Axes(x_range=[-3, 3], y_range=[-2, 8])
        func = axes.plot(lambda x: x**2, color=BLUE)
        
        # Tangent line animation
        dot = Dot(axes.coords_to_point(1, 1))
        tangent = axes.get_secant_slope_group(...)
        
        self.play(Create(axes), Create(func))
        self.play(Create(dot), Create(tangent))
        # ... more animation code
    '''
    print(sample_code)
    
    # Step 4: Output
    print("4. Output:")
    print("   - Rendered video file (.mp4)")
    print("   - Synchronized audio narration")
    print("   - Generated in: ./leap/generated/videos/")

def integration_with_existing_project():
    """Show how to integrate LEAP with your existing 3Blue1Brown project."""
    
    print("\nIntegration with Your 3Blue1Brown Project:")
    print("=" * 50)
    
    integration_ideas = [
        "Use LEAP's AI prompt processing for your CAD animations",
        "Integrate LEAP's narration system with your existing scenes",
        "Leverage LEAP's template system for automated video generation",
        "Combine LEAP's keyframe detection with your animation pipeline",
        "Use LEAP's workflow orchestration for complex animation sequences"
    ]
    
    for i, idea in enumerate(integration_ideas, 1):
        print(f"{i}. {idea}")

def main():
    """Main function to demonstrate LEAP."""
    
    print("LEAP (AI-Powered Educational Animation Generator)")
    print("=" * 50)
    
    # Test imports
    if not test_leap_import():
        print("\nTo install LEAP dependencies:")
        print("1. cd leap/backend")
        print("2. pip install -r requirements.txt")
        print("3. pip install -e .")
        return
    
    # Demonstrate workflow
    demonstrate_leap_workflow()
    
    # Show integration possibilities
    integration_with_existing_project()
    
    print("\nNext Steps to Try LEAP:")
    print("1. Add your OpenAI API key to leap/.env")
    print("2. Run: cd leap/backend && python -m leap.main run 'Your prompt here'")
    print("3. Check generated videos in: leap/generated/videos/")
    
    print("\nLEAP Features Perfect for Your Project:")
    print("- AI-powered animation generation from text prompts")
    print("- Automated manim code creation")
    print("- Synchronized narration with animations")
    print("- Template-based animation system")
    print("- Asynchronous processing pipeline")

if __name__ == "__main__":
    main()
