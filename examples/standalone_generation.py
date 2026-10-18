"""
Generate a standalone animation (no base media) using the AutomationPipeline.
Edit the parameters below and run:

    python examples/standalone_generation.py
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from pipeline import AutomationPipeline


def main():
    pipeline = AutomationPipeline(output_dir="output")

    # Parameters
    duration = 10.0  # seconds
    template_name = "Education"  # try "Music Video", etc.
    bpm = 100
    output_name = "standalone_demo"

    result = pipeline.generate_animation_only(
        duration=duration,
        template_name=template_name,
        output_name=output_name,
        bpm=bpm,
    )

    if result.success:
        print("✅ Standalone animation generated")
        print(f"   Animation: {result.animation_path}")
        print(f"   Stats: {result.processing_stats}")
    else:
        print("❌ Generation failed:", result.error_message)


if __name__ == "__main__":
    main()
