from manim import *

class SimpleTest(Scene):
    def construct(self):
        # Create simple shapes without LaTeX
        circle = Circle(radius=1, color=BLUE)
        square = Square(side_length=2, color=RED)
        
        # Simple text without math symbols
        title = Text("Simple Manim Test", color=WHITE, font_size=36)
        title.to_edge(UP)
        
        # Animate
        self.play(Write(title))
        self.wait(1)
        self.play(Create(circle))
        self.wait(1)
        self.play(Transform(circle, square))
        self.wait(2)
