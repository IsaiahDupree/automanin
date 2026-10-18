"""
Render a CAD assembly animation (no base media) using the AutomationPipeline.
Supply a list of CAD part files (e.g., .stl/.obj/.ply/.glb/.gltf). If 'trimesh'
exists, part bounding boxes are estimated from meshes; otherwise defaults are used.

Run:
    python examples/cad_assembly_example.py
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from pipeline import AutomationPipeline


def main():
    pipeline = AutomationPipeline(output_dir="output")

    # Provide your CAD files here
    cad_files = [
        # "assets/parts/bracket.stl",
        # "assets/parts/shaft.obj",
        # "assets/parts/plate.stl",
    ]

    if not cad_files:
        print("No CAD files specified. Edit this script and add file paths in cad_files[].")
        return

    result = pipeline.generate_cad_assembly(
        cad_files=cad_files,
        output_name="cad_assembly_demo",
        mode="assemble",  # or "explode"
        duration=10.0,
        part_names=None,   # or a list of names matching cad_files order
    )

    if result.success:
        print("✅ CAD assembly animation generated")
        print(f"   Animation: {result.animation_path}")
        print(f"   Stats: {result.processing_stats}")
    else:
        print("❌ Generation failed:", result.error_message)


if __name__ == "__main__":
    main()
