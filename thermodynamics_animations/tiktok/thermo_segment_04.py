```python
from manim import *

class EnergyEmissions(Scene):
    def construct(self):
        # Import needed modules
        self.camera.background_color = "#ece6e2"
        eco_friendly_text1 = Text("A household's energy consumption").set_color(GREEN).scale(0.7)
        eco_friendly_text2 = Text("contributes to carbon and NOx emissions.").set_color(GREEN).scale(0.7)
        self.play(Write(eco_friendly_text1))
        self.wait(1)
        self.play(Transform(eco_friendly_text1, eco_friendly_text2))
        self.wait(1)

        # Show a house
        house = ImageMobject("./house.png").scale(0.5)
        house.next_to(eco_friendly_text1, DOWN, buff=1)
        car1 = ImageMobject("./car.png").scale(0.1)
        car2 = ImageMobject("./car.png").scale(0.1)
        car1.next_to(house, LEFT, align=True)
        car2.next_to(house, RIGHT, align=True)
        self.play(FadeIn(house), FadeIn(car1), FadeIn(car2))
        self.wait(1)

        # Show emissions
        carbon = Text("Carbon emissions").set_color(BLUE).scale(0.5)
        nox = Text("NOx emissions").set_color(RED).scale(0.5)
        carbon.next_to(house, UP, buff=1)
        nox.next_to(house, DOWN, buff=1)
        self.play(Write(carbon), Write(nox))
        self.wait(1)

        # Calculate emissions
        calculate_text = Text("Calculate the total emissions of a typical two-car household").scale(0.7)
        calculate_text.to_edge(UP)
        self.play(ReplacementTransform(eco_friendly_text1, calculate_text))
        self.wait(2)

        # Clean up
        self.play(*[FadeOut(mob) for mob in self.mobjects])
        self.wait(1)
```
This Manim code generates an animation about the connection between household energy use and emissions of CO2 and NOx. Specifically, it begins by stating that household energy use contributes to these emissions, shows a house and two cars to represent a "typical" household, and then states that it will calculate the total emissions of such a household. This code creates an engaging and informational animation about energy consumption and its consequences.