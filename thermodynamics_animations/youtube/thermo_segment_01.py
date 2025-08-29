```python
from manim import *

class EnergyPollutionScene(Scene):
    def construct(self):
        title = Title("Energy Conversion and Pollution")

        # Descriptive Text
        conversion_text = Text("Energy conversion processes can often lead to the production of pollutants.")
        pollutants_text = Text("Primary pollutants such as carbon monoxide, carbon dioxide, and nitrogen oxides are all byproducts of energy conversion.")

        # Key Concepts Text
        keywords = BulletedList(
            "Energy conversion",
            "Environmental pollution",
            "Primary pollutants",
            dot_scale=0.7
        )
        keywords.set_color_by_gradient(RED, ORANGE, YELLOW)

        # Positioning
        conversion_text.next_to(title, DOWN * 3)
        pollutants_text.next_to(conversion_text, DOWN * 3)
        keywords.to_edge(DL)

        # Adding to Scene
        self.play(Write(title))
        self.wait(1)

        self.play(Write(conversion_text))
        self.wait(2)

        self.play(Write(pollutants_text))
        self.wait(2)

        self.play(FadeInFrom(keywords, direction=UP))
        self.wait(2)

        # Indicating Primary pollutants
        self.play(
            Indicate(keywords[2], scale_factor=1.2, color=YELLOW),
        )
        self.wait(1)

        # Adding highlight to primary pollutants
        Motivate(pollutants_text[0][40:104])
        self.wait(2)

        # Scene end by fading out all elements
        self.play(
            FadeOut(title),
            FadeOut(conversion_text),
            FadeOut(pollutants_text),
            FadeOut(keywords),
        )
``` 

This Manim script starts with a title, "Energy Conversion and Pollution," written on the scene. Then there is a short pause (of 1 second) to allow the viewer to fully read the title.

Next, the script writes two descriptive texts one by one. The first text describes the general concept of how energy conversion can lead to pollution. The second text goes into specifics about what kinds of primary pollutants are produced from energy conversion. Each text is followed by a pause (of 2 seconds each) for the viewer to fully read and understand the text.

Then, the script introduces a bulleted list of key concepts that will be covered in the scene with color gradient. The list is then faded in from above.

Lastly, the script indicates the term "Primary Pollutants" and highlights a section of the second text which mentions the primary pollutants.

Finally, the scene ends by fading out all elements.