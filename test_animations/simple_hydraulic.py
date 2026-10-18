from manim import *

class SimpleHydraulicPower(Scene):
    def construct(self):
        # Title using Text instead of Title to avoid LaTeX
        title = Text("Hydraulic Power Calculation", font_size=36)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(1)

        # Create simple dam visualization
        dam_base = Rectangle(width=4, height=0.8, color=GRAY, fill_opacity=0.8)
        dam_base.shift(DOWN*2)
        
        water = Rectangle(width=3.5, height=1.5, color=BLUE, fill_opacity=0.6)
        water.shift(UP*0.3)
        
        turbine = Circle(radius=0.4, color=GREEN, fill_opacity=0.7)
        turbine.shift(DOWN*1.5)
        
        # Water flow arrow
        flow_arrow = Arrow(start=UP*0.8, end=DOWN*0.8, color=BLUE, stroke_width=6)
        
        self.play(Create(dam_base))
        self.play(Create(water))
        self.play(Create(turbine))
        self.play(Create(flow_arrow))
        self.wait(2)

        # Clear and show formula
        self.play(FadeOut(VGroup(dam_base, water, turbine, flow_arrow)))
        
        # Power formula using Text
        formula_title = Text("Power Formula:", font_size=28, color=YELLOW)
        formula_title.shift(UP*1.5)
        
        formula = Text("P = m × g × h × η", font_size=32)
        formula.shift(UP*0.5)
        
        # Variable explanations
        variables = VGroup(
            Text("P = Power (Watts)", font_size=20),
            Text("m = Mass flow rate (kg/s)", font_size=20),
            Text("g = Gravity (9.8 m/s²)", font_size=20),
            Text("h = Height (m)", font_size=20),
            Text("η = Efficiency", font_size=20)
        ).arrange(DOWN, aligned_edge=LEFT)
        variables.shift(DOWN*1)
        
        self.play(Write(formula_title))
        self.play(Write(formula))
        self.wait(1)
        self.play(Write(variables))
        self.wait(2)

        # Example calculation
        self.play(FadeOut(VGroup(formula_title, formula, variables)))
        
        example_title = Text("Example:", font_size=28, color=GREEN)
        example_title.shift(UP*2)
        
        example_values = VGroup(
            Text("Mass flow: 500 kg/s", font_size=24),
            Text("Height: 100 m", font_size=24),
            Text("Efficiency: 85%", font_size=24)
        ).arrange(DOWN, aligned_edge=LEFT)
        example_values.shift(UP*0.5)
        
        calculation = Text("P = 500 × 9.8 × 100 × 0.85", font_size=24)
        calculation.shift(DOWN*0.5)
        
        result = Text("P = 416,500 W = 416.5 kW", font_size=28, color=YELLOW)
        result.shift(DOWN*1.5)
        
        self.play(Write(example_title))
        self.play(Write(example_values))
        self.wait(1)
        self.play(Write(calculation))
        self.wait(1)
        self.play(Write(result))
        self.wait(3)
