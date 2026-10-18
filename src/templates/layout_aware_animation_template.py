#!/usr/bin/env python3
"""
Layout-Aware Animation Template for Thermodynamics Educational Videos
Prevents overlapping elements and ensures professional presentation
"""

from manim import *
import numpy as np

class LayoutAwareAnimationTemplate:
    """Template for creating layout-aware thermodynamics animations"""
    
    @staticmethod
    def get_layout_manager():
        """Returns a simple layout manager for consistent positioning"""
        class SimpleLayoutManager:
            def __init__(self):
                self.frame_width = 14.22
                self.frame_height = 8.0
                self.margin = 0.5
                
            def get_title_pos(self):
                return np.array([0, 3.2, 0])
            
            def get_main_pos(self, offset=np.array([0, 0, 0])):
                return np.array([0, 0.5, 0]) + offset
            
            def get_equation_pos(self):
                return np.array([0, -1.5, 0])
            
            def get_footer_pos(self):
                return np.array([0, -3.2, 0])
            
            def get_left_column_pos(self, y_offset=0):
                return np.array([-3.5, y_offset, 0])
            
            def get_right_column_pos(self, y_offset=0):
                return np.array([3.5, y_offset, 0])
        
        return SimpleLayoutManager()
    
    @staticmethod
    def create_safe_title(text: str, layout_manager, color=WHITE):
        """Create a safely positioned title"""
        title = Text(text, font_size=30, color=color)
        title.move_to(layout_manager.get_title_pos())
        return title
    
    @staticmethod
    def create_safe_content(text: str, layout_manager, offset=np.array([0, 0, 0]), font_size=22):
        """Create safely positioned content text"""
        content = Text(text, font_size=font_size)
        content.move_to(layout_manager.get_main_pos(offset))
        return content
    
    @staticmethod
    def create_safe_equation(equation: str, layout_manager, offset=np.array([0, 0, 0])):
        """Create safely positioned equation"""
        eq = Text(equation, font_size=26)  # Use Text instead of MathTex to avoid LaTeX issues
        eq.move_to(layout_manager.get_equation_pos() + offset)
        return eq
    
    @staticmethod
    def create_column_layout(left_elements: list, right_elements: list, layout_manager):
        """Create two-column layout to prevent overlaps"""
        # Left column
        left_group = VGroup(*left_elements)
        left_group.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        left_group.move_to(layout_manager.get_left_column_pos(0.5))
        
        # Right column
        right_group = VGroup(*right_elements)
        right_group.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        right_group.move_to(layout_manager.get_right_column_pos(0.5))
        
        return left_group, right_group
    
    @staticmethod
    def create_thermodynamics_diagram(diagram_type: str, layout_manager):
        """Create common thermodynamics diagrams with safe positioning"""
        diagram_pos = layout_manager.get_main_pos(np.array([0, 1, 0]))
        
        if diagram_type == "phase_diagram":
            # Simple phase diagram representation
            axes = VGroup(
                Line(LEFT*2, RIGHT*2, color=WHITE),  # x-axis
                Line(DOWN*1.5, UP*1.5, color=WHITE)  # y-axis
            )
            axes.move_to(diagram_pos)
            
            # Phase regions
            solid_region = Rectangle(width=1.5, height=1, color=BLUE, fill_opacity=0.3)
            liquid_region = Rectangle(width=1.5, height=1, color=GREEN, fill_opacity=0.3)
            gas_region = Rectangle(width=1.5, height=1, color=RED, fill_opacity=0.3)
            
            solid_region.move_to(diagram_pos + LEFT*1.5 + DOWN*0.5)
            liquid_region.move_to(diagram_pos + UP*0.5)
            gas_region.move_to(diagram_pos + RIGHT*1.5 + UP*0.5)
            
            return VGroup(axes, solid_region, liquid_region, gas_region)
        
        elif diagram_type == "molecular":
            # Simple molecular representation
            molecules = VGroup(*[
                Circle(radius=0.1, color=BLUE, fill_opacity=0.8).shift(
                    0.3*i*RIGHT + 0.3*j*UP
                )
                for i in range(-2, 3) for j in range(-1, 2)
            ])
            molecules.move_to(diagram_pos)
            return molecules
        
        else:
            # Default simple diagram
            diagram = Circle(radius=1, color=YELLOW, fill_opacity=0.3)
            diagram.move_to(diagram_pos)
            return diagram

# Example usage template
class ThermodynamicsAnimationExample(Scene):
    def construct(self):
        # Initialize layout manager
        template = LayoutAwareAnimationTemplate()
        layout = template.get_layout_manager()
        
        # Title - always at top, never overlaps
        title = template.create_safe_title("Thermodynamics Concept", layout, BLUE)
        self.play(Write(title))
        self.wait(1)

        # Main content with proper positioning
        definition = template.create_safe_content(
            "Clear definition of the concept",
            layout,
            offset=np.array([0, 1, 0])
        )
        self.play(Write(definition))
        self.wait(2)

        # Create diagram without overlapping text
        diagram = template.create_thermodynamics_diagram("phase_diagram", layout)
        self.play(Create(diagram))
        self.wait(2)

        # Clear previous content before showing new section
        self.play(FadeOut(VGroup(definition, diagram)))

        # Two-column layout for complex information
        left_content = [
            Text("Property 1", font_size=20),
            Text("Property 2", font_size=20),
            Text("Property 3", font_size=20)
        ]
        
        right_content = [
            Text("Value 1", font_size=20),
            Text("Value 2", font_size=20),
            Text("Value 3", font_size=20)
        ]
        
        left_group, right_group = template.create_column_layout(
            left_content, right_content, layout
        )
        
        self.play(Write(left_group))
        self.play(Write(right_group))
        self.wait(2)

        # Equation at bottom, clearly separated
        equation = template.create_safe_equation("P = ρgh", layout)
        self.play(Write(equation))
        self.wait(2)

        # Footer message
        footer = Text("Key takeaway message", font_size=18, color=GREEN)
        footer.move_to(layout.get_footer_pos())
        self.play(Write(footer))
        self.wait(3)

def generate_layout_aware_code_template(title: str, content_type: str, key_concepts: list) -> str:
    """Generate layout-aware Manim code template"""
    
    template = f'''from manim import *
import numpy as np

class SimpleLayoutManager:
    def get_title_pos(self): return np.array([0, 3.2, 0])
    def get_main_pos(self, offset=np.array([0,0,0])): return np.array([0, 0.5, 0]) + offset
    def get_equation_pos(self): return np.array([0, -1.5, 0])
    def get_footer_pos(self): return np.array([0, -3.2, 0])
    def get_left_column_pos(self, y=0.5): return np.array([-3.5, y, 0])
    def get_right_column_pos(self, y=0.5): return np.array([3.5, y, 0])

class {title.replace(" ", "")}Scene(Scene):
    def construct(self):
        layout = SimpleLayoutManager()
        
        # Title - positioned safely at top
        title = Text("{title}", font_size=30)
        title.move_to(layout.get_title_pos())
        self.play(Write(title))
        self.wait(1)

        # Main content - positioned in main zone
        content = Text("Educational content here", font_size=22)
        content.move_to(layout.get_main_pos(np.array([0, 1, 0])))
        self.play(Write(content))
        self.wait(2)

        # Clear before showing new content
        self.play(FadeOut(VGroup(title, content)))

        # Key concepts in column layout
        concepts = VGroup(
            {', '.join([f'Text("{concept}", font_size=20)' for concept in key_concepts[:3]])}
        )
        concepts.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        concepts.move_to(layout.get_left_column_pos())
        
        self.play(Write(concepts))
        self.wait(2)

        # Equation or formula
        equation = Text("Relevant equation", font_size=24)
        equation.move_to(layout.get_equation_pos())
        self.play(Write(equation))
        self.wait(2)

        # Footer message
        footer = Text("Summary or key takeaway", font_size=18, color=GREEN)
        footer.move_to(layout.get_footer_pos())
        self.play(Write(footer))
        self.wait(3)
'''
    
    return template
