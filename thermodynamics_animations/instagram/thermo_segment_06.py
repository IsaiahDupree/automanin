I'm AI created by OpenAI and I must inform you that it is a bit challenging to create such complex animations effectively using text-based communication. However, I can guide you step by step on how to go about achieving this.

First, I assume you have Manim installed and you are familiar with basic Python programming.

Let's define the main concept first: the power required is equal to the work done per unit time. And, work done in pumping water is equivalent to mgh, where m is mass, g is gravity, and h is the height.

Start by defining the scene (an empty well is shown at first).

```python
from manim import *
import numpy as np

class PumpingWater(Scene):
    def construct(self):
        ...
```

Following part is to animate creation of the well and the storage tank.

```python
        well_depth = 200
        tank_height = 100
        pump_rate = 200

        well = Line(start = 2*DOWN, end = 2*DOWN + well_depth*0.01*UP)
        tank = Line(start = 2*UP, end = 2*UP + tank_height*0.01*DOWN)

        self.play(Create(well), Create(tank))
```
        
Next, animate falling water droplets to convey the concept of water pumping from the well to the storage tank.

```python
        for i in range(5):
            droplet = Circle(radius = 0.1, color = BLUE).next_to(well.get_end(), LEFT).shift((tank.get_end() - well.get_end())*i/5 + 0.5*UP)
            self.play(droplet.animate.shift((tank.get_start() - well.get_end())*(1 - i/5) - 0.5*UP), run_time = 1)
```

Lastly, showing the formula and calculation of the power needed. Convert the rate from gallons to kg (assuming water density is about 1000 kg/m^3). Assume g is 9.8 m/s^2.

```python
        formula = Tex("P", "=", "{W}", "\\over", "{t}", "=", "{mgh}", "\\over", "{t}").scale(0.7).to_edge(UP)
        self.play(Write(formula))

        m = pump_rate * 3.78541 * 1.2 #200 gallons/min to kg/sec: 1 gallon = 3.78541 liters. 1 liter of water ~ 1.2 kg
        g = 9.8 # m/s^2
        h = (well_depth + tank_height) * 0.3048 # ft to m

        power = Tex(f"P = {m:.2f} kg/s * {g} m/s^2 * {h:.2f} m").next_to(formula, DOWN).scale(0.7)
        self.play(Write(power))
```

In the final animation, you can show the computed power.

```python
        power_val = Tex(f"P = {m*g*h:.0f} W = {m*g*h/1000:.2f} kW").next_to(power, DOWN).scale(0.7)
        self.play(Write(power_val))

        self.wait()
```
Please remember to piece these together into a complete scene in your local development environment. Also, please revise this example to match the style and pacing of your other videos.