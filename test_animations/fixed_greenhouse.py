import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from manim import *
from core.layout_manager import LayoutManager, LayoutZone, create_safe_title

class FixedGreenhouseEffect(Scene):
    def construct(self):
        # Initialize layout manager
        layout = LayoutManager()
        
        # Title - positioned safely at top
        title = create_safe_title("Greenhouse Effect", layout)
        self.play(Write(title))
        self.wait(1)

        # Earth and Sun positioned in diagram zone
        earth = Circle(radius=1.0, color=BLUE, fill_opacity=0.8)
        sun = Circle(radius=0.5, color=YELLOW, fill_opacity=1)
        
        # Position in diagram zone with proper spacing
        diagram_pos = layout.get_safe_position(LayoutZone.DIAGRAMS)
        earth.move_to(diagram_pos)
        sun.move_to(diagram_pos + np.array([-3, 1.5, 0]))
        
        self.play(Create(earth), Create(sun))
        self.wait(1)

        # Sunlight rays - positioned to not overlap with other elements
        rays = VGroup(*[
            Arrow(start=sun.get_center() + 0.2*RIGHT, 
                  end=earth.get_center() + 0.3*UP + 0.2*LEFT, 
                  color=YELLOW, stroke_width=3)
            for _ in range(3)
        ])
        
        self.play(Create(rays))
        self.wait(1)

        # Atmosphere layer - sized to not interfere with text zones
        atmosphere = Circle(radius=1.4, color=GREEN, fill_opacity=0.2, stroke_width=3)
        atmosphere.move_to(earth.get_center())
        
        self.play(Create(atmosphere))
        self.wait(1)

        # CO2 molecules positioned around atmosphere
        co2_molecules = VGroup(*[
            Circle(radius=0.06, color=RED, fill_opacity=1).shift(
                earth.get_center() + 
                1.2 * np.array([np.cos(i*np.pi/4), np.sin(i*np.pi/4), 0])
            )
            for i in range(8)
        ])
        
        # CO2 label positioned safely in label zone
        co2_label = Text("CO₂ Molecules", font_size=18, color=RED)
        label_pos = layout.get_safe_position(LayoutZone.LABELS, offset=np.array([3, 0, 0]))
        co2_label.move_to(label_pos)
        
        self.play(Create(co2_molecules))
        self.play(Write(co2_label))
        self.wait(1)

        # Heat waves from Earth - positioned to avoid overlap
        heat_waves = VGroup(*[
            CurvedArrow(
                start_point=earth.get_center() + 0.5*UP,
                end_point=earth.get_center() + 1.0*UP,
                color=RED, stroke_width=2
            )
            for _ in range(3)
        ])
        
        self.play(Create(heat_waves))
        self.wait(1)

        # Clear title to make room for explanation text
        self.play(FadeOut(title))

        # Explanation text positioned in main content zone
        explanation = VGroup(
            Text("1. Sunlight reaches Earth", font_size=20),
            Text("2. Earth radiates heat", font_size=20),
            Text("3. CO₂ traps heat in atmosphere", font_size=20),
            Text("4. Temperature increases", font_size=20)
        )
        explanation.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        exp_pos = layout.get_safe_position(LayoutZone.MAIN_CONTENT, offset=np.array([-4, 1, 0]))
        explanation.move_to(exp_pos)
        
        self.play(Write(explanation))
        self.wait(2)

        # Temperature indicator positioned safely on the right
        thermometer = VGroup(
            Rectangle(width=0.2, height=1.2, color=WHITE),
            Rectangle(width=0.15, height=0.8, color=RED, fill_opacity=0.8).shift(DOWN*0.2)
        )
        thermo_pos = layout.get_safe_position(LayoutZone.MAIN_CONTENT, offset=np.array([4, 0, 0]))
        thermometer.move_to(thermo_pos)
        
        temp_label = Text("Rising\nTemperature", font_size=16)
        temp_label.next_to(thermometer, RIGHT, buff=0.2)
        
        self.play(Create(thermometer), Write(temp_label))
        self.wait(2)

        # Final message positioned in footer zone
        final_message = Text("This leads to climate change", font_size=22, color=ORANGE)
        footer_pos = layout.get_safe_position(LayoutZone.FOOTER)
        final_message.move_to(footer_pos)
        
        self.play(Write(final_message))
        self.wait(3)
