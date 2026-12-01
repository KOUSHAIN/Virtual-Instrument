#!/usr/bin/env python3
"""
Gesture-Controlled Musical Interface
A real-time hand gesture tracking system for playing music through a radial menu interface.
"""

import cv2
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from config_settings import AppConfig
from camera_manager import CameraManager
from hand_tracker import HandTracker
from gesture_processor import GestureProcessor
from state_machine import GestureStateMachine
from audio_engine import AudioEngine
from renderer import Renderer
from utils import setup_logger, FPSCounter
from scale_manager import ScaleManager
from sector_detector import SectorDetector, SectorDetectionConfig

logger = setup_logger(__name__)

class GesturalMusicApp:
    def __init__(self):
        self.config = AppConfig()
        
        self.camera = CameraManager(self.config.camera)
        self.hand_tracker = HandTracker(self.config.hand_tracking)
        
        # --- Create TWO independent smoothing brains for two hands ---
        self.gesture_left = GestureProcessor(self.config.gesture)
        self.gesture_right = GestureProcessor(self.config.gesture)
        
        # --- Create TWO independent state machines for the two wheels ---
        self.state_machine_left = GestureStateMachine(self.config.state_machine)
        self.state_machine_right = GestureStateMachine(self.config.state_machine)
        
        self.audio_engine = AudioEngine(self.config.audio)
        
        # Dual wheel detector setup
        sector_config = SectorDetectionConfig(
            inner_radius_left=self.config.ui.menu_radius_inner_left,
            outer_radius_left=self.config.ui.menu_radius_outer_left,
            inner_radius_right=self.config.ui.menu_radius_inner_right,
            outer_radius_right=self.config.ui.menu_radius_outer_right,
            num_sectors_left=self.config.ui.num_sectors_left,
            num_sectors_right=self.config.ui.num_sectors_right,
            center_left=self.config.ui.center_left,
            center_right=self.config.ui.center_right,
            slider_x=self.config.ui.slider_x,
            slider_y=self.config.ui.slider_y,
            slider_width=self.config.ui.slider_width,
            slider_height=self.config.ui.slider_height
        )
        self.sector_detector = SectorDetector(sector_config)
        self.scale_manager = ScaleManager()
        self.renderer = Renderer(self.config.ui, self.scale_manager)
        
        # Global state for the Latching/Drone logic
        self.current_root = 0     # Defaults to C (Index 0)
        self.current_quality = 0  # Defaults to maj (Index 0)
        self.current_octave = 4   # Default to C4
        self.is_playing = True
        self.octave_menu_open = False
        self.mouse_pos = (0, 0)
        
        # Preload 280 chords and trigger the first one
        self.audio_engine.preload_all_chords(self.scale_manager, octaves=[2, 3, 4, 5, 6])
        self.audio_engine.trigger_chord(self.current_root, self.current_quality, self.current_octave)
        
        self.fps_counter = FPSCounter()
        self.running = True
        self.debug_mode = False

        # We MUST create the named window BEFORE setting the mouse callback
        cv2.namedWindow('Gestural Music Interface')
        cv2.setMouseCallback('Gestural Music Interface', self.mouse_callback)

        logger.info("Application initialized successfully")

    def process_frame(self, frame):
        hand_results = self.hand_tracker.process(frame)
        
        finger_left = None
        finger_right = None
        
        # 1. TRUE DUAL HAND TRACKING (Spatial Division)
        if hand_results.multi_hand_landmarks:
            for hand_landmarks in hand_results.multi_hand_landmarks:
                raw_pos = self.hand_tracker.get_index_finger_tip(hand_landmarks, frame.shape)
                if raw_pos is None: continue
                
                # If x-coordinate is on the left half of the screen, assign to left wheel processing
                if raw_pos[0] < frame.shape[1] // 2:
                    finger_left = self.gesture_left.process(raw_pos)
                else: 
                    # Right half of screen
                    finger_right = self.gesture_right.process(raw_pos)

        # 2. DETECT SECTORS INDEPENDENTLY
        sector_left = self.sector_detector.detect_sector(finger_left) if finger_left else None
        sector_right = self.sector_detector.detect_sector(finger_right) if finger_right else None
        
        # 3. UPDATE STATE MACHINES
        event_l = self.state_machine_left.update(finger_left, sector_left)
        event_r = self.state_machine_right.update(finger_right, sector_right)
        
        chord_changed = False
        
        # 4. LATCHING LOGIC (Roots - Left Wheel)
        # We only care when a NEW sector is ENTERED. We ignore EXIT events to keep it droning.
        if event_l == 'ENTER':
            active_l = self.state_machine_left.get_active_sector()
            if active_l:
                wheel_type, sector_idx = active_l
                if wheel_type == "scale_wheel" and sector_idx != self.current_root:
                    self.current_root = sector_idx
                    chord_changed = True

        # 5. LATCHING LOGIC (Qualities - Right Wheel)
        if event_r == 'ENTER':
            active_r = self.state_machine_right.get_active_sector()
            if active_r:
                wheel_type, sector_idx = active_r
                if wheel_type == "note_wheel" and sector_idx != self.current_quality:
                    self.current_quality = sector_idx
                    chord_changed = True
                
        # 6. TRIGGER AUDIO IF STATE CHANGED
        if chord_changed and self.is_playing:
            self.audio_engine.trigger_chord(self.current_root, self.current_quality, self.current_octave)

        # 7. RENDER UI
        processed_frame = self.renderer.render(
            frame=frame,
            finger_pos_left=finger_left,
            finger_pos_right=finger_right,
            active_l=self.state_machine_left.get_active_sector(),
            active_r=self.state_machine_right.get_active_sector(),
            fps=self.fps_counter.get_fps(),
            current_root=self.scale_manager.ROOT_NOTES[self.current_root],
            current_quality=self.scale_manager.QUALITIES[self.current_quality]
        )

        self.renderer.draw_bottom_controls(
            processed_frame,
            self.current_octave,
            self.octave_menu_open,
            self.mouse_pos,
            self.is_playing
        )
        
        return processed_frame, (finger_left, finger_right)
    
    def mouse_callback(self, event, x, y, flags, param):
        self.mouse_pos = (x, y)
        
        if event == cv2.EVENT_LBUTTONDOWN:
            px = self.config.ui.play_btn_x
            py = self.config.ui.play_btn_y
            pw = self.config.ui.play_btn_width
            ph = self.config.ui.play_btn_height
            if px <= x <= px + pw and py <= y <= py + ph:
                self.is_playing = not self.is_playing
                if not self.is_playing:
                    self.audio_engine.stop_all()
                else:
                    self.audio_engine.trigger_chord(self.current_root, self.current_quality, self.current_octave)
                return

            ox = self.config.ui.octave_btn_x
            oy = self.config.ui.octave_btn_y
            ow = self.config.ui.octave_btn_width
            oh = self.config.ui.octave_btn_height
            if ox <= x <= ox + ow and oy <= y <= oy + oh:
                self.octave_menu_open = not self.octave_menu_open
                return
                
            if self.octave_menu_open:
                octaves = [2, 3, 4, 5, 6]
                for i, oct_val in enumerate(octaves):
                    item_y = oy - ((len(octaves) - i) * oh)
                    if ox <= x <= ox + ow and item_y <= y <= item_y + oh:
                        self.current_octave = oct_val
                        self.octave_menu_open = False
                        logger.info(f"Octave changed to C{self.current_octave}")
                        if self.is_playing:
                            self.audio_engine.trigger_chord(self.current_root, self.current_quality, self.current_octave)
                        return
            self.octave_menu_open = False

    def handle_input(self):
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            self.running = False
        elif key == ord(' '):
            self.debug_mode = not self.debug_mode
    
    def run(self):
        try:
            while self.running:
                ret, frame = self.camera.read()
                if not ret:
                    break
                
                processed_frame, _ = self.process_frame(frame)
                self.fps_counter.update()
                
                cv2.imshow('Gestural Music Interface', processed_frame)
                self.handle_input()
                
        except KeyboardInterrupt:
            logger.info("Application interrupted")
        finally:
            self.cleanup()
    
    def cleanup(self):
        self.camera.release()
        self.audio_engine.cleanup()
        cv2.destroyAllWindows()

if __name__ == '__main__':
    app = GesturalMusicApp()
    app.run()