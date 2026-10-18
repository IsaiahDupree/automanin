"""
Angle of Attack educational ManimGL scene.
Renders a simplified airfoil, chord line, relative wind vector, and angle arc,
with labels and a brief animation demonstrating the angle concept.
"""
from manimlib.scene.scene import Scene
from manimlib.mobject.geometry import Line, Polygon, Arc, Arrow
from manimlib.mobject.svg.tex_mobject import TexMobject, TextMobject
from manimlib.mobject.types.vectorized_mobject import VGroup
from manimlib.animation.creation import ShowCreation, FadeIn, FadeOut
from manimlib.animation.transform import Rotate
from manimlib.constants import WHITE, BLUE, YELLOW, RED, UP, DOWN

import math


class AngleOfAttackScene(Scene):
    def __init__(self, duration: float = 15.0, **kwargs):
        self.duration = duration
        super().__init__(**kwargs)

    def construct(self):
        # Simplified airfoil as polygon (upper camber + lower line)
        airfoil = Polygon(
            (-4.0, 0.0, 0), (-2.5, 0.4, 0), (0.0, 0.6, 0), (2.5, 0.2, 0), (4.0, 0.0, 0),
            (2.5, -0.1, 0), (0.0, -0.2, 0), (-2.5, -0.05, 0),
            color=WHITE
        )
        airfoil.set_stroke(width=3)

        # Chord line from leading edge to trailing edge
        chord = Line((-4.0, 0.0, 0), (4.0, 0.0, 0), color=BLUE)

        # Relative wind vector (initially aligned with negative x-axis)
        wind = Arrow((4.7, 1.5, 0), (-4.7, 1.5, 0), color=YELLOW)

        # Angle arc between chord and incoming wind direction at leading edge
        # Angle of attack alpha measured between chord line and relative wind
        arc_radius = 1.2
        alpha_deg = 8
        alpha_rad = math.radians(alpha_deg)
        arc = Arc(
            start_angle=math.pi,  # along negative x (wind direction)
            angle=-alpha_rad,     # towards chord line (clockwise)
            radius=arc_radius,
            arc_center=(-4.0, 0.0, 0),
            color=RED,
        )

        # Labels
        label_alpha = TextMobject(r"$\\alpha$ (Angle of Attack)")
        label_alpha.next_to(arc, direction=UP, buff=0.2)

        label_chord = TextMobject("Chord Line")
        label_chord.next_to(chord, direction=DOWN, buff=0.2)

        label_wind = TextMobject("Relative Wind")
        label_wind.next_to(wind, direction=UP, buff=0.2)

        eq_lift = TexMobject(r"L = \tfrac{1}{2} \rho V^2 S C_L(\alpha)").scale(0.8)
        eq_lift.to_edge(self.BOTTOM).shift((0, 0.6, 0))

        group = VGroup(airfoil, chord, wind, arc, label_alpha, label_chord, label_wind, eq_lift)

        # Introduce elements
        self.play(ShowCreation(airfoil), run_time=1.0)
        self.play(ShowCreation(chord), FadeIn(label_chord), run_time=0.8)
        self.play(ShowCreation(wind), FadeIn(label_wind), run_time=0.8)
        self.play(ShowCreation(arc), FadeIn(label_alpha), run_time=0.8)
        self.play(FadeIn(eq_lift), run_time=0.8)

        # Demonstrate changing angle of attack by rotating airfoil (or wind)
        # Rotate chord+airfoil around leading edge slightly to vary alpha
        pivot = (-4.0, 0.0, 0)

        # Animate small oscillation to show effect using Rotate
        self.play(Rotate(airfoil, angle=math.radians(+5), about_point=pivot),
                  Rotate(chord, angle=math.radians(+5), about_point=pivot), run_time=1.2)
        self.play(Rotate(airfoil, angle=math.radians(-7), about_point=pivot),
                  Rotate(chord, angle=math.radians(-7), about_point=pivot), run_time=1.2)
        self.play(Rotate(airfoil, angle=math.radians(+2), about_point=pivot),
                  Rotate(chord, angle=math.radians(+2), about_point=pivot), run_time=1.0)

        # Hold briefly
        self.wait(0.8)

        # Outro
        self.play(FadeOut(group, lag_ratio=0.1), run_time=1.0)
        self.wait(0.2)
