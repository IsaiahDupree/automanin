```python
from manim import *

class PythagoreanTheorem(Scene):
    def construct(self):
        # Creating the triangle
        triangle = Polygon(
            LEFT, RIGHT, RIGHT + UP,
            stroke_width=8,
            stroke_color=WHITE,
            fill_color=BLUE,
            fill_opacity=0.5
        )

        # Creating squares on each side of the triangle
        square1 = Square(side_length=2, fill_color=YELLOW, fill_opacity=0.5)
        square2 = Square(side_length=1, fill_color=YELLOW, fill_opacity=0.5)
        square3 = Square(side_length=np.sqrt(5), fill_color=YELLOW, fill_opacity=0.5)

        # Positioning squares on each side of the triangle
        square1.next_to(triangle, RIGHT, buff=0)
        square2.next_to(triangle, LEFT, buff=0)
        square3.rotate(45 * DEGREES).next_to(triangle, UP, buff=0)

        # Creating labels for sides
        labels = [
            Tex("a").next_to(square2, LEFT),
            Tex("b").next_to(square1, DOWN),
            Tex("c").next_to(square3, UP)
        ]

        # Display the triangle
        self.play(ShowCreation(triangle))
        self.wait()

        # Display squares with labels one by one
        for square, label in zip([square1, square2, square3], labels):
            self.play(ShowCreation(square), Write(label))
            self.wait()

        # Display the Pythagorean theorem text
        theorem_text = Tex("a^2 + b^2 = c^2").scale(1.5).to_edge(DOWN)
        self.play(Write(theorem_text))
        self.wait(2)
```