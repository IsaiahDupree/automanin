"""
Template manager for organizing and applying animation templates.
Handles template storage, retrieval, and application to media files.
"""

from typing import Dict, List, Optional, Any
from pathlib import Path
import json
import logging
from datetime import datetime

from .animation_template import AnimationTemplate, TriggerType, AnimationType

class TemplateManager:
    """
    Manages animation templates including storage, retrieval, and application.
    """
    
    def __init__(self, templates_dir: str = "templates"):
        self.templates_dir = Path(templates_dir)
        self.templates_dir.mkdir(exist_ok=True)
        
        self.templates: Dict[str, AnimationTemplate] = {}
        self.logger = logging.getLogger(__name__)
        
        # Load existing templates
        self.load_all_templates()
        
        # Create default templates if none exist
        if not self.templates:
            self.create_default_templates()
            
    def load_all_templates(self):
        """Load all templates from the templates directory."""
        template_files = list(self.templates_dir.glob("*.json"))
        
        for template_file in template_files:
            try:
                template = AnimationTemplate.load_from_file(template_file)
                self.templates[template.metadata.name] = template
                self.logger.info(f"Loaded template: {template.metadata.name}")
            except Exception as e:
                self.logger.error(f"Failed to load template {template_file}: {e}")
                
    def save_template(self, template: AnimationTemplate):
        """Save a template to disk."""
        template.metadata.modified_date = datetime.now().isoformat()
        
        filename = f"{template.metadata.name.replace(' ', '_').lower()}.json"
        filepath = self.templates_dir / filename
        
        template.save_to_file(filepath)
        self.templates[template.metadata.name] = template
        
    def get_template(self, name: str) -> Optional[AnimationTemplate]:
        """Get a template by name."""
        return self.templates.get(name)
        
    def list_templates(self) -> List[str]:
        """Get list of available template names."""
        return list(self.templates.keys())
        
    def delete_template(self, name: str) -> bool:
        """Delete a template."""
        if name not in self.templates:
            return False
            
        # Remove from memory
        del self.templates[name]
        
        # Remove file
        filename = f"{name.replace(' ', '_').lower()}.json"
        filepath = self.templates_dir / filename
        
        if filepath.exists():
            filepath.unlink()
            
        self.logger.info(f"Deleted template: {name}")
        return True
        
    def create_default_templates(self):
        """Create default animation templates."""
        
        # 1. Music Video Template
        music_template = AnimationTemplate(
            "Music Video",
            "General-purpose template for music videos with beat-synchronized animations"
        )
        music_template.add_beat_pulse_rule(min_strength=0.4, color="#FF6B6B")
        music_template.add_tempo_visualization_rule()
        music_template.add_visual_transition_rule(min_change_score=0.5)
        music_template.metadata.tags = ["music", "beats", "general"]
        self.save_template(music_template)
        
        # 2. Educational Content Template
        educational_template = AnimationTemplate(
            "Educational",
            "Template for educational content with emphasis on clarity and text"
        )
        educational_template.add_silence_text_rule("Key Point", min_duration=2.0)
        educational_template.add_visual_transition_rule(min_change_score=0.3, transition_type="fade")
        educational_template.add_interval_animation_rule(
            interval=10.0,
            animation_type=AnimationType.PULSE,
            parameters={"color": "#4ECDC4", "scale_factor": 1.2}
        )
        educational_template.metadata.tags = ["education", "text", "subtle"]
        self.save_template(educational_template)
        
        # 3. High Energy Template
        high_energy_template = AnimationTemplate(
            "High Energy",
            "Template for high-energy content with intense animations"
        )
        high_energy_template.add_beat_pulse_rule(min_strength=0.2, color="#FFD93D", scale_factor=2.0)
        high_energy_template.add_tempo_visualization_rule({
            "medium": (60, 120),
            "fast": (120, 180),
            "extreme": (180, 300)
        })
        high_energy_template.add_visual_transition_rule(min_change_score=0.2, transition_type="wipe")
        high_energy_template.metadata.tags = ["high-energy", "intense", "fast"]
        self.save_template(high_energy_template)
        
        # 4. Minimal Template
        minimal_template = AnimationTemplate(
            "Minimal",
            "Subtle template with minimal animations for professional content"
        )
        minimal_template.add_beat_pulse_rule(min_strength=0.7, color="#95E1D3", scale_factor=1.1)
        minimal_template.add_visual_transition_rule(min_change_score=0.6, transition_type="fade")
        minimal_template.global_settings.update({
            "default_animation_duration": 0.8,
            "fade_in_time": 0.5,
            "fade_out_time": 0.5
        })
        minimal_template.metadata.tags = ["minimal", "professional", "subtle"]
        self.save_template(minimal_template)
        
        # 5. Podcast Template
        podcast_template = AnimationTemplate(
            "Podcast",
            "Template optimized for podcast content with audio-driven animations"
        )
        podcast_template.add_silence_text_rule("...", min_duration=3.0)
        podcast_template.add_tempo_visualization_rule({
            "speaking": (0, 60),
            "animated": (60, 120)
        })
        podcast_template.add_interval_animation_rule(
            interval=30.0,
            animation_type=AnimationType.WAVE,
            parameters={"color": "#A8E6CF", "intensity": 0.5}
        )
        podcast_template.metadata.tags = ["podcast", "audio", "speech"]
        self.save_template(podcast_template)
        
        self.logger.info("Created default templates")
        
    def search_templates(self, query: str = "", tags: List[str] = None) -> List[AnimationTemplate]:
        """
        Search templates by name, description, or tags.
        
        Args:
            query: Search query for name/description
            tags: List of tags to filter by
            
        Returns:
            List of matching templates
        """
        if tags is None:
            tags = []
            
        matching_templates = []
        query_lower = query.lower()
        
        for template in self.templates.values():
            # Check query match
            query_match = (
                not query or 
                query_lower in template.metadata.name.lower() or
                query_lower in template.metadata.description.lower()
            )
            
            # Check tag match
            tag_match = (
                not tags or 
                any(tag in template.metadata.tags for tag in tags)
            )
            
            if query_match and tag_match:
                matching_templates.append(template)
                
        return matching_templates
        
    def get_template_stats(self) -> Dict[str, Any]:
        """Get statistics about loaded templates."""
        if not self.templates:
            return {"total": 0}
            
        stats = {
            "total": len(self.templates),
            "by_tags": {},
            "rule_counts": {},
            "animation_types": {}
        }
        
        # Count by tags
        for template in self.templates.values():
            for tag in template.metadata.tags:
                stats["by_tags"][tag] = stats["by_tags"].get(tag, 0) + 1
                
        # Count rules and animation types
        for template in self.templates.values():
            rule_count = len(template.rules)
            stats["rule_counts"][template.metadata.name] = rule_count
            
            for rule in template.rules:
                anim_type = rule.animation_type.value
                stats["animation_types"][anim_type] = stats["animation_types"].get(anim_type, 0) + 1
                
        return stats
        
    def validate_all_templates(self) -> Dict[str, List[str]]:
        """
        Validate all loaded templates.
        
        Returns:
            Dictionary mapping template names to validation errors
        """
        validation_results = {}
        
        for name, template in self.templates.items():
            errors = template.validate()
            if errors:
                validation_results[name] = errors
                
        return validation_results
        
    def export_templates(self, export_path: Path, template_names: List[str] = None):
        """
        Export templates to a single JSON file.
        
        Args:
            export_path: Path to export file
            template_names: List of template names to export (None for all)
        """
        if template_names is None:
            templates_to_export = self.templates
        else:
            templates_to_export = {
                name: template for name, template in self.templates.items()
                if name in template_names
            }
            
        export_data = {
            "export_date": datetime.now().isoformat(),
            "templates": {
                name: template.to_dict()
                for name, template in templates_to_export.items()
            }
        }
        
        with open(export_path, 'w') as f:
            json.dump(export_data, f, indent=2)
            
        self.logger.info(f"Exported {len(templates_to_export)} templates to {export_path}")
        
    def import_templates(self, import_path: Path, overwrite: bool = False):
        """
        Import templates from a JSON file.
        
        Args:
            import_path: Path to import file
            overwrite: Whether to overwrite existing templates
        """
        with open(import_path, 'r') as f:
            import_data = json.load(f)
            
        imported_count = 0
        skipped_count = 0
        
        for name, template_data in import_data.get("templates", {}).items():
            if name in self.templates and not overwrite:
                skipped_count += 1
                continue
                
            try:
                template = AnimationTemplate.from_dict(template_data)
                self.save_template(template)
                imported_count += 1
            except Exception as e:
                self.logger.error(f"Failed to import template {name}: {e}")
                
        self.logger.info(f"Imported {imported_count} templates, skipped {skipped_count}")
        
    def create_custom_template(self, name: str, description: str = "") -> AnimationTemplate:
        """
        Create a new custom template.
        
        Args:
            name: Template name
            description: Template description
            
        Returns:
            New AnimationTemplate instance
        """
        if name in self.templates:
            raise ValueError(f"Template '{name}' already exists")
            
        template = AnimationTemplate(name, description)
        template.metadata.created_date = datetime.now().isoformat()
        
        return template
