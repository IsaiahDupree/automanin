from manim import *

class WifiDataTransfer(Scene):
    def construct(self):
        # Title
        title = Text("WiFi Data Transfer", font_size=48, color=BLUE).to_edge(UP)
        
        # Create devices using simple shapes
        laptop = VGroup(
            Rectangle(width=2, height=1.2, color=GRAY, fill_opacity=0.8),
            Rectangle(width=1.8, height=0.8, color=BLACK, fill_opacity=1).shift(UP*0.1)
        )
        
        router = VGroup(
            Rectangle(width=1, height=0.6, color=WHITE, fill_opacity=0.9),
            Line(ORIGIN, UP*0.5, color=BLACK).shift(UP*0.3),
            Line(ORIGIN, UP*0.4, color=BLACK).shift(LEFT*0.2 + UP*0.3),
            Line(ORIGIN, UP*0.4, color=BLACK).shift(RIGHT*0.2 + UP*0.3)
        )
        
        smartphone = VGroup(
            Rectangle(width=0.6, height=1.2, color=BLACK, fill_opacity=0.9),
            Rectangle(width=0.5, height=1, color=BLUE, fill_opacity=0.3).shift(UP*0.05)
        )
        
        # Position devices with better spacing
        laptop.move_to(LEFT*4 + UP*0.5)
        router.move_to(ORIGIN + UP*0.5)
        smartphone.move_to(RIGHT*4 + UP*0.5)
        
        # Device labels with proper spacing
        laptop_label = Text("Laptop", font_size=20).next_to(laptop, DOWN, buff=0.3)
        router_label = Text("WiFi Router", font_size=20).next_to(router, DOWN, buff=0.3)
        phone_label = Text("Smartphone", font_size=20).next_to(smartphone, DOWN, buff=0.3)
        
        # Show title and devices
        self.play(Write(title))
        self.wait(1)
        
        self.play(
            FadeIn(laptop), FadeIn(router), FadeIn(smartphone),
            Write(laptop_label), Write(router_label), Write(phone_label)
        )
        self.wait(1)
        
        # Show electromagnetic waves
        wave_title = Text("Electromagnetic Waves", font_size=28, color=YELLOW)
        wave_title.move_to(UP*2.5)
        self.play(Write(wave_title))
        
        # Create expanding wave circles
        for i in range(3):
            wave = Circle(radius=0.5 + i*0.8, color=YELLOW, stroke_width=3-i)
            wave.move_to(router.get_center())
            self.play(Create(wave), run_time=0.8)
            self.play(wave.animate.scale(3).set_opacity(0), run_time=1.2)
        
        self.play(FadeOut(wave_title))
        
        # Data packet transmission
        packet_title = Text("Data Packet Transmission", font_size=28, color=GREEN)
        packet_title.move_to(UP*2.5)
        self.play(Write(packet_title))
        
        # Create data packets
        packet1 = Square(0.3, color=GREEN, fill_opacity=0.8)
        packet2 = Square(0.3, color=GREEN, fill_opacity=0.8)
        packet3 = Square(0.3, color=GREEN, fill_opacity=0.8)
        
        packet_label = Text("Data Packet", font_size=16, color=GREEN)
        
        # Laptop to Router
        packet1.move_to(laptop.get_center())
        packet_label.next_to(packet1, UP, buff=0.1)
        
        self.play(FadeIn(packet1), Write(packet_label))
        self.play(
            packet1.animate.move_to(router.get_center()),
            packet_label.animate.next_to(router.get_center(), UP, buff=0.5),
            run_time=1.5
        )
        self.wait(0.5)
        
        # Router processing
        processing = Text("Processing...", font_size=16, color=ORANGE)
        processing.move_to(router.get_center() + UP*1.2)
        self.play(Write(processing))
        self.play(packet1.animate.set_color(ORANGE), run_time=0.5)
        self.play(packet1.animate.set_color(GREEN), run_time=0.5)
        self.play(FadeOut(processing))
        
        # Router to Smartphone
        self.play(
            packet1.animate.move_to(smartphone.get_center()),
            packet_label.animate.next_to(smartphone.get_center(), UP, buff=0.5),
            run_time=1.5
        )
        self.wait(1)
        
        self.play(FadeOut(packet1), FadeOut(packet_label), FadeOut(packet_title))
        
        # Signal strength visualization
        signal_title = Text("Signal Strength", font_size=28, color=PURPLE)
        signal_title.move_to(UP*2.5)
        self.play(Write(signal_title))
        
        # Signal strength bars
        bars = VGroup()
        for i in range(4):
            bar = Rectangle(width=0.2, height=0.3 + i*0.2, color=GREEN, fill_opacity=0.8)
            bar.move_to(router.get_center() + UP*1.5 + RIGHT*(i-1.5)*0.3)
            bars.add(bar)
        
        signal_label = Text("Strong Signal", font_size=16)
        signal_label.move_to(router.get_center() + UP*2.3)
        
        self.play(LaggedStart(*[GrowFromEdge(bar, DOWN) for bar in bars], lag_ratio=0.2))
        self.play(Write(signal_label))
        self.wait(1)
        
        # Show weak signal
        weak_label = Text("Weak Signal", font_size=16, color=RED)
        weak_label.move_to(router.get_center() + UP*2.3)
        self.play(
            Transform(signal_label, weak_label),
            bars[2].animate.set_color(RED).set_opacity(0.3),
            bars[3].animate.set_color(RED).set_opacity(0.3)
        )
        self.wait(1)
        
        self.play(FadeOut(bars), FadeOut(signal_label), FadeOut(signal_title))
        
        # Network handshake
        handshake_title = Text("Network Handshake", font_size=28, color=BLUE)
        handshake_title.move_to(UP*2.5)
        self.play(Write(handshake_title))
        
        # Handshake sequence
        steps = [
            "1. Device scans for networks",
            "2. Router responds with info", 
            "3. Device requests connection",
            "4. Router authenticates",
            "5. Connection established!"
        ]
        
        # Clear previous elements to avoid overlap
        step_texts = VGroup()
        
        for i, step in enumerate(steps):
            step_text = Text(step, font_size=18)
            step_text.move_to(DOWN*2.5 + UP*i*0.35)
            step_texts.add(step_text)
            self.play(Write(step_text), run_time=0.8)
            
            # Visual feedback
            if i % 2 == 0:  # Device action
                self.play(laptop.animate.set_color(YELLOW), run_time=0.3)
                self.play(laptop.animate.set_color(GRAY), run_time=0.3)
            else:  # Router action
                self.play(router.animate.set_color(YELLOW), run_time=0.3)
                self.play(router.animate.set_color(WHITE), run_time=0.3)
        
        self.wait(2)
        
        # Clear handshake steps before final message
        self.play(FadeOut(step_texts), FadeOut(handshake_title))
        
        # Final message
        success = Text("WiFi Connection Successful!", font_size=32, color=GREEN)
        success.move_to(ORIGIN)
        self.play(Write(success))
        self.wait(2)