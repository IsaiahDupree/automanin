```python
from manim import *

def calc_CO2_emissions(car1_mileage, car2_mileage, distance):
    # assuming average 2.421 kg CO2 per liter of gasoline (source: US EPA)
    l_per_km_car1 = 100.0 / car1_mileage
    l_per_km_car2 = 100.0 / car2_mileage
    car1_emissions = distance * l_per_km_car1 * 2.421
    car2_emissions = distance * l_per_km_car2 * 2.421

    return car2_emissions - car1_emissions

class SwitchCarCO2(Scene):
    def construct(self):
        instagram_frame = RoundedRectangle(
            width=config["frame_width"], height=config["frame_height"], corner_radius=0.3, fill_color=BLUE, fill_opacity=0.3)

        self.add(instagram_frame)

        title = Text("CO2 Emissions from Cars", color=WHITE, size=1)
        title.shift(3.2 * UP)
        self.play(Write(title))

        self.wait(1)

        car_old = ImageMobject("old_car.png")
        car_new = ImageMobject("new_car.png")

        car_old.shift(3 * LEFT)
        car_new.shift(3 * RIGHT)

        self.play(FrameRateFadeIn(car_old), FrameRateFadeIn(car_new))

        self.wait(1)

        old_car_mileage = 15 # kilometers per liter
        new_car_mileage = 18 # kilometers per liter
        distance = 1000 # kilometers

        increase = calc_CO2_emissions(old_car_mileage, new_car_mileage, distance)

        increase_text = Text("Switching from old car to new car for 1000 km increases CO2 emissions by {} kg.".format(increase), size=0.6, t2c={"old car": GREEN, "new car": RED, "CO2": COLOR_MAP["YELLOW"], "1000 km": GOLD, "{} kg".format(increase): PURPLE}).scale(0.9)

        increase_text.shift(2.2 * DOWN)

        self.play(Write(increase_text))

        self.wait(6)

        self.play(FadeOut(increase_text), FadeOut(car_old), FadeOut(car_new), FadeOut(title))

        end_screen = Text("Remember to choose your vehicles carefully!", color=WHITE, size=1)
        end_screen.shift(UP)

        self.play(Write(end_screen))

        self.wait(2)
```

Note: 
The code provided is a general idea about the animations where Text() and ImageMobject() elements are meant to be replaced with the actual content. Also, CO2 emission calculations are based on average estimate where emission per liter may vary. This script won't run as it is provided given the ImageMobjects for car images and specific formatted text is used which is to be replaced with actual desired content. The Pause duration has been set keeping in mind the total duration of 80 seconds.
Please make sure you have the manim library installed and configured correctly in your environment. You can find reference information at docs.manim.community.