Here is a starting point for the Manim code. You can build upon it to add more complexity and details if required.

```python
from manim import *

class PowerCalculation(Scene):
    def construct(self):
        
        # Create the title
        title = Text("Calculating Power in Hydraulic Turbines", color=PURPLE)
        title.scale(0.75)
        title.to_edge(UP)

        # Create the equations
        energy_eqn = MathTex("E = m \cdot g \cdot h")
        power_eqn = MathTex("P = \\frac{E}{t}")
        final_eqn = MathTex("P = \\frac{m \cdot g \cdot h}{t}")

        equations = VGroup(energy_eqn, power_eqn, final_eqn)
        equations.arrange(DOWN, buff=LARGE_BUFF)
        equations.next_to(title, DOWN, LARGE_BUFF)
        
        # Setting variables in the energy equation
        energy_eqn_variables = MathTex("E = mass \cdot gravity \cdot height")
        energy_eqn_variables.next_to(energy_eqn, DOWN, LARGE_BUFF)
        
        # Setting variables in the power equation
        power_eqn_variables = MathTex("P = Energy/Time")
        power_eqn_variables.next_to(power_eqn, DOWN, LARGE_BUFF)
        
        # Play animations
        self.play(Write(title))
        self.wait(1)
        self.play(Write(energy_eqn))
        self.wait(1)
        self.play(Write(energy_eqn_variables))
        self.wait(1)
        self.play(Write(power_eqn))
        self.wait(1)
        self.play(Write(power_eqn_variables))
        self.wait(1)
        self.play(Transform(VGroup(energy_eqn, power_eqn), final_eqn))
        self.wait(2)
```

In this animation, the `energy_eqn` and `power_eqn` are first introduced. They are then explained with `energy_eqn_variables` and `power_eqn_variables` respectively. In the end, the two equations are transformed into combined `final_eqn`.