"""
CAD animation utilities for displaying single CAD parts and assemblies in an
interesting manner using ManimGL. This module focuses on a 2D illustrative
assembly animation that approximates CAD geometry by using bounding boxes from
CAD meshes when available.

If 'trimesh' is installed, we load each CAD file (.stl/.obj/.ply/.glb/.gltf)
just to compute its bounding box dimensions. We then visualize each part as a
colored Rectangle with a label and animate an exploded view or an assembly
(converging into place).

This avoids heavy 3D mesh rendering and remains robust with ManimGL.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple
import math
import random

# ManimGL imports
from manimlib.scene.scene import Scene
from manimlib.mobject.geometry import Rectangle
from manimlib.mobject.svg.tex_mobject import TexText
from manimlib.animation.creation import FadeIn, FadeOut
from manimlib.animation.transform import Transform, ApplyMethod
from manimlib.animation.composition import Succession
from manimlib.mobject.types.vectorized_mobject import VGroup
from manimlib.constants import BLUE, GREEN, RED, YELLOW, PURPLE, ORANGE, WHITE

# Optional trimesh for CAD bbox
try:
    import trimesh  # type: ignore
except Exception:  # pragma: no cover
    trimesh = None


@dataclass
class CADPartSpec:
    path: Path
    name: Optional[str] = None
    color: Optional[Tuple[float, float, float]] = None


def _pick_color(i: int) -> Tuple[float, float, float]:
    palette = [BLUE, GREEN, RED, YELLOW, PURPLE, ORANGE]
    return palette[i % len(palette)]


def _bbox_from_cad(path: Path) -> Tuple[float, float]:
    """Return (width, height) in arbitrary units from CAD bbox or fallback."""
    if trimesh is None:
        return (2.0, 1.2)
    try:
        mesh = trimesh.load(str(path), force='mesh')
        if mesh is None or mesh.bounds is None:
            return (2.0, 1.2)
        bounds = mesh.bounds  # shape (2, 3)
        size = bounds[1] - bounds[0]
        # Project to 2D (x, y) sizes for a simple rectangle approximation
        w = float(max(size[0], 0.2))
        h = float(max(size[1], 0.2))
        # Normalize to a modest display size
        scale = 2.0 / max(w, h, 1e-6)
        return (w * scale, h * scale)
    except Exception:
        return (2.0, 1.2)


class CADAssemblyScene(Scene):
    """Manim scene that animates an assembly of CAD parts in 2D."""

    def __init__(self, parts: List[CADPartSpec], mode: str = "assemble", duration: float = 10.0, **kwargs):
        self.parts = parts
        self.mode = mode  # 'assemble' or 'explode'
        self.duration = duration
        super().__init__(**kwargs)

    def construct(self):
        # Compute rectangles and start/target positions
        groups = []
        target_positions = []

        n = max(1, len(self.parts))
        radius = 3.5
        angle_step = 2 * math.pi / n

        for i, spec in enumerate(self.parts):
            color = spec.color or _pick_color(i)
            w, h = _bbox_from_cad(spec.path)
            rect = Rectangle(width=w, height=h, color=color)
            label_text = spec.name or spec.path.stem
            label = TexText(label_text).scale(0.5)
            label.next_to(rect, direction=rect.UP, buff=0.1)
            group = VGroup(rect, label)
            groups.append(group)

            theta = i * angle_step
            exploded_pos = (radius * math.cos(theta), radius * math.sin(theta), 0)
            target_pos = (1.0 * math.cos(theta / 2), 0.6 * math.sin(theta / 2), 0)
            target_positions.append((exploded_pos, target_pos))

        # Initial placement
        if self.mode == "assemble":
            # Start exploded, end near center
            for g, (exploded, _target) in zip(groups, target_positions):
                g.move_to(exploded)
        else:
            # Start assembled, end exploded
            for g, (_exploded, target) in zip(groups, target_positions):
                g.move_to(target)

        # Bring on screen
        self.play(*[FadeIn(g, lag_ratio=0.1) for g in groups], run_time=1.0)

        # Animate motion
        animations = []
        for g, (exploded, target) in zip(groups, target_positions):
            if self.mode == "assemble":
                animations.append(ApplyMethod(g.move_to, target))
            else:
                animations.append(ApplyMethod(g.move_to, exploded))
        self.play(*animations, run_time=max(2.0, self.duration * 0.6))

        # Small shuffle/fit motions to make it interesting
        jitter_anims = []
        for g in groups:
            dx = (random.random() - 0.5) * 0.4
            dy = (random.random() - 0.5) * 0.4
            jitter_anims.append(ApplyMethod(g.shift, (dx, dy, 0)))
        self.play(*jitter_anims, run_time=1.0)

        # Fade out
        self.play(*[FadeOut(g, lag_ratio=0.1) for g in groups], run_time=1.0)
        self.wait(0.2)
