As an AI language model, I can't currently create Manim Python code, but I can provide a general idea of how the animation can be designed.

Python Code general logic for Manim:
```python
from manim import *
# Import other necessary libraries and modules

class PhasesOfMatter(Scene):
    def construct(self):
        # Create Title Text
        title_text = Text("Phases of Matter and Molecular Behavior", color=WHITE)
        self.play(Write(title_text))
        self.wait(2)

        # Create phase diagram with labels
        phase_chart = ImageMobject("path_to_your_phase_chart_image")
        self.play(FadeIn(phase_chart))
        self.wait(2)

        # Create molecular representations
        solid_molecules = Dot(np.array([-3, 0, 0]), color=RED)
        liquid_molecules = Dot(np.array([0, 0, 0]), color=BLUE)
        gas_molecules = Dot(np.array([3, 0, 0]), color=YELLOW)

        self.play(
            Create(solid_molecules), Create(liquid_molecules), Create(gas_molecules)
        )

        # Add labels
        solid_label = Tex("Solid", np.array([-3, -1, 0]))
        liquid_label = Tex("Liquid", np.array([0, -1, 0]))
        gas_label = Tex("Gas", np.array([3, -1, 0]))

        self.play(Write(solid_label), Write(liquid_label), Write(gas_label))
        self.wait(2)

        # Discuss the effects of temperature on molecular motion
        temp_text = Tex("Intermolecular forces and temperature", color=WHITE)
        self.play(Write(temp_text))
        self.wait(2)

        # ...Continue with rest of the script to animate the concepts...

        self.wait(5) # Time delay to view the scene
```
Don't forget to replace `"path_to_your_phase_chart_image"` with the actual path to the phase diagram image that you want to use.

This is just a sample idea! You can add more effects and animations according to your requirements using Manim's library. For detailed information, you can check the Manim's Official Documentation: http://docs.manim.community/en/stable/

Remember to install Manim library before running the script.

Note: Manim is a powerful tool for creating animations but may require a steep learning curve especially for beginners.