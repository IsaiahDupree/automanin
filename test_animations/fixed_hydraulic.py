from manim import *
import numpy as np

# Simple layout management without external dependencies
class SimpleLayoutManager:
    def __init__(self):
        self.frame_width = 14.22
        self.frame_height = 8.0
        self.margin = 0.5
        
    def get_title_position(self):
        return np.array([0, 3.2, 0])
    
    def get_main_position(self, offset=np.array([0, 0, 0])):
        return np.array([0, 0.5, 0]) + offset
    
    def get_equation_position(self):
        return np.array([0, -1.5, 0])
    
    def get_footer_position(self):
        return np.array([0, -3.2, 0])

class FixedHydraulicPower(Scene):
    def construct(self):
        # Initialize layout manager
        layout = SimpleLayoutManager()
        
        # Title - positioned safely at top
        title = Text("Hydraulic Power Calculation", font_size=32)
        title.move_to(layout.get_title_position())
        self.play(Write(title))
        self.wait(1)

        # Create dam visualization with proper spacing
        dam_base = Rectangle(width=3, height=0.6, color=GRAY, fill_opacity=0.8)
        water = Rectangle(width=2.5, height=1.2, color=BLUE, fill_opacity=0.6)
        turbine = Circle(radius=0.3, color=GREEN, fill_opacity=0.7)
        flow_arrow = Arrow(start=UP*0.6, end=DOWN*0.6, color=BLUE, stroke_width=4)
        
        # Position diagram elements with no overlap
        diagram_pos = layout.get_main_position(np.array([0, 1, 0]))
        dam_base.move_to(diagram_pos + DOWN*0.8)
        water.move_to(diagram_pos + UP*0.2)
        turbine.move_to(diagram_pos + DOWN*0.5)
        flow_arrow.move_to(diagram_pos)
        
        self.play(Create(dam_base))
        self.play(Create(water))
        self.play(Create(turbine))
        self.play(Create(flow_arrow))
        self.wait(2)

        # Clear diagram and show formula
        diagram_group = VGroup(dam_base, water, turbine, flow_arrow)
        self.play(FadeOut(diagram_group), FadeOut(title))
        
        # Formula section with safe positioning
        formula_title = Text("Power Formula:", font_size=26, color=YELLOW)
        formula_title.move_to(layout.get_title_position())
        
        formula = Text("P = m × g × h × η", font_size=28)
        formula.move_to(layout.get_main_position(np.array([0, 1, 0])))
        
        self.play(Write(formula_title))
        self.play(Write(formula))
        self.wait(1)

        # Variable explanations with proper vertical spacing
        variables = VGroup(
            Text("P = Power (Watts)", font_size=18),
            Text("m = Mass flow rate (kg/s)", font_size=18),
            Text("g = Gravity (9.8 m/s²)", font_size=18),
            Text("h = Height (m)", font_size=18),
            Text("η = Efficiency", font_size=18)
        )
        variables.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        variables.move_to(layout.get_main_position(np.array([0, -0.5, 0])))
        
        self.play(Write(variables))
        self.wait(2)

        # Clear and show example calculation
        self.play(FadeOut(VGroup(formula_title, formula, variables)))
        
        # Example calculation with column layout to prevent overlap
        example_title = Text("Example Calculation:", font_size=26, color=GREEN)
        example_title.move_to(layout.get_title_position())
        
        # Left column - input values
        example_values = VGroup(
            Text("Mass flow: 500 kg/s", font_size=20),
            Text("Height: 100 m", font_size=20),
            Text("Efficiency: 85%", font_size=20)
        )
        example_values.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        example_values.move_to(layout.get_main_position(np.array([-3.5, 0.5, 0])))
        
        # Right column - calculation
        calculation = Text("P = 500 × 9.8 × 100 × 0.85", font_size=20)
        calculation.move_to(layout.get_main_position(np.array([2.5, 0.5, 0])))
        
        # Bottom - result with clear separation
        result = Text("P = 416,500 W = 416.5 kW", font_size=24, color=YELLOW)
        result.move_to(layout.get_equation_position())
        
        # Animate with proper timing and no overlaps
        self.play(Write(example_title))
        self.wait(0.5)
        self.play(Write(example_values))
        self.wait(0.5)
        self.play(Write(calculation))
        self.wait(1)
        self.play(Write(result))
        self.wait(3)
