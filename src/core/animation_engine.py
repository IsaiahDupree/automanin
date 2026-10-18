"""
Animation engine that integrates manim with video/audio keyframes.
Handles animation generation, synchronization, and rendering.
"""

import sys
import os
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
import logging
from dataclasses import dataclass

# Add manim to path
manim_path = Path(__file__).parent.parent.parent / "manim"
sys.path.insert(0, str(manim_path))

try:
    from manimlib import *
except ImportError:
    logging.warning("Manim not available. Animation features will be limited.")

@dataclass
class AnimationCue:
    """Represents a timed animation cue."""
    timestamp: float
    duration: float
    animation_type: str
    parameters: Dict[str, Any]
    priority: int = 1

@dataclass
class SyncPoint:
    """Synchronization point between media and animation."""
    media_timestamp: float
    animation_timestamp: float
    sync_type: str  # 'beat', 'visual', 'manual'
    confidence: float

class AnimationEngine:
    """
    Core animation engine that creates manim animations synchronized
    with video and audio keyframes.
    """
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.animation_cues = []
        self.sync_points = []
        self.logger = logging.getLogger(__name__)
        
    def add_animation_cue(self, cue: AnimationCue):
        """Add an animation cue to the timeline."""
        self.animation_cues.append(cue)
        self.animation_cues.sort(key=lambda x: x.timestamp)
        
    def add_sync_point(self, sync_point: SyncPoint):
        """Add a synchronization point."""
        self.sync_points.append(sync_point)
        self.sync_points.sort(key=lambda x: x.media_timestamp)
        
    def create_beat_animation(self, timestamp: float, beat_strength: float) -> AnimationCue:
        """
        Create an animation cue synchronized to a beat.
        
        Args:
            timestamp: Beat timestamp in seconds
            beat_strength: Strength of the beat (0.0 - 1.0)
            
        Returns:
            AnimationCue for the beat
        """
        # Scale animation intensity based on beat strength
        scale_factor = 1.0 + (beat_strength * 0.5)
        
        return AnimationCue(
            timestamp=timestamp,
            duration=0.5,  # Half second animation
            animation_type="pulse",
            parameters={
                "scale_factor": scale_factor,
                "color": "#FF6B6B" if beat_strength > 0.7 else "#4ECDC4",
                "opacity": min(1.0, beat_strength + 0.3)
            },
            priority=2
        )
        
    def create_visual_transition(self, timestamp: float, scene_change_score: float) -> AnimationCue:
        """
        Create an animation for visual scene changes.
        
        Args:
            timestamp: Scene change timestamp
            scene_change_score: Magnitude of scene change
            
        Returns:
            AnimationCue for the transition
        """
        return AnimationCue(
            timestamp=timestamp,
            duration=1.0,
            animation_type="transition",
            parameters={
                "transition_type": "fade" if scene_change_score < 0.5 else "wipe",
                "intensity": scene_change_score,
                "direction": "left_to_right"
            },
            priority=3
        )
        
    def create_tempo_visualization(self, timestamp: float, tempo: float, 
                                 previous_tempo: Optional[float] = None) -> AnimationCue:
        """
        Create visualization for tempo changes.
        
        Args:
            timestamp: Tempo change timestamp
            tempo: New tempo in BPM
            previous_tempo: Previous tempo for comparison
            
        Returns:
            AnimationCue for tempo visualization
        """
        # Determine visualization based on tempo
        if tempo < 80:
            viz_type = "slow_wave"
            color = "#95E1D3"
        elif tempo < 120:
            viz_type = "medium_pulse"
            color = "#F38BA8"
        else:
            viz_type = "fast_particles"
            color = "#FFD93D"
            
        return AnimationCue(
            timestamp=timestamp,
            duration=2.0,
            animation_type="tempo_viz",
            parameters={
                "visualization_type": viz_type,
                "tempo": tempo,
                "previous_tempo": previous_tempo,
                "color": color,
                "particle_count": min(50, int(tempo / 2))
            },
            priority=1
        )

class ManimAnimationScene(Scene):
    """
    Custom manim scene that can be controlled by animation cues.
    """
    
    def __init__(self, animation_cues: List[AnimationCue], duration: float, **kwargs):
        super().__init__(**kwargs)
        self.animation_cues = animation_cues
        self.total_duration = duration
        self.current_objects = {}
        
    def construct(self):
        """Main scene construction method."""
        # Create background elements
        self.setup_background()
        
        # Process animation cues in chronological order
        current_time = 0.0
        
        for cue in self.animation_cues:
            # Wait until cue timestamp
            if cue.timestamp > current_time:
                self.wait(cue.timestamp - current_time)
                current_time = cue.timestamp
                
            # Execute animation based on type
            self.execute_animation_cue(cue)
            current_time += cue.duration
            
        # Wait for any remaining time
        if current_time < self.total_duration:
            self.wait(self.total_duration - current_time)
            
    def setup_background(self):
        """Set up background elements."""
        # Create a subtle grid
        grid = NumberPlane(
            x_range=[-8, 8, 1],
            y_range=[-4.5, 4.5, 1],
            background_line_style={
                "stroke_color": GREY,
                "stroke_width": 1,
                "stroke_opacity": 0.3,
            }
        )
        self.add(grid)
        self.current_objects["grid"] = grid
        
    def execute_animation_cue(self, cue: AnimationCue):
        """Execute a specific animation cue."""
        if cue.animation_type == "pulse":
            self.create_pulse_animation(cue)
        elif cue.animation_type == "transition":
            self.create_transition_animation(cue)
        elif cue.animation_type == "tempo_viz":
            self.create_tempo_visualization(cue)
        else:
            logging.warning(f"Unknown animation type: {cue.animation_type}")
            
    def create_pulse_animation(self, cue: AnimationCue):
        """Create a pulse animation."""
        params = cue.parameters
        
        # Create pulsing circle
        circle = Circle(
            radius=0.5,
            color=params.get("color", WHITE),
            fill_opacity=params.get("opacity", 0.7)
        )
        
        # Position randomly or at center
        circle.move_to(ORIGIN)
        
        # Animate pulse
        self.play(
            ShowCreation(circle),
            run_time=0.2
        )
        
        self.play(
            circle.animate.scale(params.get("scale_factor", 1.5)),
            circle.animate.set_fill_opacity(0.0),
            run_time=cue.duration - 0.2
        )
        
        self.remove(circle)
        
    def create_transition_animation(self, cue: AnimationCue):
        """Create a transition animation."""
        params = cue.parameters
        transition_type = params.get("transition_type", "fade")
        
        if transition_type == "fade":
            # Create fade overlay
            overlay = Rectangle(
                width=16, height=9,
                fill_color=BLACK,
                fill_opacity=0.0
            )
            
            self.play(
                overlay.animate.set_fill_opacity(0.8),
                run_time=cue.duration / 2
            )
            self.play(
                overlay.animate.set_fill_opacity(0.0),
                run_time=cue.duration / 2
            )
            
        elif transition_type == "wipe":
            # Create wipe effect
            wipe = Rectangle(
                width=16, height=9,
                fill_color=WHITE,
                fill_opacity=0.9
            )
            wipe.move_to(LEFT * 10)
            
            self.play(
                wipe.animate.move_to(RIGHT * 10),
                run_time=cue.duration
            )
            
    def create_tempo_visualization(self, cue: AnimationCue):
        """Create tempo-based visualization."""
        params = cue.parameters
        viz_type = params.get("visualization_type", "medium_pulse")
        tempo = params.get("tempo", 120)
        color = params.get("color", WHITE)
        
        if viz_type == "slow_wave":
            # Create slow wave animation
            wave = FunctionGraph(
                lambda x: 0.5 * np.sin(2 * PI * x / 4),
                x_range=[-6, 6],
                color=color
            )
            
            self.play(
                ShowCreation(wave),
                run_time=cue.duration
            )
            
        elif viz_type == "fast_particles":
            # Create particle system
            particles = VGroup()
            particle_count = params.get("particle_count", 25)
            
            for _ in range(particle_count):
                particle = Dot(
                    radius=0.05,
                    color=color
                )
                particle.move_to([
                    np.random.uniform(-6, 6),
                    np.random.uniform(-3, 3),
                    0
                ])
                particles.add(particle)
                
            self.play(
                ShowCreation(particles),
                run_time=0.5
            )
            
            # Animate particles
            self.play(
                *[particle.animate.shift(
                    np.random.uniform(-2, 2) * RIGHT + 
                    np.random.uniform(-2, 2) * UP
                ) for particle in particles],
                run_time=cue.duration - 0.5
            )
            
        else:  # medium_pulse
            # Create medium pulse visualization
            pulse_group = VGroup()
            
            for i in range(3):
                ring = Circle(
                    radius=0.5 + i * 0.3,
                    color=color,
                    stroke_width=2,
                    fill_opacity=0.0
                )
                pulse_group.add(ring)
                
            self.play(
                ShowCreation(pulse_group),
                run_time=0.3
            )
            
            self.play(
                pulse_group.animate.scale(2),
                pulse_group.animate.set_stroke_opacity(0.0),
                run_time=cue.duration - 0.3
            )
