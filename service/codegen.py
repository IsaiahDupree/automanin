from __future__ import annotations

import re
from typing import Tuple, Optional

from .models import RenderRequest


def _sanitize_scene_name(title: str) -> str:
    name = re.sub(r"[^0-9a-zA-Z]+", "", title.title())
    if not name:
        name = "Generated"
    if not name.endswith("Scene"):
        name += "Scene"
    return name


def build_manim_code(req: RenderRequest, target_duration_s: Optional[float] = None) -> Tuple[str, str]:
    """
    Build minimal ManimCE scene code from the request.

    Returns: (code_str, scene_class_name)
    """
    scene_name = _sanitize_scene_name(req.title)

    bullet_items = req.key_concepts[:6]
    bullet_lines = ",\n            ".join([f'Text("{item}", font_size=28)' for item in bullet_items]) or ""

    # Keep template free of LaTeX usage to avoid TeX deps in Docker
    code = f"""from manim import *
import numpy as np

class {scene_name}(Scene):
    def construct(self):
        PAD_SECONDS = {target_duration_s if target_duration_s is not None else 'None'}

        title = Text({req.title!r}, font_size=40, color=BLUE)
        title.to_edge(UP)
        self.play(Write(title), run_time=0.8)
        self.wait(0.4)

        if {bool(bullet_items)}:
            bullets = VGroup(
                {bullet_lines}
            )
            # Constrain each bullet to a max width
            max_w = config.frame_width * 0.9
            for m in bullets:
                if m.width > max_w:
                    m.scale_to_fit_width(max_w)

            bullets.arrange(DOWN, aligned_edge=LEFT, buff=0.25)
            bullets.scale(0.7)

            # Ensure bullets fit in the vertical space below the title
            available_h = config.frame_height - title.height - 1.2
            if bullets.height > available_h:
                bullets.scale_to_fit_height(available_h)

            bullets.next_to(title, DOWN, buff=0.6)
            bullets.to_edge(LEFT, buff=0.6)
            self.play(LaggedStart(*[Write(m) for m in bullets], lag_ratio=0.15), run_time=1.2)
            self.wait(0.8)

        # Outro
        self.play(FadeOut(VGroup(*self.mobjects)), run_time=0.6)
        self.wait(0.2)

        # Pad to better match external audio length if specified
        if PAD_SECONDS is not None and PAD_SECONDS > 0:
            self.wait(PAD_SECONDS)
"""
    return code, scene_name
