import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from manim import *
from core.layout_manager import LayoutManager, LayoutZone, create_safe_title

class FixedPureSubstance(Scene):
    def construct(self):
        # Initialize layout manager
        layout = LayoutManager()
        
        # Title - positioned safely at top
        title = create_safe_title("Pure Substances", layout)
        self.play(Write(title))
        self.wait(1)

        # Definition positioned in main content zone
        definition = Text(
            "A pure substance has the same\nchemical composition throughout",
            font_size=22
        )
        def_pos = layout.get_safe_position(LayoutZone.MAIN_CONTENT, offset=np.array([0, 1.5, 0]))
        definition.move_to(def_pos)
        
        self.play(Write(definition))
        self.wait(2)

        # Examples positioned in left column
        examples_title = Text("Examples:", font_size=24, color=BLUE)
        examples = VGroup(
            Text("• Water (H₂O)", font_size=20),
            Text("• Oxygen (O₂)", font_size=20),
            Text("• Steam", font_size=20),
            Text("• Ice", font_size=20)
        )
        
        # Position examples in left side of main content
        examples_group = VGroup(examples_title, examples)
        examples_group.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        examples_pos = layout.get_safe_position(LayoutZone.MAIN_CONTENT, offset=np.array([-3, 0, 0]))
        examples_group.move_to(examples_pos)

        self.play(Write(examples_title))
        self.play(Write(examples))
        self.wait(2)

        # Clear definition to make room for molecule
        self.play(FadeOut(definition))
        
        # Water molecule positioned in right side of main content
        molecule_title = Text("Water Molecule", font_size=22, color=BLUE)
        mol_title_pos = layout.get_safe_position(LayoutZone.MAIN_CONTENT, offset=np.array([3, 1.5, 0]))
        molecule_title.move_to(mol_title_pos)
        
        # H2O molecule components
        oxygen = Circle(radius=0.2, color=RED, fill_opacity=0.8)
        hydrogen1 = Circle(radius=0.12, color=WHITE, fill_opacity=0.8)
        hydrogen2 = Circle(radius=0.12, color=WHITE, fill_opacity=0.8)
        
        # Position molecule in right column
        mol_pos = layout.get_safe_position(LayoutZone.MAIN_CONTENT, offset=np.array([3, 0.5, 0]))
        oxygen.move_to(mol_pos)
        hydrogen1.move_to(mol_pos + np.array([-0.5, 0.2, 0]))
        hydrogen2.move_to(mol_pos + np.array([0.5, 0.2, 0]))
        
        # Bonds
        bond1 = Line(oxygen.get_center(), hydrogen1.get_center(), color=GRAY, stroke_width=3)
        bond2 = Line(oxygen.get_center(), hydrogen2.get_center(), color=GRAY, stroke_width=3)
        
        molecule = VGroup(oxygen, hydrogen1, hydrogen2, bond1, bond2)
        
        # Labels positioned to not overlap
        o_label = Text("O", font_size=14, color=RED).move_to(oxygen.get_center())
        h1_label = Text("H", font_size=10, color=WHITE).move_to(hydrogen1.get_center())
        h2_label = Text("H", font_size=10, color=WHITE).move_to(hydrogen2.get_center())
        
        labels = VGroup(o_label, h1_label, h2_label)

        self.play(Write(molecule_title))
        self.play(Create(molecule))
        self.play(Write(labels))
        self.wait(2)

        # Key concept positioned in equation zone
        key_concept = Text(
            "Same composition everywhere = Pure Substance",
            font_size=20, color=GREEN
        )
        concept_pos = layout.get_safe_position(LayoutZone.EQUATIONS)
        key_concept.move_to(concept_pos)
        
        self.play(Write(key_concept))
        self.wait(2)

        # Clear everything for phase demonstration
        self.play(FadeOut(VGroup(examples_group, molecule_title, molecule, labels, key_concept, title)))
        
        # Phase demonstration with proper spacing
        phases_title = Text("Same substance, different phases:", font_size=24)
        phases_pos = layout.get_safe_position(LayoutZone.TITLE)
        phases_title.move_to(phases_pos)
        
        # Ice (solid) - positioned in left third
        ice = VGroup(*[
            Circle(radius=0.08, color="#ADD8E6", fill_opacity=0.8).shift(
                0.25*i*RIGHT + 0.25*j*UP
            )
            for i in range(-2, 3) for j in range(-1, 2)
        ])
        ice_pos = layout.get_safe_position(LayoutZone.MAIN_CONTENT, offset=np.array([-4, 0.5, 0]))
        ice.move_to(ice_pos)
        ice_label = Text("Ice (Solid)", font_size=16)
        ice_label.move_to(ice_pos + np.array([0, -1, 0]))
        
        # Water (liquid) - positioned in center
        water_drops = VGroup(*[
            Circle(radius=0.06, color=BLUE, fill_opacity=0.6).shift(
                0.15*np.random.uniform(-1, 1)*RIGHT + 0.15*np.random.uniform(-1, 1)*UP
            )
            for _ in range(12)
        ])
        water_pos = layout.get_safe_position(LayoutZone.MAIN_CONTENT, offset=np.array([0, 0.5, 0]))
        water_drops.move_to(water_pos)
        water_label = Text("Water (Liquid)", font_size=16)
        water_label.move_to(water_pos + np.array([0, -1, 0]))
        
        # Steam (gas) - positioned in right third
        steam = VGroup(*[
            Circle(radius=0.04, color="#D3D3D3", fill_opacity=0.4).shift(
                0.8*np.random.uniform(-1, 1)*RIGHT + 0.8*np.random.uniform(-1, 1)*UP
            )
            for _ in range(10)
        ])
        steam_pos = layout.get_safe_position(LayoutZone.MAIN_CONTENT, offset=np.array([4, 0.5, 0]))
        steam.move_to(steam_pos)
        steam_label = Text("Steam (Gas)", font_size=16)
        steam_label.move_to(steam_pos + np.array([0, -1, 0]))
        
        # Animate phases with proper timing
        self.play(Write(phases_title))
        self.wait(0.5)
        self.play(Create(ice), Write(ice_label))
        self.wait(0.5)
        self.play(Create(water_drops), Write(water_label))
        self.wait(0.5)
        self.play(Create(steam), Write(steam_label))
        self.wait(2)
        
        # Final message in footer
        final_message = Text("All phases have identical H₂O composition", font_size=18, color=GREEN)
        footer_pos = layout.get_safe_position(LayoutZone.FOOTER)
        final_message.move_to(footer_pos)
        
        self.play(Write(final_message))
        self.wait(3)
