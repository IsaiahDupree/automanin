Here's a simple animation displaying the two equations described above and their respective examples with Python code using Manim's syntax.

Please note: This code is for Manim's 3b1 version.

```python
from manim import *

class HeatingEfficiency(Scene):
    def construct(self):
        # Title of the animation
        title = TextMobject("Efficiency Considerations in Home Heating Systems")
        title.scale(0.8)
        title.to_edge(UP)
        self.play(Write(title))

        # The first key concept: Efficiency
        efficiency_formula = TexMobject(r"\text{Efficiency} = \frac{\text{Useful output}}{\text{Total input}}")
        efficiency_example = TexMobject(r"\text{Example:} \quad 0.85 = \frac{8500 \, \text{BTU}}{10,000 \, \text{BTU}}")

        # Positioning
        efficiency_formula.shift(2 * UP)
        efficiency_example.next_to(efficiency_formula, DOWN)

        self.play(Write(efficiency_formula))
        self.wait()
        self.play(Write(efficiency_example))
        self.wait()

        # The second key concept: cost
        cost_formula = TexMobject(r"\text{Cost} = \text{Energy usage} \times \text{Price per unit}")
        cost_example = TexMobject(r"\text{Example:} \quad \$150 = 1000\, \text{kWh} \times \$0.15")

        # Positioning
        cost_formula.shift(2 * DOWN)
        cost_example.next_to(cost_formula, DOWN)
        
        self.play(Transform(efficiency_formula, cost_formula))
        self.wait()
        self.play(Transform(efficiency_example, cost_example))
        self.wait()

        self.play(FadeOut(efficiency_formula), FadeOut(efficiency_example))
        self.wait()

        self.play(FadeOut(title))
        self.wait()
```

You can subclass Manim's Scene and construct methods according to your needs. Here, each animation/stage has been brought forward using a combination of methods from the manim library (like `play`, `wait`, etc.). Also, positioning of the objects is adjusted using the `shift` and `to_edge` manim's methods.

Please adjust the scale, duration, and other settings according to your needs.

This example is a simple one and doesn't go in depth about the specific functionality, calculations, and considerations for different heating systems which would be complex and beyond the scope of a single animation. This is just an illustrative demonstration of how Manim can be used to visualise such concepts. 

In a full lecture or sequence, these would be several different scenes and animations covering a detailed description about individual heating systems, their efficiencies and costs. 

Considerations for a more advanced animation could include animating cost and efficiency comparisons between different types of home heating systems, showing how heat is generated and transferred in each type, and how external factors can impact the functionality and efficiency of these systems. This would, however, be much more complex and might require additional tools or modules. 

Remember, you should have LaTeX installed in your system for this to work as many elements in the Manim library use LaTeX for displaying text.