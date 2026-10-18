from manim import *

class GreenhouseEffect(Scene):
    def construct(self):
        # Title
        title = Title("Greenhouse Effect and Climate Change", font_size=44)
        self.play(Write(title))
        self.wait(1)

        # Earth and Sun setup
        earth = Circle(radius=1.5, color=BLUE, fill_opacity=0.8).shift(DOWN*0.5)
        sun = Circle(radius=0.8, color=YELLOW, fill_opacity=1).shift(UP*2 + LEFT*3)
        
        # Sunlight rays
        rays = VGroup(*[
            Arrow(start=sun.get_center() + 0.3*RIGHT, 
                  end=earth.get_center() + 0.5*UP + 0.3*LEFT, 
                  color=YELLOW, stroke_width=4)
            for _ in range(3)
        ])
        
        self.play(Create(earth), Create(sun))
        self.play(Create(rays))
        self.wait(1)

        # Atmosphere layer
        atmosphere = Annulus(inner_radius=1.6, outer_radius=2.2, 
                           color=GREEN, fill_opacity=0.3).shift(DOWN*0.5)
        
        # CO2 molecules
        co2_molecules = VGroup(*[
            VGroup(
                Circle(radius=0.1, color=RED, fill_opacity=1),
                Circle(radius=0.08, color=BLACK, fill_opacity=1).shift(LEFT*0.15),
                Circle(radius=0.08, color=BLACK, fill_opacity=1).shift(RIGHT*0.15)
            ).shift(atmosphere.get_center() + 
                   np.array([np.random.uniform(-1.5, 1.5), 
                            np.random.uniform(-0.3, 0.3), 0]))
            for _ in range(8)
        ])

        self.play(FadeOut(title))
        self.play(Create(atmosphere))
        self.play(Create(co2_molecules))
        self.wait(1)

        # Heat trapping visualization
        heat_waves = VGroup(*[
            CurvedArrow(start_point=earth.get_center() + UP*0.8,
                       end_point=earth.get_center() + UP*1.5,
                       color=RED, stroke_width=3)
            for _ in range(4)
        ])
        
        trapped_text = Text("Heat Trapped by CO₂", font_size=24, color=RED).shift(UP*3)
        
        self.play(Create(heat_waves))
        self.play(Write(trapped_text))
        self.wait(2)

        # Temperature increase
        thermometer = VGroup(
            Rectangle(width=0.3, height=2, color=WHITE).shift(RIGHT*3),
            Rectangle(width=0.25, height=1.2, color=RED, fill_opacity=0.8).shift(RIGHT*3 + DOWN*0.4)
        )
        temp_label = Text("Temperature Rising", font_size=20).next_to(thermometer, RIGHT)
        
        self.play(Create(thermometer), Write(temp_label))
        self.wait(2)

        # Climate effects
        effects_text = VGroup(
            Text("Climate Change Effects:", font_size=28),
            Text("• Melting ice caps", font_size=20),
            Text("• Extreme weather", font_size=20),
            Text("• Rising sea levels", font_size=20)
        ).arrange(DOWN, aligned_edge=LEFT).shift(LEFT*3 + DOWN*2)
        
        self.play(Write(effects_text))
        self.wait(3)