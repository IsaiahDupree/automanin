from manim import *

class SimplePureSubstance(Scene):
    def construct(self):
        # Title
        title = Text("Pure Substances", font_size=36)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(1)

        # Definition
        definition = Text(
            "A pure substance has the same\nchemical composition throughout",
            font_size=24
        )
        definition.shift(UP*1)
        
        self.play(Write(definition))
        self.wait(2)

        # Examples
        examples_title = Text("Examples:", font_size=28, color=BLUE)
        examples_title.shift(UP*0.2)
        
        examples = VGroup(
            Text("• Water (H₂O)", font_size=22),
            Text("• Oxygen (O₂)", font_size=22),
            Text("• Steam", font_size=22),
            Text("• Ice", font_size=22)
        ).arrange(DOWN, aligned_edge=LEFT)
        examples.shift(DOWN*0.8)

        self.play(Write(examples_title))
        self.play(Write(examples))
        self.wait(2)

        # Clear and show molecular view
        self.play(FadeOut(VGroup(definition, examples_title, examples)))
        
        # Water molecule representation
        molecule_title = Text("Water Molecule", font_size=28, color=BLUE)
        molecule_title.shift(UP*2)
        
        # Simple H2O representation
        oxygen = Circle(radius=0.25, color=RED, fill_opacity=0.8)
        hydrogen1 = Circle(radius=0.15, color=WHITE, fill_opacity=0.8)
        hydrogen1.shift(LEFT*0.6 + UP*0.2)
        hydrogen2 = Circle(radius=0.15, color=WHITE, fill_opacity=0.8)
        hydrogen2.shift(RIGHT*0.6 + UP*0.2)
        
        # Bonds
        bond1 = Line(oxygen.get_center(), hydrogen1.get_center(), color=GRAY, stroke_width=3)
        bond2 = Line(oxygen.get_center(), hydrogen2.get_center(), color=GRAY, stroke_width=3)
        
        molecule = VGroup(oxygen, hydrogen1, hydrogen2, bond1, bond2)
        
        # Labels
        o_label = Text("O", font_size=16, color=RED)
        o_label.move_to(oxygen.get_center())
        h1_label = Text("H", font_size=12, color=WHITE)
        h1_label.move_to(hydrogen1.get_center())
        h2_label = Text("H", font_size=12, color=WHITE)
        h2_label.move_to(hydrogen2.get_center())
        
        labels = VGroup(o_label, h1_label, h2_label)

        self.play(Write(molecule_title))
        self.play(Create(molecule))
        self.play(Write(labels))
        self.wait(2)

        # Key concept
        key_concept = Text(
            "Same composition everywhere\n= Pure Substance",
            font_size=22, color=GREEN
        )
        key_concept.shift(DOWN*2)
        
        self.play(Write(key_concept))
        self.wait(3)

        # Phase demonstration
        self.play(FadeOut(VGroup(molecule, labels, key_concept)))
        
        phases_title = Text("Same substance, different phases:", font_size=24)
        phases_title.shift(UP*2)
        
        # Ice (solid)
        ice = VGroup(*[
            Circle(radius=0.1, color="#ADD8E6", fill_opacity=0.8).shift(
                0.3*i*RIGHT + 0.3*j*UP
            )
            for i in range(-2, 3) for j in range(-1, 2)
        ])
        ice.shift(LEFT*3)
        ice_label = Text("Ice (Solid)", font_size=16)
        ice_label.next_to(ice, DOWN)
        
        # Water (liquid)
        water_drops = VGroup(*[
            Circle(radius=0.08, color=BLUE, fill_opacity=0.6).shift(
                0.2*np.random.uniform(-1, 1)*RIGHT + 0.2*np.random.uniform(-1, 1)*UP
            )
            for _ in range(15)
        ])
        water_label = Text("Water (Liquid)", font_size=16)
        water_label.next_to(water_drops, DOWN)
        
        # Steam (gas)
        steam = VGroup(*[
            Circle(radius=0.06, color="#D3D3D3", fill_opacity=0.4).shift(
                np.random.uniform(-1, 1)*RIGHT + np.random.uniform(-1, 1)*UP
            )
            for _ in range(12)
        ])
        steam.shift(RIGHT*3)
        steam_label = Text("Steam (Gas)", font_size=16)
        steam_label.next_to(steam, DOWN)
        
        self.play(Write(phases_title))
        self.play(Create(ice), Write(ice_label))
        self.wait(1)
        self.play(Create(water_drops), Write(water_label))
        self.wait(1)
        self.play(Create(steam), Write(steam_label))
        self.wait(3)
