"""
Sector detection for radial menu interaction.
Converts Cartesian coordinates to polar and detects active sectors across dual centers.
"""

import math
from typing import Optional, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class SectorDetectionConfig:
    inner_radius_left: int = 80
    outer_radius_left: int = 220
    inner_radius_right: int = 100
    outer_radius_right: int = 280
    num_sectors_left: int = 12
    num_sectors_right: int = 7
    center_left: Tuple[int, int] = (320, 360)
    center_right: Tuple[int, int] = (960, 360)
    hysteresis_radius: int = 10
    
    # --- ADD SLIDER CONFIG HERE ---
    slider_x: int = 440
    slider_y: int = 40
    slider_width: int = 400
    slider_height: int = 30

class SectorDetector:
    def __init__(self, config: SectorDetectionConfig):
        self.config = config
        
        self.angle_step_left = 360.0 / config.num_sectors_left
        self.offset_left = 90 - self.angle_step_left / 2
        
        self.angle_step_right = 360.0 / config.num_sectors_right
        self.offset_right = 90 - self.angle_step_right / 2
        
        logger.info("Split dual-wheel sector detector initialized")
    
    def detect_sector(self, position: Optional[Tuple[int, int]]) -> Optional[Tuple[str, int]]:
        if position is None:
            return None
        
        # 1. Check Left Wheel (Scales - Smaller Radius)
        radius_l, angle_l = self._cartesian_to_polar(position, self.config.center_left)
        if self.config.inner_radius_left <= radius_l <= self.config.outer_radius_left:
            return ("scale_wheel", self._angle_to_sector(angle_l, self.offset_left, self.angle_step_left, self.config.num_sectors_left))
            
        # 2. Check Right Wheel (Triads - Larger Radius)
        radius_r, angle_r = self._cartesian_to_polar(position, self.config.center_right)
        if self.config.inner_radius_right <= radius_r <= self.config.outer_radius_right:
            return ("note_wheel", self._angle_to_sector(angle_r, self.offset_right, self.angle_step_right, self.config.num_sectors_right))
            
        return None
    
    def detect_slider(self, position: Optional[Tuple[int, int]]) -> Optional[float]:
        """Checks if finger is on the slider and returns volume percentage (0.0 to 1.0)."""
        if position is None:
            return None
            
        x, y = position
        
        # We add a 20-pixel vertical "forgiveness" padding so it's easier to grab
        if (self.config.slider_x <= x <= self.config.slider_x + self.config.slider_width and
            self.config.slider_y - 20 <= y <= self.config.slider_y + self.config.slider_height + 20):
            
            # Calculate percentage (0.0 = far left, 1.0 = far right)
            val = (x - self.config.slider_x) / self.config.slider_width
            return max(0.0, min(1.0, val)) # Clamp safely between 0 and 1
            
        return None
    
    def _angle_to_sector(self, angle: float, offset: float, step: float, num_sectors: int) -> int:
        adjusted_angle = (angle - offset) % 360
        sector = int(adjusted_angle / step)
        return sector % num_sectors
    
    def _cartesian_to_polar(self, position: Tuple[int, int], center: Tuple[int, int]) -> Tuple[float, float]:
        dx = position[0] - center[0]
        dy = position[1] - center[1]
        radius = math.sqrt(dx**2 + dy**2)
        angle_rad = math.atan2(-dy, dx)
        angle_deg = math.degrees(angle_rad)
        angle_deg = (angle_deg + 360) % 360
        return (radius, angle_deg)