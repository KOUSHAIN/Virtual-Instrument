"""
State machine for managing gesture interaction states.
Implements ENTER/HOLD/EXIT logic with debouncing and hysteresis.
"""

import logging
import time
from typing import Optional, Tuple
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)

class GestureState(Enum):
    IDLE = "IDLE"
    HOVERING = "HOVERING"
    ACTIVE = "ACTIVE"

@dataclass
class StateMachineConfig:
    hover_threshold_frames: int = 3
    debounce_ms: int = 100
    hysteresis_radius: int = 10

class GestureStateMachine:
    def __init__(self, config: StateMachineConfig):
        self.config = config
        self.current_state = GestureState.IDLE
        self.previous_state = GestureState.IDLE
        
        # These are now tuples! ("wheel_name", sector_id)
        self.current_sector: Optional[Tuple[str, int]] = None
        self.previous_sector: Optional[Tuple[str, int]] = None
        
        self.hover_frame_count = 0
        self.last_trigger_time = 0
        logger.info("State machine initialized")
    
    def update(self, finger_pos: Optional[tuple], active_sector: Optional[Tuple[str, int]]) -> Optional[str]:
        self.previous_state = self.current_state
        self.previous_sector = self.current_sector
        current_time = time.time() * 1000
        
        self.current_sector = active_sector
        
        if active_sector is None:
            if self.current_state == GestureState.ACTIVE:
                self.current_state = GestureState.IDLE
                self.hover_frame_count = 0
                return 'EXIT'
            else:
                self.current_state = GestureState.IDLE
                self.hover_frame_count = 0
                return None
        
        if self.current_state == GestureState.IDLE:
            self.hover_frame_count += 1
            if self.hover_frame_count >= self.config.hover_threshold_frames:
                if self._check_debounce(current_time):
                    self.current_state = GestureState.ACTIVE
                    self.last_trigger_time = current_time
                    self.hover_frame_count = 0
                    return 'ENTER'
                    
        elif self.current_state == GestureState.HOVERING:
            self.hover_frame_count += 1
            if self.hover_frame_count >= self.config.hover_threshold_frames:
                if self._check_debounce(current_time):
                    self.current_state = GestureState.ACTIVE
                    self.last_trigger_time = current_time
                    self.hover_frame_count = 0
                    return 'ENTER'
                    
        elif self.current_state == GestureState.ACTIVE:
            if active_sector != self.previous_sector and self.previous_sector is not None:
                self.current_state = GestureState.IDLE
                self.hover_frame_count = 0
                return 'EXIT'
            else:
                return 'HOLD'
        
        return None
    
    def _check_debounce(self, current_time: float) -> bool:
        time_since_trigger = current_time - self.last_trigger_time
        return time_since_trigger >= self.config.debounce_ms
    
    def get_state(self) -> str:
        return self.current_state.value
    
    def get_active_sector(self) -> Optional[Tuple[str, int]]:
        if self.current_state == GestureState.ACTIVE:
            return self.current_sector
        return None