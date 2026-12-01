Gestural Music Interface
=========================

A real-time gesture-controlled musical instrument using hand tracking and radial menu interaction.

## Features

- **Real-time Hand Tracking**: MediaPipe-based hand detection with sub-50ms latency
- **Radial Menu UI**: Circular interaction zones for chord/note selection
- **Low-Latency Audio**: Preloaded sound playback with polyphonic support
- **Smooth Gesture Processing**: Exponential smoothing and jitter reduction
- **State Machine Logic**: Enter/Hold/Exit interaction states with debouncing
- **Modular Architecture**: Clean separation of concerns for easy extension

## Quick Start

### Installation

1. Clone/download the project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running

```bash
python main.py
```

### Controls

- **Move hand**: Interact with radial menu sectors
- **Q**: Quit application
- **SPACE**: Toggle debug mode
- **M**: Cycle menu modes

## Project Structure

```
.
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
│
├── config_settings.py      # Configuration management
│
├── camera_manager.py       # Webcam input handling
├── hand_tracker.py         # MediaPipe hand detection
├── gesture_processor.py    # Smoothing and filtering
├── sector_detector.py      # Polar coordinate sector detection
├── state_machine.py        # Interaction state management
│
├── audio_engine.py         # Low-latency audio playback
│
├── renderer.py             # OpenCV UI rendering
│ 
└── utils.py                # Logging, FPS counter, math utilities
```

## Architecture Overview

### Pipeline Flow

```
Webcam Frame
    ↓
Hand Detection (MediaPipe)
    ↓
Finger Position Extraction
    ↓
Gesture Processing (Smoothing)
    ↓
Sector Detection (Polar Coordinates)
    ↓
State Machine (ENTER/HOLD/EXIT)
    ↓
Audio Triggering
    ↓
UI Rendering
```

### Core Components

#### 1. Camera Manager (`camera_manager.py`)
- Initializes webcam with optimized settings
- Handles frame capture and buffer management
- Targets <33ms frame latency (30 FPS)

#### 2. Hand Tracker (`hand_tracker.py`)
- MediaPipe Hands integration
- Extracts index fingertip position
- Provides hand landmark visualization

#### 3. Gesture Processor (`gesture_processor.py`)
- Implements three smoothing algorithms:
  - Moving average (simple, low CPU)
  - Exponential smoothing (responsive)
  - Kalman filter (advanced noise rejection)
- Detects motion velocity and smoothness
- Configurable jitter threshold

#### 4. Sector Detector (`sector_detector.py`)
- Converts Cartesian → Polar coordinates
- Determines active radial sector
- Supports configurable sector counts and radii
- Provides hysteresis for border stability

#### 5. State Machine (`state_machine.py`)
- Manages interaction states: IDLE → HOVERING → ACTIVE
- Events: ENTER, HOLD, EXIT
- Debouncing prevents rapid re-triggering
- Hover threshold filters false positives

#### 6. Audio Engine (`audio_engine.py`)
- Pygame mixer for low-latency playback
- Polyphonic support (up to 8 simultaneous sounds)
- Sound preloading for instant response
- Programmatic chord generation from frequencies

#### 7. Renderer (`renderer.py`)
- Draws radial menu with OpenCV
- Sector highlighting and glow effects
- FPS display and debug overlay
- Real-time finger position visualization

## Configuration

Edit `config_settings.py` to customize:

```python
# Camera settings
CameraConfig(
    device_id=0,
    width=1280,
    height=720,
    fps=30,
    flip_horizontal=True
)

# Hand tracking sensitivity
HandTrackingConfig(
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

# Gesture smoothing
GestureConfig(
    smoothing_type="exponential",
    exponential_alpha=0.6,
    jitter_threshold=5.0
)

# Menu appearance
UIConfig(
    num_sectors=8,
    menu_radius_inner=80,
    menu_radius_outer=280,
    sector_color_active=(0, 255, 200)
)

# Audio behavior
AudioConfig(
    sample_rate=44100,
    polyphonic_limit=8,
    volume=0.7
)
```

## Audio Setup

### Loading Sounds

```python
# Load WAV file for sector
audio_engine.load_sound(sector_id=0, audio_path='path/to/sound.wav')

# Generate chord from frequencies
audio_engine.load_chord(
    sector_id=1,
    note_frequencies=[261.63, 329.63, 392.00],
    duration_ms=200
)
```

### Built-in Chord Frequencies

See `Constants.CHORDS` in `utils.py` for predefined chords:
- C_MAJOR, D_MAJOR, E_MINOR, F_MAJOR, G_MAJOR, A_MINOR, B_MAJOR

## Performance Optimization

### Latency Targets

- **Hand Detection**: <16ms (MediaPipe optimized model)
- **Gesture Processing**: <5ms (smoothing pipeline)
- **Audio Playback**: <10ms (preloaded, priority channels)
- **Frame Rendering**: <15ms (OpenCV optimizations)
- **Total E2E Latency**: <50ms (real-time feel)

### Optimization Tips

1. **Reduce frame resolution**: Lower from 1280x720 to 640x480
2. **Decrease smoothing window**: Balance responsiveness vs. stability
3. **Limit sector count**: Fewer sectors = faster detection
4. **Single hand only**: Set `max_num_hands=1` in MediaPipe config
5. **Enable GPU acceleration**: Use OpenCV-CUDA for rendering

## Extending the System

### Add Custom Chords

```python
# In config or audio setup
custom_chord = [262, 330, 392]  # Frequencies in Hz
audio_engine.load_chord(sector_id=7, note_frequencies=custom_chord)
```

### Change Sector Count

```python
config = AppConfig()
config.ui.num_sectors = 12  # 30° per sector
app = GesturalMusicApp()
```

### Implement Custom Smoothing

Extend `GestureProcessor`:

```python
def _custom_filter(self):
    # Implement your algorithm
    pass
```

### Add Multi-hand Support

Set in `config.hand_tracking`:
```python
max_num_hands=2
```

Then process both hands in the main loop.

## Troubleshooting

### Poor hand detection
- Improve lighting conditions
- Increase `min_detection_confidence` (0.5-0.9)
- Check camera focus and clarity

### Jittery movement
- Increase `smoothing_window` (3-10)
- Use exponential smoothing instead of moving average
- Reduce `exponential_alpha` for more smoothing (0.3-0.5)

### Audio latency issues
- Verify pygame mixer initialized correctly
- Check system audio buffer size
- Ensure sounds are preloaded (check logs)

### FPS drops
- Reduce frame resolution
- Disable debug overlay
- Check CPU usage in system monitor

## Technical Notes

### Coordinate Systems

- **Webcam frame**: (0,0) at top-left, X increases right, Y increases down
- **Polar coordinates**: Angles 0-360°, 0° points right, 90° points up
- **Menu center**: Configurable, default (640, 360) for 1280x720

### State Transitions

```
IDLE
  ↓ (sector active)
HOVERING (wait N frames)
  ↓ (debounce passed)
ACTIVE
  ↓ (exit sector)
IDLE
```

### Audio Mixing

- Up to 8 simultaneous sounds (configurable)
- Each sound plays on dedicated channel
- Volume normalized to 0.7 (customizable)
- Pygame mixer reuses channels when limit reached

## Future Enhancements

- [ ] MIDI output support
- [ ] Multiple concurrent radial menus
- [ ] Gesture velocity detection
- [ ] Pinch/grab force sensing
- [ ] AR overlay rendering
- [ ] Network multiplayer
- [ ] Full DAW integration
- [ ] Custom gesture definitions

## License

MIT License - See LICENSE file for details

## Credits

Built with:
- MediaPipe (hand tracking)
- OpenCV (computer vision)
- Pygame (audio)
- NumPy (numerical computing)
