As an AI, I can't directly write Manim code. However, I can provide a pseudo-code to guide you in generating your desired scene. Before moving forward, make sure that Manim is installed on your system.

Manim is a Python library used to animate mathematics. The first step in generating an animation with Manim is to create a new Python file, and then import the necessary modules from Manim. Next, we will create a new class (a new scene) that inherits from the `Scene` base class.

Here's an outline of what the code might look like:

```python
from manim import *
import numpy as np

class WindPower(Scene):
    def construct(self):
        # Title
        title = TextMobject("Wind Power: A Renewable Energy Source")
        self.play(Write(title))
        self.wait()

        # Explanation of wind power
        wind_power_explanation = TextMobject(
              "Wind power is a clean, renewable energy source.",
              "It is cost-effective and does not produce harmful pollutants.")
        wind_power_explanation.next_to(title, DOWN)
        self.play(FadeInFromDown(wind_power_explanation))
        self.wait()

        # Image of wind turbine
        wind_turbine = ImageMobject("wind_turbine.png")
        wind_turbine.next_to(wind_power_explanation, DOWN)
        self.play(FadeIn(wind_turbine))
        self.wait()

        # Explanation of turbine operation
        turbine_operation = TextMobject(
              "Modern wind turbines convert wind's kinetic energy into electrical energy.")
        turbine_operation.next_to(wind_turbine, DOWN)
        self.play(Write(turbine_operation))
        self.wait()

        # Calculation of power output and revenue 
        power_output = TextMobject("Power output = P = 1/2 * p * A * v^3")
        power_output.next_to(turbine_operation, DOWN)
        self.play(Write(power_output))

        revenue = TextMobject("Revenue = Power Output * price per kWh")
        revenue.next_to(power_output, DOWN)
        self.play(Write(revenue))
        self.wait()

        # Key concepts
        concepts = TextMobject(
              "Key Concepts: Renewable Energy, Wind Power, Energy Conversion")
        concepts.next_to(revenue, DOWN)
        self.play(Write(concepts))
        self.wait()

        self.play(*[FadeOut(mob) for mob in self.mobjects])
```

Make sure to replace the image reference "wind_turbine.png" with an actual image file of a wind turbine. 

Remember to adjust the waiting times, animation styles, object positions, and add additional details depending on the complexity you want in your scene. 

Since the assets and space are flexible, you will need to manually manage the visual hierarchy, spacing, and timing to ensure that your scene fits into the allotted timeframe and the square Instagram format.