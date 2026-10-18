from manim import *

class SimpleGreenhouseEffect(Scene):
    def construct(self):
        # Title
        title = Text("Greenhouse Effect", font_size=36)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(1)

        # Earth and Sun
        earth = Circle(radius=1.2, color=BLUE, fill_opacity=0.8)
        earth.shift(DOWN*0.5)
        
        sun = Circle(radius=0.6, color=YELLOW, fill_opacity=1)
        sun.shift(UP*2 + LEFT*2.5)
        
        self.play(Create(earth), Create(sun))
        self.wait(1)

        # Sunlight rays
        rays = VGroup(*[
            Arrow(start=sun.get_center() + 0.2*RIGHT, 
                  end=earth.get_center() + 0.4*UP + 0.2*LEFT, 
                  color=YELLOW, stroke_width=3)
            for _ in range(3)
        ])
        
        self.play(Create(rays))
        self.wait(1)

        # Atmosphere layer
        atmosphere = Circle(radius=1.8, color=GREEN, fill_opacity=0.2, stroke_width=3)
        atmosphere.shift(DOWN*0.5)
        
        self.play(Create(atmosphere))
        self.wait(1)

        # CO2 molecules (simple circles)
        co2_molecules = VGroup(*[
            Circle(radius=0.08, color=RED, fill_opacity=1).shift(
                atmosphere.get_center() + 
                1.5 * np.array([np.cos(i*np.pi/4), np.sin(i*np.pi/4), 0])
            )
            for i in range(8)
        ])
        
        co2_label = Text("CO₂", font_size=16, color=RED)
        co2_label.next_to(co2_molecules[0], UP, buff=0.1)
        
        self.play(Create(co2_molecules))
        self.play(Write(co2_label))
        self.wait(1)

        # Heat waves from Earth
        heat_waves = VGroup(*[
            CurvedArrow(
                start_point=earth.get_center() + 0.6*UP,
                end_point=earth.get_center() + 1.2*UP,
                color=RED, stroke_width=2
            )
            for _ in range(4)
        ])
        
        self.play(Create(heat_waves))
        self.wait(1)

        # Trapped heat text
        trapped_text = Text("Heat Trapped!", font_size=24, color=RED)
        trapped_text.shift(UP*2.5)
        
        self.play(Write(trapped_text))
        self.wait(2)

        # Temperature increase visualization
        thermometer = VGroup(
            Rectangle(width=0.2, height=1.5, color=WHITE),
            Rectangle(width=0.15, height=1, color=RED, fill_opacity=0.8).shift(DOWN*0.25)
        )
        thermometer.shift(RIGHT*3)
        
        temp_label = Text("Temperature\nRising", font_size=18)
        temp_label.next_to(thermometer, RIGHT)
        
        self.play(Create(thermometer), Write(temp_label))
        self.wait(3)
