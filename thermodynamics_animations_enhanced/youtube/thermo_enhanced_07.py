from manim import *

class PureSubstance(Scene):
    def construct(self):
        # Title
        title = Title("Understanding Pure Substances", font_size=48)
        self.play(Write(title))
        self.wait(1)

        # Definition
        definition = Text(
            "A pure substance has a fixed chemical composition throughout",
            font_size=28
        ).shift(UP*1.5)
        
        self.play(Write(definition))
        self.wait(2)

        # Examples of pure substances
        examples_title = Text("Examples:", font_size=32, color=BLUE).shift(UP*0.5)
        examples = VGroup(
            Text("• Water (H₂O)", font_size=24),
            Text("• Oxygen (O₂)", font_size=24),
            Text("• Carbon Dioxide (CO₂)", font_size=24),
            Text("• Steam", font_size=24)
        ).arrange(DOWN, aligned_edge=LEFT).shift(DOWN*0.5)

        self.play(Write(examples_title))
        self.play(Write(examples))
        self.wait(2)

        # Molecular representation
        self.play(FadeOut(VGroup(definition, examples_title, examples)))
        
        # Water molecule visualization
        water_title = Text("Water Molecule (H₂O)", font_size=32).shift(UP*2.5)
        
        # H2O molecule
        oxygen = Circle(radius=0.3, color=RED, fill_opacity=0.8)
        hydrogen1 = Circle(radius=0.2, color=WHITE, fill_opacity=0.8).shift(LEFT*0.8 + UP*0.3)
        hydrogen2 = Circle(radius=0.2, color=WHITE, fill_opacity=0.8).shift(RIGHT*0.8 + UP*0.3)
        
        # Bonds
        bond1 = Line(oxygen.get_center(), hydrogen1.get_center(), color=GRAY, stroke_width=4)
        bond2 = Line(oxygen.get_center(), hydrogen2.get_center(), color=GRAY, stroke_width=4)
        
        water_molecule = VGroup(oxygen, hydrogen1, hydrogen2, bond1, bond2)
        
        # Labels
        o_label = Text("O", font_size=20, color=RED).move_to(oxygen.get_center())
        h1_label = Text("H", font_size=16, color=WHITE).move_to(hydrogen1.get_center())
        h2_label = Text("H", font_size=16, color=WHITE).move_to(hydrogen2.get_center())
        
        molecule_labels = VGroup(o_label, h1_label, h2_label)

        self.play(Write(water_title))
        self.play(Create(water_molecule))
        self.play(Write(molecule_labels))
        self.wait(2)

        # Key property text
        property_text = Text(
            "Same composition everywhere = Pure Substance",
            font_size=24, color=GREEN
        ).shift(DOWN*2)
        
        self.play(Write(property_text))
        self.wait(3)