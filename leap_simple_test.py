#!/usr/bin/env python3
"""
Simple LEAP test without encoding issues.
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
        from leap.workflow.state import GraphState
        from leap.core.config import GENERATED_DIR
        print("SUCCESS: LEAP core components imported successfully")
        return True
    except ImportError as e:
        print(f"ERROR: Could not import LEAP: {e}")
        return False

def create_sample_state():
    """Create a sample GraphState for testing."""
    try:
        from leap.workflow.state import GraphState
        
        # Create a test state
        state = GraphState(
            user_input="Explain how derivatives work in calculus",
            quality="low",
            level="normal",
            voice="nova",
            email=None
        )
        
        print("SUCCESS: Created sample GraphState")
        print(f"  - User Input: {state['user_input']}")
        print(f"  - Quality: {state['quality']}")
        print(f"  - Level: {state['level']}")
        return state
    except Exception as e:
        print(f"ERROR: Could not create GraphState: {e}")
        return None

def test_workflow_components():
    """Test individual workflow components."""
    try:
        from leap.workflow import graph
        print("SUCCESS: Workflow graph module imported")
        
        # Try to access the workflow
        workflow = graph.workflow
        print("SUCCESS: Workflow object accessed")
        return True
    except Exception as e:
        print(f"ERROR: Could not access workflow: {e}")
        return False

def show_leap_capabilities():
    """Show what LEAP can do."""
    print("\nLEAP Capabilities:")
    print("=" * 40)
    
    capabilities = [
        "AI-powered animation generation from text prompts",
        "Multiple explanation levels (ELI5, Normal, Advanced)",
        "Automated Manim code generation",
        "Synchronized narration with animations",
        "Asynchronous processing pipeline",
        "Template-based animation system",
        "Email notifications when complete",
        "Web interface for easy interaction"
    ]
    
    for i, capability in enumerate(capabilities, 1):
        print(f"{i}. {capability}")

def show_integration_ideas():
    """Show how to integrate with existing project."""
    print("\nIntegration Ideas for Your 3Blue1Brown Project:")
    print("=" * 50)
    
    ideas = [
        "Use LEAP's prompt processing for CAD animation descriptions",
        "Integrate narration system with your existing scenes",
        "Leverage template system for automated video generation",
        "Combine with your keyframe detection pipeline",
        "Use workflow orchestration for complex sequences"
    ]
    
    for i, idea in enumerate(ideas, 1):
        print(f"{i}. {idea}")

def main():
    """Main test function."""
    print("LEAP AI Animation Generator - Test")
    print("=" * 40)
    
    # Test imports
    if not test_leap_import():
        print("\nTo install missing dependencies:")
        print("pip install -r leap/backend/requirements.txt")
        return
    
    # Test state creation
    state = create_sample_state()
    if not state:
        return
    
    # Test workflow components
    if not test_workflow_components():
        return
    
    # Show capabilities
    show_leap_capabilities()
    
    # Show integration ideas
    show_integration_ideas()
    
    print("\nNext Steps:")
    print("1. Add OpenAI API key to leap/.env file")
    print("2. Run: cd leap/backend && python -m leap.main run 'Your prompt'")
    print("3. Check generated videos in leap/generated/videos/")
    
    print("\nLEAP is ready to use!")

if __name__ == "__main__":
    main()
