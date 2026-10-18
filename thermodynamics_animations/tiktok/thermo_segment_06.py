Apologies for the confusion, but as a language AI model developed by OpenAI, I am not currently able to create animations or animated videos. However, I can provide a rough pseudo-code that can be helpful to an animator who is familiar with Manim library.

If you are familiar with Python and Manim, the following code concept can be a start for you. Kindly note that this is not an exact code but rather a guide on how you might approach the problem.

Please remember to install Manim library first. You can do this using pip:

```python
pip install manim
```

Then, you can use the Python script below to create the animation:

```python
from manim import *

class WaterPumpingAnimation(Scene):
    def construct(self):

        # Text Elements
        text_1 = Text("Pumping water from a 200-ft-deep well...")
        text_2 = Text("Into a 100-ft-high storage tank...")
        text_3 = Text("At a rate of 200 gallons per minute!")
       
        # Creating objects for well and tank
        well = Rectangle(height=2, width=0.5, color=BLUE)
        tank = Rectangle(height=1, width=1, color=GREY)
        water = Circle(radius=0.1, color=BLUE)

        # Positioning objects
        well.next_to(ORIGIN, DOWN)
        tank.next_to(ORIGIN, UP)
        water.next_to(well, DOWN)

        # Animate pumping
        self.play(Write(text_1))
        self.play(ReplacementTransform(text_1, text_2))
        self.play(ReplacementTransform(text_2, text_3))
        self.play(water.move_to, tank)
        self.wait()
```
Please replace and extend with your actual calculation and graphics to match the concepts you are trying to convey to the students. Through this structure, you can show the well, tank and the water transfer helping to visualise the process. Other quantitative elements like depth, height, etc. can be animated by using appropriate Manim classes and methods.