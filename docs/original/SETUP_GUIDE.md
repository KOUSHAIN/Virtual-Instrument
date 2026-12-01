"""
SETUP & INITIALIZATION GUIDE
Gestural Music Interface

This document provides complete setup instructions and example configurations.
"""

# ============================================================================
# INSTALLATION STEPS
# ============================================================================

"""
1. System Requirements:
   - Python 3.8+
   - Webcam (built-in or USB)
   - 4GB RAM minimum
   - Dual-core processor minimum

2. Installation:
   
   a. Create virtual environment (recommended):
      python3 -m venv venv
      source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   b. Install dependencies:
      pip install -r requirements.txt
   
   c. Verify installation:
      python -c "import cv2, mediapipe, pygame; print('OK')"

3. Run application:
   python main.py
"""


# ============================================================================
# CONFIGURATION EXAMPLES
# ============================================================================

# Example 1: Minimal Configuration
# Use for testing with basic settings

MINIMAL_CONFIG = {
    'camera': {
        'device_id': 0,
        'width': 640,      # Lower res for speed
        'height': 480,
        'fps': 30,
        'flip_horizontal': True
    },
    'hand_tracking': {
        'max_num_hands': 1,
        'min_detection_confidence': 0.7,
        'min_tracking_confidence': 0.5
    },
    'gesture': {
        'smoothing_window': 3,
        'smoothing_type': 'exponential',
        'exponential_alpha': 0.6
    },
    'audio': {
        'sample_rate': 44100,
        'polyphonic_limit': 4,
        'volume': 0.7
    },
    'ui': {
        'num_sectors': 6,
        'menu_radius_inner': 60,
        'menu_radius_outer': 220
    }
}


# Example 2: High Performance Configuration
# Optimized for low latency

PERFORMANCE_CONFIG = {
    'camera': {
        'device_id': 0,
        'width': 1280,
        'height': 720,
        'fps': 60,
        'flip_horizontal': True
    },
    'hand_tracking': {
        'max_num_hands': 1,
        'min_detection_confidence': 0.8,
        'min_tracking_confidence': 0.6
    },
    'gesture': {
        'smoothing_window': 5,
        'smoothing_type': 'exponential',
        'exponential_alpha': 0.7
    },
    'state_machine': {
        'hover_threshold_frames': 2,
        'debounce_ms': 50
    },
    'audio': {
        'sample_rate': 48000,
        'polyphonic_limit': 8,
        'volume': 0.8
    },
    'ui': {
        'num_sectors': 8,
        'menu_radius_inner': 80,
        'menu_radius_outer': 280,
        'glow_intensity': 10
    }
}


# Example 3: Music Production Configuration
# Optimized for musical expressiveness

MUSIC_CONFIG = {
    'camera': {
        'device_id': 0,
        'width': 1280,
        'height': 720,
        'fps': 30,
        'flip_horizontal': True
    },
    'hand_tracking': {
        'max_num_hands': 2,  # Support two-hand playing
        'min_detection_confidence': 0.75,
        'min_tracking_confidence': 0.6
    },
    'gesture': {
        'smoothing_window': 7,
        'smoothing_type': 'exponential',
        'exponential_alpha': 0.5  # Smoother movement
    },
    'state_machine': {
        'hover_threshold_frames': 3,
        'debounce_ms': 75
    },
    'audio': {
        'sample_rate': 48000,
        'polyphonic_limit': 16,  # More simultaneous notes
        'volume': 0.75
    },
    'ui': {
        'num_sectors': 12,  # Chromatic scale
        'menu_radius_inner': 100,
        'menu_radius_outer': 300,
        'glow_intensity': 12
    }
}


# ============================================================================
# AUDIO PRESET MAPPINGS
# ============================================================================

# Musical note to sector mapping
SECTOR_NOTES = {
    0: 'C',      # 261.63 Hz
    1: 'D',      # 293.66 Hz
    2: 'E',      # 329.63 Hz
    3: 'F',      # 349.23 Hz
    4: 'G',      # 391.99 Hz
    5: 'A',      # 440.00 Hz
    6: 'B',      # 493.88 Hz
    7: 'C_HIGH', # 523.25 Hz
}

# Chord mappings (frequency combinations)
SECTOR_CHORDS = {
    0: [261.63, 329.63, 392.00],    # C major (C E G)
    1: [293.66, 366.50, 440.00],    # D major (D F# A)
    2: [329.63, 392.00, 493.88],    # E minor (E G B)
    3: [349.23, 440.00, 523.25],    # F major (F A C)
    4: [392.00, 493.88, 587.33],    # G major (G B D)
    5: [440.00, 523.25, 659.25],    # A minor (A C E)
    6: [493.88, 587.33, 739.99],    # B major (B D# F#)
    7: [261.63, 392.00, 523.25],    # C power (C G C)
}


# ============================================================================
# INITIALIZATION CODE
# ============================================================================

"""
Example: Complete initialization with custom audio

from main import GesturalMusicApp
from config_settings import AppConfig, AudioConfig

# Create app with custom config
app = GesturalMusicApp()

# Load custom sounds
for sector_id, note_name in SECTOR_NOTES.items():
    # Load pre-recorded sample OR generate tone
    app.audio_engine.load_chord(
        sector_id=sector_id,
        note_frequencies=[SECTOR_CHORDS[sector_id]],
        duration_ms=200
    )

# Run application
app.run()
"""


# ============================================================================
# TUNING GUIDE
# ============================================================================

"""
GESTURE RESPONSIVENESS
=====================

Too Slow/Laggy:
  ↓
  - Reduce smoothing_window (3-5)
  - Increase exponential_alpha (0.7-0.9)
  - Reduce debounce_ms (50-75)

Too Jittery/Unstable:
  ↓
  - Increase smoothing_window (7-10)
  - Decrease exponential_alpha (0.3-0.5)
  - Use moving_average instead of exponential

Just Right:
  → smoothing_window: 5
  → exponential_alpha: 0.6
  → debounce_ms: 100


HAND DETECTION RELIABILITY
==========================

Missing detections:
  ↓
  - Improve lighting (natural light best)
  - Increase frame resolution (720p+)
  - Reduce min_detection_confidence (0.5-0.7)
  - Move closer to camera

False detections (non-hands):
  ↓
  - Increase min_detection_confidence (0.8+)
  - Reduce camera field of view
  - Better hand/background contrast

Tracking loss (jitter):
  ↓
  - Increase min_tracking_confidence
  - Improve frame rate (60 FPS if possible)
  - Enable additional smoothing


AUDIO TIMING
============

Delayed response:
  ↓
  - Reduce debounce_ms (minimum 50)
  - Check polyphonic_limit (should be 8+)
  - Ensure sounds are preloaded
  - Check system audio latency with:
      pygame.mixer.get_busy()

Crackling/glitching:
  ↓
  - Increase chunk_size (1024 → 2048)
  - Reduce polyphonic_limit
  - Close background applications
  - Check CPU usage


MENU DESIGN
===========

Sectors too small (hard to hit):
  ↓
  - Increase num_sectors (8 → 6)
  - Increase outer_radius (280 → 320)
  - Add hysteresis_radius (5-15 pixels)

Sectors too large (imprecise):
  ↓
  - Decrease num_sectors (8 → 12)
  - Increase inner_radius (80 → 120)

Dead zone too small:
  ↓
  - Increase menu_radius_inner (80 → 120)
  - Prevents accidental triggering near center
"""


# ============================================================================
# TESTING & DEBUGGING
# ============================================================================

"""
Debug Mode:
  Press SPACE while running to toggle debug overlay
  Shows: active sector, hover sector, finger position

Performance Monitoring:
  - Watch FPS counter (should be 30+)
  - Check "Frame Time" in debug mode
  - Use system monitor for CPU/GPU usage

Hand Detection Testing:
  1. Run with debug mode enabled
  2. Slowly move hand across screen
  3. Verify smooth finger tracking (green dot)
  4. Check for detection gaps

Sector Detection Testing:
  1. Hover over each sector
  2. Verify correct sector highlights
  3. Check boundaries are precise
  4. Test diagonal movements

Audio Triggering Testing:
  1. Hover over each sector
  2. Listen for clear note/chord
  3. Check for delayed response
  4. Verify no audio dropouts

Latency Measurement:
  - Use a stopwatch app
  - Record: hand move → audio heard
  - Target: <100ms total latency
"""


# ============================================================================
# COMMON ISSUES & SOLUTIONS
# ============================================================================

SOLUTIONS = {
    'Camera not found': [
        'Check device_id (try 0, 1, 2...)',
        'Verify camera permissions',
        'Test with: python -c "import cv2; cv2.VideoCapture(0).isOpened()"'
    ],
    
    'No hand detection': [
        'Improve lighting (bright, uniform)',
        'Ensure hand is fully visible',
        'Reduce min_detection_confidence (0.5-0.6)',
        'Move closer to camera',
        'Check camera FOV'
    ],
    
    'High CPU usage': [
        'Reduce frame resolution (1280x720 → 640x480)',
        'Decrease frame rate (30 FPS instead of 60)',
        'Reduce smoothing_window',
        'Disable debug mode'
    ],
    
    'Audio not playing': [
        'Check system volume',
        'Verify pygame mixer initialized: python -c "import pygame; pygame.mixer.init()"',
        'Check sound file exists',
        'Try different audio backend in config'
    ],
    
    'Latency issues': [
        'Reduce debounce_ms to 50',
        'Use exponential smoothing (fastest)',
        'Enable hardware acceleration if available',
        'Close background applications',
        'Use dedicated audio interface if possible'
    ]
}


# ============================================================================
# PERFORMANCE BENCHMARKS
# ============================================================================

"""
Target Metrics (on modern hardware):

Hand Detection:     12-18 ms
Gesture Processing: 3-5 ms
Sector Detection:   1-2 ms
State Machine:      <1 ms
Audio Playback:     <1 ms (preloaded)
Rendering:          8-12 ms
─────────────────────────────
Total E2E Latency:  ~40-50 ms    ✓ Real-time feel

Frame Rate:         30-60 FPS    ✓ Smooth tracking
CPU Usage:          15-30%       ✓ Efficient
Memory Usage:       200-300 MB   ✓ Reasonable


Expected on Entry-Level Hardware (2GB RAM):
- FPS may drop to 20-25
- Disable debug rendering
- Use lower resolution
- Reduce polyphonic_limit to 4
"""


# ============================================================================
# NEXT STEPS
# ============================================================================

"""
After successful setup:

1. Customize audio:
   - Load custom WAV files for each sector
   - Or generate chords from different frequencies
   
2. Optimize for your hardware:
   - Run performance benchmarks
   - Adjust config based on results
   - Document your settings
   
3. Extend functionality:
   - Add MIDI output
   - Implement multi-hand interaction
   - Create custom gestures
   - Build preset system
   
4. Integrate with DAW:
   - Use MIDI bridge for Ableton/FL Studio
   - Route audio to external processing
   - Create OSC communication protocol

See README.md for full feature documentation.
"""
