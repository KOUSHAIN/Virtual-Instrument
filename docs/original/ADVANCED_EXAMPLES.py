"""
ADVANCED IMPLEMENTATION EXAMPLES
Gestural Music Interface - Extension Patterns

This module demonstrates advanced usage patterns and extension points.
"""


# ============================================================================
# EXAMPLE 1: CUSTOM AUDIO GENERATION
# ============================================================================

def create_synth_sounds():
    """
    Generate synthetic sounds instead of loading WAV files.
    Useful for quick prototyping without audio files.
    """
    from audio_engine import AudioEngine
    from config_settings import AudioConfig
    import numpy as np
    
    config = AudioConfig()
    audio = AudioEngine(config)
    
    # Define notes and their frequencies
    notes = {
        0: 262,    # C
        1: 294,    # D
        2: 330,    # E
        3: 349,    # F
        4: 392,    # G
        5: 440,    # A
        6: 494,    # B
        7: 523,    # C (high)
    }
    
    # Load each note as synthesized sine wave
    for sector_id, frequency in notes.items():
        audio.load_chord(
            sector_id=sector_id,
            note_frequencies=[frequency],
            duration_ms=150
        )
    
    return audio


# ============================================================================
# EXAMPLE 2: MULTI-HAND GESTURE SUPPORT
# ============================================================================

class MultiHandController:
    """
    Extends system to support two-hand interaction.
    Left hand: rhythm/drums
    Right hand: melody/chords
    """
    
    def __init__(self, app):
        self.app = app
        self.left_hand_state = None
        self.right_hand_state = None
        self.hand_sides = {}  # Track which hand is which
    
    def process_frame(self, frame):
        """
        Process frame with multiple hand tracking.
        """
        hand_results = self.app.hand_tracker.process(frame)
        
        if not hand_results.multi_hand_landmarks:
            return
        
        # Process each detected hand
        for hand_idx, hand_landmarks in enumerate(hand_results.multi_hand_landmarks):
            # Get hand chirality (left/right)
            hand_side = hand_results.multi_handedness[hand_idx].classification[0].label
            
            # Get finger position
            finger_pos = self.app.hand_tracker.get_index_finger_tip(
                hand_landmarks,
                frame.shape
            )
            
            if finger_pos is None:
                continue
            
            # Process separately for each hand
            if hand_side == 'Left':
                self._process_left_hand(finger_pos, frame)
            else:
                self._process_right_hand(finger_pos, frame)
    
    def _process_left_hand(self, position, frame):
        """Process left hand (rhythm)."""
        # Left half of screen triggers drum sounds
        if position[0] < frame.shape[1] // 2:
            sector = self.app.renderer.radial_menu.detect_sector(position)
            # Map to percussion samples
            self.app.audio_engine.trigger_sector(sector if sector else 0)
    
    def _process_right_hand(self, position, frame):
        """Process right hand (melody)."""
        # Right half of screen triggers melodic sounds
        if position[0] >= frame.shape[1] // 2:
            sector = self.app.renderer.radial_menu.detect_sector(position)
            self.app.audio_engine.trigger_sector(sector if sector else 4)


# ============================================================================
# EXAMPLE 3: GESTURE VELOCITY-BASED EFFECTS
# ============================================================================

class VelocitySensitiveController:
    """
    Add velocity sensing to control volume/effects based on hand speed.
    """
    
    def __init__(self, app):
        self.app = app
        self.velocity_history = []
        self.max_velocity = 100
    
    def get_velocity_normalized(self):
        """
        Get normalized velocity (0-1) from gesture processor.
        """
        velocity = self.app.gesture_processor.get_velocity()
        if velocity is None:
            return 0.0
        
        # Calculate magnitude
        mag = (velocity[0]**2 + velocity[1]**2)**0.5
        normalized = min(mag / self.max_velocity, 1.0)
        return normalized
    
    def apply_velocity_effects(self, sector_id):
        """
        Modulate audio based on velocity.
        """
        velocity = self.get_velocity_normalized()
        
        # Map velocity to volume
        volume = 0.3 + 0.7 * velocity  # 0.3-1.0
        self.app.audio_engine.set_volume(volume)
        
        # Could also apply effects:
        # - Filter cutoff based on velocity
        # - Reverb wet/dry based on velocity
        # - Pitch bend based on direction


# ============================================================================
# EXAMPLE 4: GESTURE RECORDING & PLAYBACK
# ============================================================================

class GestureRecorder:
    """
    Record hand gestures and play them back.
    Enables looping and layering.
    """
    
    def __init__(self):
        self.recording = False
        self.frames = []
        self.playback_index = 0
        self.playback_speed = 1.0
    
    def start_recording(self):
        """Start recording gesture."""
        self.frames = []
        self.recording = True
        print("Recording started...")
    
    def record_frame(self, finger_pos, active_sector):
        """Record a frame of gesture data."""
        if self.recording:
            self.frames.append({
                'pos': finger_pos,
                'sector': active_sector,
                'time': time.time()
            })
    
    def stop_recording(self):
        """Stop recording."""
        self.recording = False
        duration = self.frames[-1]['time'] - self.frames[0]['time']
        print(f"Recording stopped. Duration: {duration:.2f}s, Frames: {len(self.frames)}")
    
    def play_back(self, app):
        """Play back recorded gesture."""
        if not self.frames:
            return
        
        start_time = time.time()
        
        while self.playback_index < len(self.frames):
            frame_data = self.frames[self.playback_index]
            elapsed = (time.time() - start_time) * self.playback_speed
            
            # Find frame at current playback time
            frame_time = frame_data['time'] - self.frames[0]['time']
            
            if elapsed >= frame_time:
                # Trigger audio for this frame
                if frame_data['sector'] is not None:
                    app.audio_engine.trigger_sector(frame_data['sector'])
                self.playback_index += 1
            else:
                break


# ============================================================================
# EXAMPLE 5: PRESET SYSTEM
# ============================================================================

class PresetManager:
    """
    Save and load application presets.
    """
    
    def __init__(self, app):
        self.app = app
        self.presets = {}
    
    def save_preset(self, name: str):
        """Save current configuration as preset."""
        preset = {
            'config': {
                'gesture': self.app.config.gesture.__dict__,
                'ui': self.app.config.ui.__dict__,
                'audio': self.app.config.audio.__dict__,
                'state_machine': self.app.config.state_machine.__dict__,
            },
            'sounds': {
                sector_id: self.app.audio_engine.sound_map.get(sector_id)
                for sector_id in range(self.app.config.ui.num_sectors)
            },
            'timestamp': time.time()
        }
        
        self.presets[name] = preset
        print(f"Preset '{name}' saved")
    
    def load_preset(self, name: str):
        """Load preset configuration."""
        if name not in self.presets:
            print(f"Preset '{name}' not found")
            return
        
        preset = self.presets[name]
        
        # Restore configuration
        for key, value in preset['config']['gesture'].items():
            setattr(self.app.config.gesture, key, value)
        
        # Restore UI config
        for key, value in preset['config']['ui'].items():
            setattr(self.app.config.ui, key, value)
        
        print(f"Preset '{name}' loaded")
    
    def list_presets(self):
        """List available presets."""
        return list(self.presets.keys())


# ============================================================================
# EXAMPLE 6: CUSTOM STATE MACHINE
# ============================================================================

class AdvancedStateMachine:
    """
    Extended state machine with custom transitions and actions.
    """
    
    def __init__(self, app):
        self.app = app
        self.state_stack = []
        self.callbacks = {
            'on_enter': {},
            'on_hold': {},
            'on_exit': {}
        }
    
    def register_callback(self, event: str, sector_id: int, callback):
        """
        Register callback for state transitions.
        
        Args:
            event: 'on_enter', 'on_hold', 'on_exit'
            sector_id: Sector to watch
            callback: Function to call
        """
        if sector_id not in self.callbacks[event]:
            self.callbacks[event][sector_id] = []
        
        self.callbacks[event][sector_id].append(callback)
    
    def trigger_callbacks(self, event: str, sector_id: int):
        """Trigger registered callbacks."""
        if sector_id in self.callbacks.get(event, {}):
            for callback in self.callbacks[event][sector_id]:
                callback(sector_id)


# ============================================================================
# EXAMPLE 7: MIDI OUTPUT SUPPORT
# ============================================================================

class MIDIOutputBridge:
    """
    Bridge gesture input to MIDI output for DAW integration.
    """
    
    def __init__(self, app, midi_port=0):
        """
        Initialize MIDI bridge.
        
        Args:
            app: GesturalMusicApp instance
            midi_port: MIDI output port number
        """
        self.app = app
        self.midi_port = midi_port
        
        try:
            import rtmidi
            self.midiout = rtmidi.MidiOut()
            self.midiout.openPort(midi_port)
            print(f"MIDI output opened on port {midi_port}")
        except ImportError:
            print("python-rtmidi not installed. Install with: pip install python-rtmidi")
            self.midiout = None
    
    def trigger_midi_note(self, midi_note: int, velocity: int = 100, channel: int = 0):
        """
        Trigger MIDI note on.
        
        Args:
            midi_note: MIDI note number (0-127)
            velocity: Note velocity (0-127)
            channel: MIDI channel (0-15)
        """
        if not self.midiout:
            return
        
        # Note on message
        message = [0x90 + channel, midi_note, velocity]
        self.midiout.send_message(message)
    
    def release_midi_note(self, midi_note: int, velocity: int = 0, channel: int = 0):
        """
        Trigger MIDI note off.
        """
        if not self.midiout:
            return
        
        # Note off message
        message = [0x80 + channel, midi_note, velocity]
        self.midiout.send_message(message)
    
    def cleanup(self):
        """Close MIDI port."""
        if self.midiout:
            del self.midiout
            print("MIDI output closed")


# ============================================================================
# EXAMPLE 8: PERFORMANCE PROFILING
# ============================================================================

class PerformanceProfiler:
    """
    Profile application performance and identify bottlenecks.
    """
    
    def __init__(self):
        self.timings = {}
        self.sample_count = 0
    
    def start_timer(self, name: str):
        """Start timing a section."""
        import time
        self.timings[name] = {
            'start': time.time(),
            'samples': []
        }
    
    def end_timer(self, name: str):
        """End timing and record result."""
        import time
        if name not in self.timings:
            return
        
        elapsed = (time.time() - self.timings[name]['start']) * 1000  # ms
        self.timings[name]['samples'].append(elapsed)
    
    def get_stats(self, name: str) -> dict:
        """Get timing statistics."""
        if name not in self.timings or not self.timings[name]['samples']:
            return {}
        
        samples = self.timings[name]['samples']
        return {
            'min': min(samples),
            'max': max(samples),
            'avg': sum(samples) / len(samples),
            'count': len(samples)
        }
    
    def report(self):
        """Print performance report."""
        print("\n" + "="*50)
        print("PERFORMANCE PROFILE")
        print("="*50)
        
        for name in sorted(self.timings.keys()):
            stats = self.get_stats(name)
            if stats:
                print(
                    f"{name:30} | "
                    f"Avg: {stats['avg']:6.2f}ms | "
                    f"Min: {stats['min']:6.2f}ms | "
                    f"Max: {stats['max']:6.2f}ms"
                )


# ============================================================================
# EXAMPLE 9: INTEGRATION EXAMPLE
# ============================================================================

def main_advanced():
    """
    Example: Complete advanced setup with extensions.
    """
    from main import GesturalMusicApp
    from config_settings import AppConfig
    
    # Initialize app
    app = GesturalMusicApp()
    
    # Add extensions
    multi_hand = MultiHandController(app)
    velocity = VelocitySensitiveController(app)
    recorder = GestureRecorder()
    presets = PresetManager(app)
    profiler = PerformanceProfiler()
    
    # Setup MIDI output (optional)
    try:
        midi = MIDIOutputBridge(app, midi_port=0)
    except:
        midi = None
    
    # Save preset
    presets.save_preset("default")
    
    # Main loop with profiling
    while app.running:
        # Profile each stage
        profiler.start_timer("frame_capture")
        ret, frame = app.camera.read()
        profiler.end_timer("frame_capture")
        
        if not ret:
            break
        
        # Hand tracking
        profiler.start_timer("hand_tracking")
        hand_results = app.hand_tracker.process(frame)
        profiler.end_timer("hand_tracking")
        
        if hand_results.multi_hand_landmarks:
            finger_pos = app.hand_tracker.get_index_finger_tip(
                hand_results.multi_hand_landmarks[0],
                frame.shape
            )
            
            # Gesture processing
            profiler.start_timer("gesture_processing")
            filtered_pos = app.gesture_processor.process(finger_pos)
            profiler.end_timer("gesture_processing")
            
            # Record if recording
            recorder.record_frame(filtered_pos, None)
            
            # Get velocity
            velocity.apply_velocity_effects(0)
        
        profiler.start_timer("rendering")
        processed_frame = app.renderer.render(
            frame, finger_pos, None, app.fps_counter.get_fps()
        )
        profiler.end_timer("rendering")
        
        # Display
        import cv2
        cv2.imshow('Advanced Demo', processed_frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('r'):
            if not recorder.recording:
                recorder.start_recording()
            else:
                recorder.stop_recording()
    
    # Print performance report
    profiler.report()
    
    # Cleanup
    app.cleanup()
    if midi:
        midi.cleanup()


if __name__ == '__main__':
    main_advanced()
