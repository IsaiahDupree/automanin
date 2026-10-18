from manim import *

class DerivativeExplanation(Scene):
    def construct(self):
        # Create the text labels for the explanation
        title = Text("Derivative in Calculus", color=BLUE).scale(1.2)
        title.to_edge(UP)
        definition = Text("The derivative measures how a function changes", color=YELLOW, font_size=24)
        definition.next_to(title, DOWN, buff=0.5)
        example = Text("Like speed from position", color=GREEN, font_size=20)
        example.next_to(definition, DOWN, buff=0.3)

        # Create the animation for the function f(x) = x^2
        axes = Axes(x_range=[-2,2,1], y_range=[0,4,1], x_length=5, y_length=4)
        axes.to_edge(DOWN, buff=1)
        axes_labels = axes.get_axis_labels(x_label="x", y_label="f(x)")
        function = axes.plot(lambda x: x**2, color=WHITE, stroke_width=3)
        
        # Create a point that moves along the curve
        dot = Dot(color=RED)
        dot.move_to(axes.coords_to_point(1, 1))
        
        # Create tangent line
        tangent = axes.plot(lambda x: 2*x - 1, color=RED, x_range=[0, 2])

        # Animate everything
        self.play(Write(title))
        self.wait(1)
        self.play(Write(definition))
        self.wait(1)
        self.play(Write(example))
        self.wait(1)
        self.play(Create(axes), Write(axes_labels))
        self.wait(1)
        self.play(Create(function))
        self.wait(1)
        self.play(Create(dot))
        self.wait(1)
        self.play(Create(tangent))
        self.wait(2)