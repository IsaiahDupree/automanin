from manim import *

class SimpleDerivativeExample(Scene):
    def construct(self):
        # Title without LaTeX
        title = Text("Understanding Derivatives", font_size=48, color=BLUE)
        title.to_edge(UP)
        
        # Simple explanation text
        explanation = Text("A derivative shows how fast something changes", 
                         font_size=24, color=YELLOW)
        explanation.next_to(title, DOWN, buff=0.5)
        
        # Create axes
        axes = Axes(
            x_range=[-2, 2, 1],
            y_range=[0, 4, 1],
            x_length=6,
            y_length=4,
            axis_config={"color": WHITE}
        )
        axes.to_edge(DOWN, buff=1)
        
        # Function: f(x) = x^2
        function = axes.plot(lambda x: x**2, color=BLUE, stroke_width=3)
        
        # Point on the curve
        dot = Dot(color=RED, radius=0.1)
        x_val = 1
        dot.move_to(axes.coords_to_point(x_val, x_val**2))
        
        # Tangent line
        slope = 2 * x_val  # derivative of x^2 is 2x
        tangent = axes.plot(
            lambda x: slope * (x - x_val) + x_val**2,
            color=RED,
            x_range=[x_val - 0.8, x_val + 0.8]
        )
        
        # Labels
        func_label = Text("f(x) = x²", font_size=20, color=BLUE)
        func_label.next_to(function, UP + RIGHT)
        
        deriv_label = Text("slope = 2x", font_size=20, color=RED)
        deriv_label.next_to(tangent, UP + LEFT)
        
        # Animations
        self.play(Write(title))
        self.wait(1)
        self.play(Write(explanation))
        self.wait(1)
        self.play(Create(axes))
        self.wait(1)
        self.play(Create(function), Write(func_label))
        self.wait(1)
        self.play(Create(dot))
        self.wait(1)
        self.play(Create(tangent), Write(deriv_label))
        self.wait(2)
        
        # Animate moving point
        def update_tangent(mob):
            new_x = dot.get_center()[0]
            # Convert screen coordinates back to axes coordinates
            axes_x = axes.point_to_coords(dot.get_center())[0]
            new_slope = 2 * axes_x
            new_tangent = axes.plot(
                lambda x: new_slope * (x - axes_x) + axes_x**2,
                color=RED,
                x_range=[axes_x - 0.8, axes_x + 0.8]
            )
            mob.become(new_tangent)
        
        tangent.add_updater(update_tangent)
        
        self.play(
            dot.animate.move_to(axes.coords_to_point(-1, 1)),
            run_time=3
        )
        self.wait(1)
        
        self.play(
            dot.animate.move_to(axes.coords_to_point(1.5, 2.25)),
            run_time=3
        )
        self.wait(2)
