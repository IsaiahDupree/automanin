from manim import *

class HydraulicPower(Scene):
    def construct(self):
        # Title
        title = Title("Calculating Power in Hydraulic Turbines", font_size=48)
        self.play(Write(title))
        self.wait(1)

        # Create dam diagram
        dam_base = Rectangle(width=6, height=1, color=GRAY).shift(DOWN*2)
        water = Rectangle(width=5, height=2, color=BLUE, fill_opacity=0.7).shift(UP*0.5)
        turbine = Circle(radius=0.5, color=GREEN).shift(DOWN*1.5)
        
        # Water flow arrow
        flow_arrow = Arrow(start=UP*0.5, end=DOWN*1, color=BLUE, stroke_width=8)
        
        self.play(Create(dam_base), Create(water), Create(turbine))
        self.play(Create(flow_arrow))
        self.wait(1)

        # Move to equations
        self.play(FadeOut(VGroup(dam_base, water, turbine, flow_arrow, title)))

        # Power equations
        power_title = Text("Power Calculation", font_size=36).to_edge(UP)
        power_eqn = MathTex(r"P = \frac{E}{t}", font_size=32).shift(UP*1)
        energy_eqn = MathTex(r"E = mgh", font_size=32)
        combined_eqn = MathTex(r"P = \frac{mgh}{t} = \dot{m}gh", font_size=32).shift(DOWN*1)

        self.play(Write(power_title))
        self.play(Write(power_eqn))
        self.wait(1)
        self.play(Write(energy_eqn))
        self.wait(1)
        self.play(Write(combined_eqn))
        self.wait(1)

        # Example calculation
        self.play(FadeOut(VGroup(power_eqn, energy_eqn, combined_eqn)))
        
        example_title = Text("Example Calculation", font_size=32).shift(UP*2)
        values = VGroup(
            Text("Mass flow rate: 500 kg/s", font_size=24),
            Text("Height: 100 m", font_size=24),
            Text("Efficiency: 85%", font_size=24)
        ).arrange(DOWN, aligned_edge=LEFT).shift(UP*0.5)
        
        calc = MathTex(r"P = 500 \times 9.8 \times 100 \times 0.85 = 416.5 \text{ kW}", 
                      font_size=28).shift(DOWN*1.5)

        self.play(Write(example_title))
        self.play(Write(values))
        self.wait(1)
        self.play(Write(calc))
        self.wait(2)