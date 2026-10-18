from manim import *

class FlightMechanics(Scene):
    def construct(self):
        # Title
        title = Text("The Four Forces of Flight", font_size=48).to_edge(UP)
        
        # Create airplane shape (simple polygon)
        airplane = Polygon(
            [-1, 0, 0], [1, 0, 0], [0.5, 0.3, 0], [-0.5, 0.3, 0]
        ).set_fill(BLUE, opacity=0.7).set_stroke(WHITE, 2)
        
        # Position airplane in center with better spacing
        airplane.move_to(UP*0.3)
        
        # Force vectors and labels with proper spacing
        lift_vector = Arrow(airplane.get_center(), airplane.get_center() + 2*UP, color=GREEN, buff=0)
        thrust_vector = Arrow(airplane.get_center(), airplane.get_center() + 2*RIGHT, color=BLUE, buff=0) 
        drag_vector = Arrow(airplane.get_center(), airplane.get_center() + 1.5*LEFT, color=RED, buff=0)
        weight_vector = Arrow(airplane.get_center(), airplane.get_center() + 1.5*DOWN, color=YELLOW, buff=0)
        
        # Labels with better positioning
        lift_label = Text("LIFT", color=GREEN, font_size=20).next_to(lift_vector, UP, buff=0.2)
        thrust_label = Text("THRUST", color=BLUE, font_size=20).next_to(thrust_vector, RIGHT, buff=0.2)
        drag_label = Text("DRAG", color=RED, font_size=20).next_to(drag_vector, LEFT, buff=0.2)
        weight_label = Text("WEIGHT", color=YELLOW, font_size=20).next_to(weight_vector, DOWN, buff=0.2)
        
        # Group all force elements
        forces = VGroup(lift_vector, thrust_vector, drag_vector, weight_vector)
        labels = VGroup(lift_label, thrust_label, drag_label, weight_label)
        
        # Animation sequence
        self.play(Write(title))
        self.wait(1)
        
        self.play(Create(airplane))
        self.wait(1)
        
        # Show forces one by one
        self.play(GrowArrow(lift_vector), Write(lift_label))
        self.wait(0.5)
        self.play(GrowArrow(weight_vector), Write(weight_label))
        self.wait(0.5)
        self.play(GrowArrow(thrust_vector), Write(thrust_label))
        self.wait(0.5)
        self.play(GrowArrow(drag_vector), Write(drag_label))
        self.wait(2)
        
        # Flight phases
        phases = [
            ("TAKEOFF", {"lift": 2.5, "thrust": 3, "drag": 1.5, "weight": 1.5}),
            ("CRUISE", {"lift": 2, "thrust": 1.8, "drag": 1.8, "weight": 2}),
            ("LANDING", {"lift": 1.5, "thrust": 1, "drag": 2, "weight": 2})
        ]
        
        for phase_name, force_magnitudes in phases:
            phase_title = Text(f"{phase_name} Phase", font_size=28, color=ORANGE)
            phase_title.move_to(UP*2.8)
            
            # New force vectors with different magnitudes, positioned relative to airplane
            airplane_center = airplane.get_center()
            new_lift = Arrow(airplane_center, airplane_center + force_magnitudes["lift"]*UP, color=GREEN, buff=0)
            new_thrust = Arrow(airplane_center, airplane_center + force_magnitudes["thrust"]*RIGHT, color=BLUE, buff=0)
            new_drag = Arrow(airplane_center, airplane_center + force_magnitudes["drag"]*LEFT, color=RED, buff=0)
            new_weight = Arrow(airplane_center, airplane_center + force_magnitudes["weight"]*DOWN, color=YELLOW, buff=0)
            
            # Update labels to match new vector positions
            new_lift_label = Text("LIFT", color=GREEN, font_size=20).next_to(new_lift, UP, buff=0.2)
            new_thrust_label = Text("THRUST", color=BLUE, font_size=20).next_to(new_thrust, RIGHT, buff=0.2)
            new_drag_label = Text("DRAG", color=RED, font_size=20).next_to(new_drag, LEFT, buff=0.2)
            new_weight_label = Text("WEIGHT", color=YELLOW, font_size=20).next_to(new_weight, DOWN, buff=0.2)
            
            self.play(
                FadeIn(phase_title),
                Transform(lift_vector, new_lift),
                Transform(thrust_vector, new_thrust),
                Transform(drag_vector, new_drag),
                Transform(weight_vector, new_weight),
                Transform(lift_label, new_lift_label),
                Transform(thrust_label, new_thrust_label),
                Transform(drag_label, new_drag_label),
                Transform(weight_label, new_weight_label)
            )
            self.wait(2)
            self.play(FadeOut(phase_title))
            self.wait(1)
        
        self.wait(2)