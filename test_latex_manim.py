from manim import *

class TestLatex(Scene):
    def construct(self):
        # Test LaTeX rendering
        equation = MathTex(r"\frac{d}{dx}x^2 = 2x")
        equation.scale(2)
        
        title = Text("LaTeX Test", font_size=48)
        title.to_edge(UP)
        
        self.play(Write(title))
        self.wait(1)
        self.play(Write(equation))
        self.wait(2)
