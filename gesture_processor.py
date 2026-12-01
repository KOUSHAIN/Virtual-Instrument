"""
Gesture processing pipeline with smoothing and noise filtering.
Reduces jitter and provides stable position tracking.
"""

import numpy as np
import logging
from typing import Optional, Tuple, Deque
from collections import deque
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class GestureConfig:
    """Gesture processing configuration."""
    smoothing_window: int = 5
    smoothing_type: str = "exponential"
    exponential_alpha: float = 0.6
    jitter_threshold: float = 5.0


class GestureProcessor:
    """Processes raw finger positions with smoothing and filtering."""
    
    def __init__(self, config: GestureConfig):
        """
        Initialize gesture processor.
        
        Args:
            config: GestureConfig instance
        """
        self.config = config
        self.position_history: Deque[Tuple[int, int]] = deque(
            maxlen=config.smoothing_window
        )
        self.last_smoothed_pos: Optional[Tuple[int, int]] = None
        
        logger.info(f"Gesture processor initialized (smoothing: {config.smoothing_type})")
    
    def process(self, position: Optional[Tuple[int, int]]) -> Optional[Tuple[int, int]]:
        """
        Process raw position through smoothing pipeline.
        
        Args:
            position: Raw (x, y) position or None
            
        Returns:
            Smoothed (x, y) position or None
        """
        if position is None:
            return None
        
        # Check jitter threshold
        if self.last_smoothed_pos is not None:
            dist = self._distance(position, self.last_smoothed_pos)
            if dist > self.config.jitter_threshold * 10:  # Large jump - possible hand loss
                self.position_history.clear()
        
        # Add position to history
        self.position_history.append(position)
        
        # Apply smoothing
        if self.config.smoothing_type == "moving_average":
            smoothed = self._moving_average()
        elif self.config.smoothing_type == "exponential":
            smoothed = self._exponential_smoothing()
        elif self.config.smoothing_type == "kalman":
            smoothed = self._kalman_smoothing()
        else:
            smoothed = position
        
        self.last_smoothed_pos = smoothed
        return smoothed
    
    def _moving_average(self) -> Optional[Tuple[int, int]]:
        """Apply moving average smoothing."""
        if not self.position_history:
            return None
        
        positions = list(self.position_history)
        x_avg = int(np.mean([p[0] for p in positions]))
        y_avg = int(np.mean([p[1] for p in positions]))
        
        return (x_avg, y_avg)
    
    def _exponential_smoothing(self) -> Optional[Tuple[int, int]]:
        """Apply exponential smoothing."""
        if not self.position_history:
            return None
        
        alpha = self.config.exponential_alpha
        
        if self.last_smoothed_pos is None:
            return list(self.position_history)[0]
        
        current = list(self.position_history)[-1]
        x_smooth = int(
            alpha * current[0] + (1 - alpha) * self.last_smoothed_pos[0]
        )
        y_smooth = int(
            alpha * current[1] + (1 - alpha) * self.last_smoothed_pos[1]
        )
        
        return (x_smooth, y_smooth)
    
    def _kalman_smoothing(self) -> Optional[Tuple[int, int]]:
        """Apply Kalman filter smoothing (simplified 1D per axis)."""
        if not self.position_history:
            return None
        
        # For simplicity, use exponential smoothing as approximation
        # Full Kalman would require state matrices
        return self._exponential_smoothing()
    
    @staticmethod
    def _distance(p1: Tuple[int, int], p2: Tuple[int, int]) -> float:
        """Calculate Euclidean distance between two points."""
        return np.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)
    
    def reset(self):
        """Reset smoothing state."""
        self.position_history.clear()
        self.last_smoothed_pos = None
    
    def get_velocity(self) -> Optional[Tuple[float, float]]:
        """
        Estimate current velocity from recent positions.
        
        Returns:
            (vx, vy) velocity in pixels per frame
        """
        if len(self.position_history) < 2:
            return None
        
        positions = list(self.position_history)
        latest = positions[-1]
        previous = positions[-2]
        
        vx = float(latest[0] - previous[0])
        vy = float(latest[1] - previous[1])
        
        return (vx, vy)
    
    def get_smoothness(self) -> float:
        """
        Estimate motion smoothness (0-1, higher = smoother).
        Based on acceleration magnitude.
        
        Returns:
            Smoothness metric
        """
        if len(self.position_history) < 3:
            return 1.0
        
        positions = list(self.position_history)
        
        # Calculate accelerations
        accelerations = []
        for i in range(2, len(positions)):
            p0 = positions[i-2]
            p1 = positions[i-1]
            p2 = positions[i]
            
            # Acceleration = change in velocity
            v1 = (p1[0] - p0[0], p1[1] - p0[1])
            v2 = (p2[0] - p1[0], p2[1] - p1[1])
            
            a = np.sqrt((v2[0] - v1[0])**2 + (v2[1] - v1[1])**2)
            accelerations.append(a)
        
        # Smoothness = inverse of average acceleration
        if accelerations:
            avg_accel = np.mean(accelerations)
            smoothness = 1.0 / (1.0 + avg_accel / 10.0)
            return float(np.clip(smoothness, 0.0, 1.0))
        
        return 1.0
