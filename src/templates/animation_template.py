"""
Animation template system for defining reusable animation patterns
that can be applied to different media files.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from pathlib import Path
import json
import logging
from enum import Enum

class TriggerType(Enum):
    """Types of triggers that can activate animations."""
    BEAT = "beat"
    ONSET = "onset"
    TEMPO_CHANGE = "tempo_change"
    VISUAL_KEYFRAME = "visual_keyframe"
    SILENCE = "silence"
    MANUAL = "manual"
    TIME_INTERVAL = "time_interval"

class AnimationType(Enum):
    """Types of animations available."""
    PULSE = "pulse"
    WAVE = "wave"
    PARTICLES = "particles"
    TRANSITION = "transition"
    TEXT_REVEAL = "text_reveal"
    SHAPE_MORPH = "shape_morph"
    COLOR_SHIFT = "color_shift"
    SCALE_BOUNCE = "scale_bounce"

@dataclass
class AnimationRule:
    """Defines when and how an animation should be triggered."""
    trigger_type: TriggerType
    animation_type: AnimationType
    conditions: Dict[str, Any] = field(default_factory=dict)
    parameters: Dict[str, Any] = field(default_factory=dict)
    priority: int = 1
    enabled: bool = True

@dataclass
class TemplateMetadata:
    """Metadata for animation templates."""
    name: str
    description: str
    version: str = "1.0.0"
    author: str = "Unknown"
    tags: List[str] = field(default_factory=list)
    created_date: Optional[str] = None
    modified_date: Optional[str] = None

class AnimationTemplate:
    """
    Represents a complete animation template with rules and configurations.
    Templates can be applied to any media file to generate synchronized animations.
    """
    
    def __init__(self, name: str, description: str = ""):
        self.metadata = TemplateMetadata(name=name, description=description)
        self.rules: List[AnimationRule] = []
        self.global_settings: Dict[str, Any] = {
            "background_color": "#000000",
            "default_animation_duration": 1.0,
            "fade_in_time": 0.2,
            "fade_out_time": 0.2,
            "resolution": "1920x1080"
        }
        self.logger = logging.getLogger(__name__)
        
    def add_rule(self, rule: AnimationRule):
        """Add an animation rule to the template."""
        self.rules.append(rule)
        self.logger.info(f"Added rule: {rule.trigger_type.value} -> {rule.animation_type.value}")
        
    def add_beat_pulse_rule(self, min_strength: float = 0.3, 
                           color: str = "#FF6B6B", scale_factor: float = 1.5):
        """Add a rule for beat-triggered pulse animations."""
        rule = AnimationRule(
            trigger_type=TriggerType.BEAT,
            animation_type=AnimationType.PULSE,
            conditions={"min_strength": min_strength},
            parameters={
                "color": color,
                "scale_factor": scale_factor,
                "duration": 0.5,
                "opacity": 0.8
            }
        )
        self.add_rule(rule)
        
    def add_visual_transition_rule(self, min_change_score: float = 0.4,
                                  transition_type: str = "fade"):
        """Add a rule for visual keyframe transitions."""
        rule = AnimationRule(
            trigger_type=TriggerType.VISUAL_KEYFRAME,
            animation_type=AnimationType.TRANSITION,
            conditions={"min_change_score": min_change_score},
            parameters={
                "transition_type": transition_type,
                "duration": 1.0,
                "intensity": 0.7
            }
        )
        self.add_rule(rule)
        
    def add_tempo_visualization_rule(self, tempo_ranges: Dict[str, tuple] = None):
        """Add rules for tempo-based visualizations."""
        if tempo_ranges is None:
            tempo_ranges = {
                "slow": (0, 80),
                "medium": (80, 120),
                "fast": (120, 200)
            }
            
        for tempo_name, (min_tempo, max_tempo) in tempo_ranges.items():
            if tempo_name == "slow":
                animation_type = AnimationType.WAVE
                color = "#95E1D3"
            elif tempo_name == "medium":
                animation_type = AnimationType.PULSE
                color = "#F38BA8"
            else:  # fast
                animation_type = AnimationType.PARTICLES
                color = "#FFD93D"
                
            rule = AnimationRule(
                trigger_type=TriggerType.TEMPO_CHANGE,
                animation_type=animation_type,
                conditions={
                    "min_tempo": min_tempo,
                    "max_tempo": max_tempo
                },
                parameters={
                    "color": color,
                    "duration": 2.0,
                    "intensity": 0.8
                }
            )
            self.add_rule(rule)
            
    def add_silence_text_rule(self, text: str, min_duration: float = 1.0):
        """Add a rule to show text during silence."""
        rule = AnimationRule(
            trigger_type=TriggerType.SILENCE,
            animation_type=AnimationType.TEXT_REVEAL,
            conditions={"min_duration": min_duration},
            parameters={
                "text": text,
                "font_size": 48,
                "color": "#FFFFFF",
                "position": "center",
                "reveal_style": "fade_in"
            }
        )
        self.add_rule(rule)
        
    def add_interval_animation_rule(self, interval: float, animation_type: AnimationType,
                                   parameters: Dict[str, Any] = None):
        """Add a rule for time-interval based animations."""
        if parameters is None:
            parameters = {}
            
        rule = AnimationRule(
            trigger_type=TriggerType.TIME_INTERVAL,
            animation_type=animation_type,
            conditions={"interval": interval},
            parameters=parameters
        )
        self.add_rule(rule)
        
    def get_matching_rules(self, trigger_type: TriggerType, 
                          context: Dict[str, Any] = None) -> List[AnimationRule]:
        """
        Get all rules that match a trigger type and context.
        
        Args:
            trigger_type: Type of trigger
            context: Additional context for condition checking
            
        Returns:
            List of matching animation rules
        """
        if context is None:
            context = {}
            
        matching_rules = []
        
        for rule in self.rules:
            if not rule.enabled or rule.trigger_type != trigger_type:
                continue
                
            # Check conditions
            conditions_met = True
            for condition_key, condition_value in rule.conditions.items():
                if condition_key not in context:
                    conditions_met = False
                    break
                    
                context_value = context[condition_key]
                
                # Handle different condition types
                if condition_key.startswith("min_"):
                    if context_value < condition_value:
                        conditions_met = False
                        break
                elif condition_key.startswith("max_"):
                    if context_value > condition_value:
                        conditions_met = False
                        break
                elif condition_key == "tempo":
                    # Special handling for tempo ranges
                    min_tempo = rule.conditions.get("min_tempo", 0)
                    max_tempo = rule.conditions.get("max_tempo", 1000)
                    if not (min_tempo <= context_value <= max_tempo):
                        conditions_met = False
                        break
                else:
                    # Exact match
                    if context_value != condition_value:
                        conditions_met = False
                        break
                        
            if conditions_met:
                matching_rules.append(rule)
                
        # Sort by priority (higher priority first)
        matching_rules.sort(key=lambda x: x.priority, reverse=True)
        return matching_rules
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert template to dictionary for serialization."""
        return {
            "metadata": {
                "name": self.metadata.name,
                "description": self.metadata.description,
                "version": self.metadata.version,
                "author": self.metadata.author,
                "tags": self.metadata.tags,
                "created_date": self.metadata.created_date,
                "modified_date": self.metadata.modified_date
            },
            "global_settings": self.global_settings,
            "rules": [
                {
                    "trigger_type": rule.trigger_type.value,
                    "animation_type": rule.animation_type.value,
                    "conditions": rule.conditions,
                    "parameters": rule.parameters,
                    "priority": rule.priority,
                    "enabled": rule.enabled
                }
                for rule in self.rules
            ]
        }
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AnimationTemplate':
        """Create template from dictionary."""
        metadata = data["metadata"]
        template = cls(metadata["name"], metadata["description"])
        
        # Set metadata
        template.metadata.version = metadata.get("version", "1.0.0")
        template.metadata.author = metadata.get("author", "Unknown")
        template.metadata.tags = metadata.get("tags", [])
        template.metadata.created_date = metadata.get("created_date")
        template.metadata.modified_date = metadata.get("modified_date")
        
        # Set global settings
        template.global_settings.update(data.get("global_settings", {}))
        
        # Add rules
        for rule_data in data.get("rules", []):
            rule = AnimationRule(
                trigger_type=TriggerType(rule_data["trigger_type"]),
                animation_type=AnimationType(rule_data["animation_type"]),
                conditions=rule_data.get("conditions", {}),
                parameters=rule_data.get("parameters", {}),
                priority=rule_data.get("priority", 1),
                enabled=rule_data.get("enabled", True)
            )
            template.rules.append(rule)
            
        return template
        
    def save_to_file(self, filepath: Path):
        """Save template to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
        self.logger.info(f"Template saved to {filepath}")
        
    @classmethod
    def load_from_file(cls, filepath: Path) -> 'AnimationTemplate':
        """Load template from JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)
        
    def clone(self, new_name: str) -> 'AnimationTemplate':
        """Create a copy of this template with a new name."""
        data = self.to_dict()
        data["metadata"]["name"] = new_name
        return self.from_dict(data)
        
    def validate(self) -> List[str]:
        """
        Validate template configuration.
        
        Returns:
            List of validation errors (empty if valid)
        """
        errors = []
        
        if not self.metadata.name:
            errors.append("Template name is required")
            
        if not self.rules:
            errors.append("Template must have at least one rule")
            
        # Validate rules
        for i, rule in enumerate(self.rules):
            if not rule.trigger_type:
                errors.append(f"Rule {i}: trigger_type is required")
            if not rule.animation_type:
                errors.append(f"Rule {i}: animation_type is required")
                
        return errors
