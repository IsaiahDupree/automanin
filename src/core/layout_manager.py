#!/usr/bin/env python3
"""
Layout Manager for Manim animations to prevent overlapping elements
"""

from manim import *
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

class LayoutZone(Enum):
    """Predefined layout zones for consistent positioning"""
    TITLE = "title"
    MAIN_CONTENT = "main_content"
    EQUATIONS = "equations"
    DIAGRAMS = "diagrams"
    LABELS = "labels"
    FOOTER = "footer"

@dataclass
class LayoutConstraints:
    """Layout constraints for Manim scene elements"""
    frame_width: float = 14.22  # Standard Manim frame width
    frame_height: float = 8.0   # Standard Manim frame height
    margin: float = 0.5         # Minimum margin from edges
    element_spacing: float = 0.3 # Minimum spacing between elements
    title_height: float = 1.2   # Reserved height for titles
    footer_height: float = 0.8  # Reserved height for footer content

class LayoutManager:
    """Manages layout positioning to prevent overlaps in Manim animations"""
    
    def __init__(self, constraints: Optional[LayoutConstraints] = None):
        self.constraints = constraints or LayoutConstraints()
        self.occupied_regions = []
        self.zone_positions = self._calculate_zone_positions()
    
    def _calculate_zone_positions(self) -> Dict[LayoutZone, Tuple[float, float, float, float]]:
        """Calculate safe positioning zones (x_min, x_max, y_min, y_max)"""
        c = self.constraints
        
        # Calculate usable area
        usable_width = c.frame_width - 2 * c.margin
        usable_height = c.frame_height - 2 * c.margin
        
        return {
            LayoutZone.TITLE: (
                -usable_width/2, usable_width/2,
                c.frame_height/2 - c.margin - c.title_height, c.frame_height/2 - c.margin
            ),
            LayoutZone.MAIN_CONTENT: (
                -usable_width/2, usable_width/2,
                -usable_height/4, usable_height/4
            ),
            LayoutZone.EQUATIONS: (
                -usable_width/2, usable_width/2,
                -usable_height/2 + c.footer_height + c.element_spacing, -usable_height/4 - c.element_spacing
            ),
            LayoutZone.DIAGRAMS: (
                -usable_width/3, usable_width/3,
                -usable_height/6, usable_height/3
            ),
            LayoutZone.LABELS: (
                -usable_width/2, usable_width/2,
                -usable_height/2 + c.footer_height, -usable_height/3
            ),
            LayoutZone.FOOTER: (
                -usable_width/2, usable_width/2,
                -c.frame_height/2 + c.margin, -c.frame_height/2 + c.margin + c.footer_height
            )
        }
    
    def get_safe_position(self, zone: LayoutZone, element_width: float = 1.0, element_height: float = 0.5) -> np.ndarray:
        """Get a safe position within the specified zone"""
        x_min, x_max, y_min, y_max = self.zone_positions[zone]
        
        # Calculate center position within zone
        center_x = (x_min + x_max) / 2
        center_y = (y_min + y_max) / 2
        
        # Ensure element fits within zone
        safe_x = np.clip(center_x, x_min + element_width/2, x_max - element_width/2)
        safe_y = np.clip(center_y, y_min + element_height/2, y_max - element_height/2)
        
        return np.array([safe_x, safe_y, 0])
    
    def position_title(self, title_mobject) -> None:
        """Position title in safe title zone"""
        position = self.get_safe_position(LayoutZone.TITLE, 
                                        element_width=title_mobject.width,
                                        element_height=title_mobject.height)
        title_mobject.move_to(position)
    
    def position_main_content(self, content_mobject, offset: np.ndarray = np.array([0, 0, 0])) -> None:
        """Position main content with optional offset"""
        position = self.get_safe_position(LayoutZone.MAIN_CONTENT,
                                        element_width=content_mobject.width,
                                        element_height=content_mobject.height)
        content_mobject.move_to(position + offset)
    
    def position_equations(self, equation_group: VGroup, vertical_spacing: float = 0.5) -> None:
        """Position equations with proper vertical spacing"""
        zone_pos = self.get_safe_position(LayoutZone.EQUATIONS)
        
        # Arrange equations vertically with spacing
        equation_group.arrange(DOWN, buff=vertical_spacing)
        equation_group.move_to(zone_pos)
    
    def position_diagram(self, diagram_mobject, side: str = "center") -> None:
        """Position diagram in diagram zone"""
        position = self.get_safe_position(LayoutZone.DIAGRAMS,
                                        element_width=diagram_mobject.width,
                                        element_height=diagram_mobject.height)
        
        if side == "left":
            position[0] -= 2
        elif side == "right":
            position[0] += 2
            
        diagram_mobject.move_to(position)
    
    def create_layout_grid(self, rows: int = 3, cols: int = 3) -> List[List[np.ndarray]]:
        """Create a grid of safe positions for complex layouts"""
        c = self.constraints
        usable_width = c.frame_width - 2 * c.margin
        usable_height = c.frame_height - 2 * c.margin - c.title_height - c.footer_height
        
        grid = []
        for row in range(rows):
            grid_row = []
            for col in range(cols):
                x = -usable_width/2 + (col + 0.5) * usable_width / cols
                y = usable_height/2 - c.title_height - (row + 0.5) * usable_height / rows
                grid_row.append(np.array([x, y, 0]))
            grid.append(grid_row)
        
        return grid
    
    def arrange_elements_in_columns(self, left_elements: List, right_elements: List) -> None:
        """Arrange elements in two columns to prevent overlap"""
        # Left column
        left_group = VGroup(*left_elements)
        left_group.arrange(DOWN, buff=self.constraints.element_spacing)
        left_pos = self.get_safe_position(LayoutZone.MAIN_CONTENT)
        left_pos[0] -= 3  # Move to left side
        left_group.move_to(left_pos)
        
        # Right column  
        right_group = VGroup(*right_elements)
        right_group.arrange(DOWN, buff=self.constraints.element_spacing)
        right_pos = self.get_safe_position(LayoutZone.MAIN_CONTENT)
        right_pos[0] += 3  # Move to right side
        right_group.move_to(right_pos)

def create_thermodynamics_layout_template() -> Dict[str, Any]:
    """Create a standard layout template for thermodynamics animations"""
    return {
        "title_zone": {"y": 3.5, "font_size": 36},
        "main_content_zone": {"y": 1.0, "font_size": 24},
        "equation_zone": {"y": -1.0, "font_size": 28},
        "diagram_zone": {"x": 0, "y": 0.5, "scale": 1.0},
        "label_zone": {"y": -2.5, "font_size": 20},
        "footer_zone": {"y": -3.5, "font_size": 18},
        "spacing": {
            "vertical": 0.4,
            "horizontal": 0.6,
            "margin": 0.5
        }
    }

def apply_safe_positioning(scene_elements: Dict[str, Any], layout_manager: LayoutManager) -> None:
    """Apply safe positioning to all scene elements"""
    
    if "title" in scene_elements:
        layout_manager.position_title(scene_elements["title"])
    
    if "main_content" in scene_elements:
        layout_manager.position_main_content(scene_elements["main_content"])
    
    if "equations" in scene_elements:
        layout_manager.position_equations(scene_elements["equations"])
    
    if "diagram" in scene_elements:
        layout_manager.position_diagram(scene_elements["diagram"])

# Example usage functions
def create_safe_title(text: str, layout_manager: LayoutManager) -> Text:
    """Create a safely positioned title"""
    title = Text(text, font_size=36)
    layout_manager.position_title(title)
    return title

def create_safe_equation_group(equations: List[str], layout_manager: LayoutManager) -> VGroup:
    """Create safely positioned equation group"""
    eq_objects = [MathTex(eq, font_size=28) for eq in equations]
    eq_group = VGroup(*eq_objects)
    layout_manager.position_equations(eq_group)
    return eq_group

def create_safe_content_text(text: str, layout_manager: LayoutManager, offset: np.ndarray = np.array([0, 0, 0])) -> Text:
    """Create safely positioned content text"""
    content = Text(text, font_size=24)
    layout_manager.position_main_content(content, offset)
    return content
