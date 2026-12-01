"""
Camera management for real-time frame capture.
Handles webcam initialization, frame reading, and FPS optimization.
"""

import cv2
import logging
from typing import Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class CameraConfig:
    """Camera configuration."""
    device_id: int = 0
    width: int = 1280
    height: int = 720
    fps: int = 30
    flip_horizontal: bool = True


class CameraManager:
    """Manages webcam input and frame capture."""
    
    def __init__(self, config: CameraConfig):
        """
        Initialize camera manager.
        
        Args:
            config: CameraConfig instance with camera parameters
        """
        self.config = config
        self.cap = None
        self.frame_count = 0
        
        self._initialize_camera()
    
    def _initialize_camera(self):
        """Initialize webcam capture."""
        try:
            self.cap = cv2.VideoCapture(self.config.device_id)
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.config.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config.height)
            self.cap.set(cv2.CAP_PROP_FPS, self.config.fps)
            
            # Try to reduce latency
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            # Verify camera opened successfully
            if not self.cap.isOpened():
                raise RuntimeError(f"Failed to open camera device {self.config.device_id}")
            
            logger.info(
                f"Camera initialized: {self.config.width}x{self.config.height} "
                f"@ {self.config.fps} FPS"
            )
            
        except Exception as e:
            logger.error(f"Camera initialization error: {e}")
            raise
    
    def read(self) -> Tuple[bool, Optional[cv2.Mat]]:
        """
        Read next frame from camera.
        
        Returns:
            Tuple[success, frame] where success is bool and frame is numpy array or None
        """
        if self.cap is None:
            return False, None
        
        ret, frame = self.cap.read()
        
        if ret:
            # Apply horizontal flip if configured
            if self.config.flip_horizontal:
                frame = cv2.flip(frame, 1)
            
            self.frame_count += 1
        
        return ret, frame
    
    def get_frame_count(self) -> int:
        """Get total frames captured."""
        return self.frame_count
    
    def get_resolution(self) -> Tuple[int, int]:
        """Get camera resolution as (width, height)."""
        return (self.config.width, self.config.height)
    
    def release(self):
        """Release camera resources."""
        if self.cap is not None:
            self.cap.release()
            logger.info("Camera released")
