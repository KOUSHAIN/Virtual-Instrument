"""
Application configuration settings.
Centralized config for all system components.
"""

from dataclasses import dataclass, field
from typing import Dict, List
import json
from pathlib import Path


@dataclass
class CameraConfig:
    device_id: int = 0
    width: int = 1280
    height: int = 720
    fps: int = 30
    flip_horizontal: bool = True

@dataclass
class HandTrackingConfig:
    static_image_mode: bool = False
    max_num_hands: int = 2
    min_detection_confidence: float = 0.7
    min_tracking_confidence: float = 0.5

@dataclass
class GestureConfig:
    smoothing_window: int = 5
    smoothing_type: str = "exponential"
    exponential_alpha: float = 0.6
    jitter_threshold: float = 5.0

@dataclass
class StateMachineConfig:
    hover_threshold_frames: int = 3
    debounce_ms: int = 100
    hysteresis_radius: int = 10

@dataclass
class AudioConfig:
    sample_rate: int = 44100
    chunk_size: int = 1024
    channels: int = 2
    backend: str = "pygame"
    preload_all: bool = True
    polyphonic_limit: int = 8
    volume: float = 0.7

@dataclass
class UIConfig:
    """UI rendering settings."""
    # menu_radius_inner: int = 90
    # menu_radius_outer: int = 260
    
    # Decoupled Radii for Different Sized Wheels!
    menu_radius_inner_left: int = 80
    menu_radius_outer_left: int = 220
    
    menu_radius_inner_right: int = 70
    menu_radius_outer_right: int = 280
    
    # Dual Wheel Centers
    center_left: tuple = (280, 360)   
    center_right: tuple = (980, 360)  
    
    # --- ADD SLIDER CONFIG HERE ---
    slider_x: int = 440         # Centers it horizontally (assuming 1280 screen width)
    slider_y: int = 40          # Top of the screen
    slider_width: int = 400     # Length of the slider
    slider_height: int = 30     # Thickness of the slider
    slider_color_bg: tuple = (50, 50, 70)
    slider_color_fg: tuple = (0, 255, 200)

    # Octave Dropdown Settings
    octave_btn_width: int = 120
    octave_btn_height: int = 40
    octave_btn_x: int = 560
    octave_btn_y: int = 650

    # Play/Stop Button Settings (placed right next to the octave button)
    play_btn_width: int = 80
    play_btn_height: int = 40
    play_btn_x: int = 690
    play_btn_y: int = 650

    color_btn_bg: tuple = (40, 40, 50)
    color_btn_hover: tuple = (80, 80, 100)
    color_btn_text: tuple = (255, 255, 255)

    color_play: tuple = (50, 200, 50)
    color_stop: tuple = (50, 50, 200)
    # ------------------------------
    
    # Decoupled Sector Counts!
    num_sectors_left: int = 7  # <-- EXPANDED TO FULL 12 NOTES
    num_sectors_right: int = 8
    
    # Base Sector Colors (OpenCV uses BGR, not RGB!)
    color_left_1: tuple = (34, 47, 92)    # Hex #5c2f22
    color_left_2: tuple = (86, 56, 157)   # Hex #9d3856
    # color_right_1: tuple = (138, 117, 122)# Hex #7a758a
    # color_right_2: tuple = (156, 157, 156)# Hex #9c9d9c
    color_diminished: tuple = (122, 24, 30) # Hex #1e187a
    
    # color_left_1: tuple = (13, 151, 88)      # Hex #58970d
    # color_left_2: tuple = (20, 152, 166)     # Hex #a69814
    color_right_1: tuple = (128, 131, 124)   # Hex #7c8380
    color_right_2: tuple = (81, 83, 78)      # Hex #4e5351
    # color_diminished: tuple = (146, 113, 62) # Hex #3e7192
    
    # Interactive Colors
    sector_color_active: tuple = (0, 255, 200)
    sector_color_hover: tuple = (100, 200, 255)
    sector_color_inactive: tuple = (50, 50, 70)
    
    glow_intensity: int = 8
    animation_duration_ms: int = 150
    show_fps: bool = True
    show_debug: bool = False
    use_dual_wheel: bool = True 
    use_harmonium_sounds: bool = True

@dataclass
class AppConfig:
    camera: CameraConfig = field(default_factory=CameraConfig)
    hand_tracking: HandTrackingConfig = field(default_factory=HandTrackingConfig)
    gesture: GestureConfig = field(default_factory=GestureConfig)
    state_machine: StateMachineConfig = field(default_factory=StateMachineConfig)
    audio: AudioConfig = field(default_factory=AudioConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    
    def load_from_file(self, config_path: str):
        with open(config_path, 'r') as f:
            config_dict = json.load(f)
        for key, value in config_dict.items():
            if hasattr(self, key) and isinstance(value, dict):
                attr = getattr(self, key)
                for sub_key, sub_value in value.items():
                    if hasattr(attr, sub_key):
                        setattr(attr, sub_key, sub_value)
    
    def save_to_file(self, config_path: str):
        config_dict = {
            'camera': self.camera.__dict__,
            'hand_tracking': self.hand_tracking.__dict__,
            'gesture': self.gesture.__dict__,
            'state_machine': self.state_machine.__dict__,
            'audio': self.audio.__dict__,
            'ui': self.ui.__dict__,
        }
        Path(config_path).parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, 'w') as f:
            json.dump(config_dict, f, indent=2)

