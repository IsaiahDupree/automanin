```python
from manim import *

class PollutionExample(Scene):
    def construct(self):
        self.wait(1)
        
        # Title
        title = Text("Household Emissions", color=BLUE).scale(1.2)
        self.play(Write(title))
        self.wait(1)
        
        # Car illustration
        car = SVGMobject("car-icon.svg").scale(0.5)
        car.to_corner(DL)
        self.play(FadeIn(car))
        self.wait(1)

        # Two cars text
        two_cars = Text("2 Cars").next_to(car, RIGHT)
        self.play(Write(two_cars))
        self.wait(1)
        
        # Equals sign
        equals = Text("=").next_to(two_cars, RIGHT)
        self.play(Write(equals))
        self.wait(1)

        # Emissions illustration
        emissions = SVGMobject("emissions-icon.svg").scale(0.5)        
        emissions.next_to(equals, RIGHT)
        self.play(FadeIn(emissions))
        self.wait(1)
        
        # Carbon and NOx text 
        carbon_NOx = Text("CO2 & NOx emissions").scale(0.8).next_to(emissions, RIGHT) 
        self.play(Write(carbon_NOx))
        self.wait(2)
        
        # Clear the scene
        self.play(FadeOut(car), FadeOut(two_cars), FadeOut(equals), FadeOut(emissions), 
                  FadeOut(carbon_NOx))
        self.wait(1)
        
        # Equation text
        equation = MathTex(
            "2 \\times (Emissions \\ per \\ Car) ",
            "=",
            "Total \\ Household \\ Emissions",
        ).scale(0.8)
        equation[0].set_color(YELLOW)
        equation[2].set_color(GREEN)
        self.play(Write(equation))
        self.wait(2)
        
        # Summary text
        summary = Text("Awareness of your household's energy consumption can help reduce harmful emissions!", 
                       color=RED).scale(0.8)
        summary.to_edge(DOWN)
        self.play(Write(summary))
        self.wait(2)
``` 
        
Note: This code assumes that there are SVG objects "car-icon.svg" and "emissions-icon.svg" in the same directory as the script.
Also, as Manim does not support the Instagram 1:1 (1080x1080) format natively, you would need to render it in the 16:9 format and then manually adjust it to the 1:1 format using a video editing tool.