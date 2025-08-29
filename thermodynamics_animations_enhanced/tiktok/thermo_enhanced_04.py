Due to limitations in the text-based interface, we can't directly write or test a custom Manim code here. However, what I can do is provide a mock-up code based on your description which you will need to test and adjust in your local environment. Please, notice that you need have Manim library installed and setup correctly for this to work.

Here is a simple mock-up script using Manim library:

```python
from manim import *

class IntermolecularBonds(Scene):
    def construct(self):
        title = Text("Molecular Factors in Phases", size=1)
        self.play(Write(title))
        self.wait(2)

        sub_title = Text("Intermolecular bonds are strongest in solids and weakest in gases", size=0.7)
        sub_title.shift(UP)
        self.play(FadeIn(sub_title, UP))
        self.wait(2)

        # Drawing a molecule structure
        description1 = Text("Molecular structure of solid phase:")
        molecule_solid = SVGMobject("path_to_solid_molecule_structure_file") 
        description1.next_to(molecule_solid, UP)
        self.play(Write(description1), FadeIn(molecule_solid, UP))
        self.wait(2)

        self.clear()

        description2 = Text("Molecular structure of gas phase:")
        molecule_gas = SVGMobject("path_to_gas_molecule_structure_file") 
        description2.next_to(molecule_gas, UP)
        self.play(Write(description2), FadeIn(molecule_gas, UP))
        self.wait(2)
```

Replace "path_to_solid_molecule_structure_file" and "path_to_gas_molecule_structure_file" with a path to .svg files representing molecular structures for solid and gas phases respectively.

Before testing, don't forget to modify it according to your specific needs.

Manim is a bit fickle and you might need to make adjustments for your specific case, such as font sizes, object positions, colours etc. You will also need to replace placeholders with actual SVG paths and possibly change some methods in the code, depending on your Manim version. Please, refer to Manim's official documentation and examples for more detailed guidance.

Also, always remember to test the Manim animations after modifying them in order to make sure they are working properly and rendering as expected.