# Manim Video Integration System
__version__ = "1.0.0"
__author__ = "Educational Graphics Team"

from .core import VideoProcessor, AudioAnalyzer, AnimationEngine
from .templates import TemplateManager, AnimationTemplate
from .keyframes import KeyframeDetector, AudioKeyframes, VisualKeyframes
from .pipeline import AutomationPipeline

__all__ = [
    "VideoProcessor",
    "AudioAnalyzer", 
    "AnimationEngine",
    "TemplateManager",
    "AnimationTemplate",
    "KeyframeDetector",
    "AudioKeyframes",
    "VisualKeyframes",
    "AutomationPipeline"
]
