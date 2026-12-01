"""
Utility modules for FPS counting, logging, and mathematical functions.
"""

import logging
import time
import math
from typing import Tuple, Optional
from collections import deque


# ============================================================================
# LOGGER SETUP
# ============================================================================

def setup_logger(name: str, level=logging.INFO) -> logging.Logger:
    """
    Setup a logger instance.
    
    Args:
        name: Logger name
        level: Logging level
        
    Returns:
        Configured logger
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Create console handler
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    return logger


# ============================================================================
# FPS COUNTER
# ============================================================================

class FPSCounter:
    """Simple FPS counter with rolling average."""
    
    def __init__(self, window_size: int = 30):
        """
        Initialize FPS counter.
        
        Args:
            window_size: Number of frames for rolling average
        """
        self.window_size = window_size
        self.frame_times = deque(maxlen=window_size)
        self.last_time = time.time()
    
    def update(self):
        """Update FPS counter with new frame."""
        current_time = time.time()
        delta_time = current_time - self.last_time
        self.last_time = current_time
        
        if delta_time > 0:
            self.frame_times.append(delta_time)
    
    def get_fps(self) -> float:
        """
        Get current FPS.
        
        Returns:
            Frames per second (rolling average)
        """
        if not self.frame_times:
            return 0.0
        
        avg_time = sum(self.frame_times) / len(self.frame_times)
        return 1.0 / avg_time if avg_time > 0 else 0.0
    
    def get_frame_time_ms(self) -> float:
        """Get average frame time in milliseconds."""
        if not self.frame_times:
            return 0.0
        
        avg_time = sum(self.frame_times) / len(self.frame_times)
        return avg_time * 1000


# ============================================================================
# MATH UTILITIES
# ============================================================================

class MathUtils:
    """Mathematical utility functions."""
    
    @staticmethod
    def distance(p1: Tuple[int, int], p2: Tuple[int, int]) -> float:
        """
        Calculate Euclidean distance between two points.
        
        Args:
            p1: Point 1 (x, y)
            p2: Point 2 (x, y)
            
        Returns:
            Distance
        """
        return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)
    
    @staticmethod
    def angle(p1: Tuple[int, int], p2: Tuple[int, int]) -> float:
        """
        Calculate angle from p1 to p2 in degrees.
        
        Args:
            p1: Point 1 (x, y)
            p2: Point 2 (x, y)
            
        Returns:
            Angle in degrees (0-360)
        """
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        angle = math.degrees(math.atan2(dy, dx))
        return (angle + 360) % 360
    
    @staticmethod
    def lerp(a: float, b: float, t: float) -> float:
        """
        Linear interpolation.
        
        Args:
            a: Start value
            b: End value
            t: Interpolation parameter (0-1)
            
        Returns:
            Interpolated value
        """
        return a + (b - a) * t
    
    @staticmethod
    def clamp(value: float, min_val: float, max_val: float) -> float:
        """
        Clamp value between min and max.
        
        Args:
            value: Value to clamp
            min_val: Minimum value
            max_val: Maximum value
            
        Returns:
            Clamped value
        """
        return max(min_val, min(value, max_val))


# ============================================================================
# CONSTANTS
# ============================================================================

class Constants:
    """Application constants."""
    
    # Frequencies (Hz) for musical notes
    NOTE_FREQUENCIES = {
        'C': 261.63,
        'D': 293.66,
        'E': 329.63,
        'F': 349.23,
        'G': 391.99,
        'A': 440.00,
        'B': 493.88,
        'C_HIGH': 523.25,
    }
    
    # Common chords (frequency combinations)
    CHORDS = {
        'C_MAJOR': [261.63, 329.63, 392.00],  # C E G
        'D_MAJOR': [293.66, 366.50, 440.00],  # D F# A
        'E_MINOR': [329.63, 392.00, 493.88],  # E G B
        'F_MAJOR': [349.23, 440.00, 523.25],  # F A C
        'G_MAJOR': [392.00, 493.88, 587.33],  # G B D
        'A_MINOR': [440.00, 523.25, 659.25],  # A C E
        'B_MAJOR': [493.88, 587.33, 739.99],  # B D# F#
    }
    
    # Color palette (BGR format for OpenCV)
    COLORS = {
        'RED': (0, 0, 255),
        'GREEN': (0, 255, 0),
        'BLUE': (255, 0, 0),
        'CYAN': (255, 255, 0),
        'MAGENTA': (255, 0, 255),
        'YELLOW': (0, 255, 255),
        'WHITE': (255, 255, 255),
        'BLACK': (0, 0, 0),
        'GRAY': (128, 128, 128),
    }
    
    # Default menu labels
    SECTOR_LABELS = ['C', 'D', 'E', 'F', 'G', 'A', 'B', 'Dm']
    
    # Latency targets (milliseconds)
    LATENCY_TARGET_AUDIO = 20
    LATENCY_TARGET_FRAME = 33  # ~30 FPS
