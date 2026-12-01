"""
Hand detection and tracking using MediaPipe.
Extracts hand landmarks and computes finger positions.
"""

import mediapipe as mp
import cv2
import logging
import numpy as np
from typing import Optional, Tuple, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# MediaPipe hand landmarks enum
HAND_LANDMARKS = {
    'WRIST': 0,
    'THUMB_CMC': 1,
    'THUMB_MCP': 2,
    'THUMB_IP': 3,
    'THUMB_TIP': 4,
    'INDEX_MCP': 5,
    'INDEX_PIP': 6,
    'INDEX_DIP': 7,
    'INDEX_TIP': 8,
    'MIDDLE_MCP': 9,
    'MIDDLE_PIP': 10,
    'MIDDLE_DIP': 11,
    'MIDDLE_TIP': 12,
    'RING_MCP': 13,
    'RING_PIP': 14,
    'RING_DIP': 15,
    'RING_TIP': 16,
    'PINKY_MCP': 17,
    'PINKY_PIP': 18,
    'PINKY_DIP': 19,
    'PINKY_TIP': 20,
}


@dataclass
class HandTrackingConfig:
    """Hand tracking configuration."""
    static_image_mode: bool = False
    max_num_hands: int = 1
    min_detection_confidence: float = 0.7
    min_tracking_confidence: float = 0.5


class HandTracker:
    """Detects and tracks hands using MediaPipe."""
    
    def __init__(self, config: HandTrackingConfig):
        """
        Initialize hand tracker.
        
        Args:
            config: HandTrackingConfig instance
        """
        self.config = config
        
        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=config.static_image_mode,
            max_num_hands=config.max_num_hands,
            min_detection_confidence=config.min_detection_confidence,
            min_tracking_confidence=config.min_tracking_confidence
        )
        
        logger.info("Hand tracker initialized")
    
    def process(self, frame: np.ndarray) -> object:
        """
        Process frame and detect hands.
        
        Args:
            frame: OpenCV frame (BGR)
            
        Returns:
            MediaPipe hand detection results
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect hands
        results = self.hands.process(rgb_frame)
        
        return results
    
    def get_index_finger_tip(
        self,
        hand_landmarks: object,
        frame_shape: Tuple[int, int, int]
    ) -> Optional[Tuple[int, int]]:
        """
        Extract index finger tip position from hand landmarks.
        
        Args:
            hand_landmarks: MediaPipe hand landmarks object
            frame_shape: Frame shape (height, width, channels)
            
        Returns:
            (x, y) position of index fingertip in pixels, or None
        """
        try:
            # Index finger tip is landmark 8
            index_tip = hand_landmarks.landmark[HAND_LANDMARKS['INDEX_TIP']]
            
            # Convert normalized coordinates to pixel coordinates
            height, width = frame_shape[:2]
            x = int(index_tip.x * width)
            y = int(index_tip.y * height)
            
            return (x, y)
        except Exception as e:
            logger.debug(f"Error extracting finger position: {e}")
            return None
    
    def get_all_finger_tips(
        self,
        hand_landmarks: object,
        frame_shape: Tuple[int, int, int]
    ) -> List[Tuple[str, Tuple[int, int]]]:
        """
        Extract all finger tip positions.
        
        Args:
            hand_landmarks: MediaPipe hand landmarks object
            frame_shape: Frame shape (height, width, channels)
            
        Returns:
            List of (finger_name, (x, y)) tuples
        """
        finger_tips = [
            'THUMB_TIP',
            'INDEX_TIP',
            'MIDDLE_TIP',
            'RING_TIP',
            'PINKY_TIP'
        ]
        
        tips = []
        height, width = frame_shape[:2]
        
        for finger_name in finger_tips:
            landmark_idx = HAND_LANDMARKS[finger_name]
            landmark = hand_landmarks.landmark[landmark_idx]
            x = int(landmark.x * width)
            y = int(landmark.y * height)
            tips.append((finger_name, (x, y)))
        
        return tips
    
    def get_hand_center(
        self,
        hand_landmarks: object,
        frame_shape: Tuple[int, int, int]
    ) -> Optional[Tuple[int, int]]:
        """
        Calculate hand center (wrist position).
        
        Args:
            hand_landmarks: MediaPipe hand landmarks object
            frame_shape: Frame shape (height, width, channels)
            
        Returns:
            (x, y) position of hand center
        """
        try:
            wrist = hand_landmarks.landmark[HAND_LANDMARKS['WRIST']]
            height, width = frame_shape[:2]
            x = int(wrist.x * width)
            y = int(wrist.y * height)
            return (x, y)
        except Exception as e:
            logger.debug(f"Error extracting hand center: {e}")
            return None
    
    def draw_landmarks(
        self,
        frame: np.ndarray,
        hand_landmarks: object
    ) -> np.ndarray:
        """
        Draw hand landmarks on frame.
        
        Args:
            frame: OpenCV frame
            hand_landmarks: MediaPipe hand landmarks object
            
        Returns:
            Frame with landmarks drawn
        """
        mp_drawing = mp.solutions.drawing_utils
        
        # Create a copy to draw on
        output_frame = frame.copy()
        
        # Draw landmarks
        mp_drawing.draw_landmarks(
            output_frame,
            hand_landmarks,
            self.mp_hands.HAND_CONNECTIONS,
            mp_drawing.DrawingSpec(
                color=(0, 255, 0),
                thickness=2,
                circle_radius=2
            ),
            mp_drawing.DrawingSpec(
                color=(255, 0, 0),
                thickness=2
            )
        )
        
        return output_frame
    
    def release(self):
        """Release resources."""
        if self.hands:
            self.hands.close()
            logger.info("Hand tracker released")
