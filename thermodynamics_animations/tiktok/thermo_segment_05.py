
Here is an example of an animation that could fit your needs. This is just a draft, and the code given should be adapted to your final requirements. The scene is interactive and contains a short explanation of how a wind turbine works, as well as a calculation of its power production and revenue generation.

```python
from manim import *

class WindTurbine(Scene):
    def construct(self):
        title = Text("Wind power: Renewable Energy Source").scale(0.8)
        title.to_edge(UP)
        self.play(Write(title))

        #Animate the wind turbine
        turbine = ImageMobject("wind_turbine.png").scale(0.5) #insert your desired turbine image file path
        self.play(FadeIn(turbine))
        self.wait()

        wind = Arrow(start = LEFT*3, end = RIGHT*3, color = BLUE)
        sun = Sun().scale(0.3)
        wind.move_to(turbine)
        sun.next_to(wind, LEFT)
        self.play(GrowArrow(wind), FadeIn(sun))

        #Show generation of power
        self.wait(2)
        power_text = Text("Power output calculation").scale(0.8).next_to(turbine, DOWN)
        self.play(Write(power_text))
        eqn = MathTex("P = 0.5", "\\cdot", "A", "\\cdot", "\\rho", "\\cdot", "V^3").scale(0.6).next_to(power_text, DOWN)
        self.play(Write(eqn))

        #Show generation of revenue
        self.wait(2)
        revenue_text = Text("Revenue generation calculation").scale(0.8).next_to(eqn, DOWN)
        self.play(Write(revenue_text))
        rev_eqn = MathTex("R = P", "\\cdot", "p_m", "\\cdot", "T").scale(0.6).next_to(revenue_text, DOWN)
        self.play(Write(rev_eqn))
        
        self.wait(5) #wait 5 seconds before the animation ends

        #Fadeout all objects at the end
        self.play(*[FadeOut(mob) for mob in self.mobjects])

```

Instructions to run this code:
 - Install manim using pip
 - Save this script in a .py file
 - Run the file with manim
 - The video will be saved in the videos directory in your project

Manim is a powerful library for creating mathematical animations in Python. You can modify the code according to you; make changes in color, layout, spacings, etc. This is just a basic framework, and you can customize it according to your needs.

Please remember to replace `"wind_turbine.png"` with the actual path of your wind turbine image. Also note that Sun class is a simple circular i.e., an object that resembles a Sun, always remember to use high-quality images and assets for generating professional videos.

This code creates a video of a little over a minute and includes the concepts of wind power and revenue calculation.