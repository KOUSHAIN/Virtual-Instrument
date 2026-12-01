ARCHITECTURE OVERVIEW
Gestural Music Interface

==============================================
SYSTEM DESIGN
==============================================

The Gestural Music Interface is a real-time gesture-controlled synthesizer
built on a modular pipeline architecture. Each component handles a specific
responsibility with minimal coupling.

INPUT → PROCESSING → OUTPUT

Input:  Webcam frames
  ↓
Processing: Hand tracking → Gesture filtering → State machine
  ↓
Output: Audio playback + Visual feedback


==============================================
CORE PIPELINE STAGES
==============================================

1. CAMERA ACQUISITION
   ├─ Purpose: Capture real-time video frames
   ├─ Component: CameraManager
   ├─ Latency Target: <33ms (30 FPS)
   └─ Key Optimization: Buffer size = 1 (minimal buffering)

2. HAND DETECTION
   ├─ Purpose: Locate hands and extract landmarks
   ├─ Component: HandTracker (MediaPipe Hands)
   ├─ Latency Target: 12-18ms
   └─ Key Optimization: Lightweight model, single hand mode

3. FINGER EXTRACTION
   ├─ Purpose: Get index fingertip position from landmarks
   ├─ Component: HandTracker.get_index_finger_tip()
   ├─ Latency Target: <1ms
   └─ Key Optimization: Direct landmark access, no heavy computation

4. GESTURE SMOOTHING
   ├─ Purpose: Reduce jitter and noise in position data
   ├─ Component: GestureProcessor
   ├─ Latency Target: 3-5ms
   └─ Algorithms:
       - Moving Average: Low latency, moderate smoothing
       - Exponential: Responsive, balanced smoothing
       - Kalman: Advanced filtering, higher CPU cost

5. SECTOR DETECTION
   ├─ Purpose: Map 2D position to radial menu sector
   ├─ Component: SectorDetector (or RadialMenu)
   ├─ Latency Target: 1-2ms
   ├─ Algorithm: Cartesian → Polar coordinates
   └─ Implementation:
       - Calculate distance from center (inner/outer radius check)
       - Calculate angle (atan2)
       - Map to sector index

6. STATE MACHINE
   ├─ Purpose: Track interaction states (IDLE → HOVERING → ACTIVE)
   ├─ Component: GestureStateMachine
   ├─ Latency Target: <1ms
   └─ Key Features:
       - Debounce to prevent rapid re-triggering
       - Hover threshold for stability
       - Transition events (ENTER, HOLD, EXIT)

7. AUDIO TRIGGERING
   ├─ Purpose: Play sounds based on active sector
   ├─ Component: AudioEngine
   ├─ Latency Target: <1ms (preloaded)
   └─ Features:
       - Polyphonic playback (8 channels default)
       - Preloaded sounds in memory
       - Channel management for low latency

8. RENDERING
   ├─ Purpose: Draw UI and visual feedback
   ├─ Component: Renderer
   ├─ Latency Target: 8-12ms
   └─ Elements:
       - Radial menu sectors with state colors
       - Glow effects for active sectors
       - Finger position tracking dot
       - FPS display


==============================================
COORDINATE SYSTEMS
==============================================

WEBCAM FRAME COORDINATES
  Origin: (0, 0) at top-left
  X-axis: increases rightward
  Y-axis: increases downward
  Range: (0-width, 0-height)
  
  Example (1280x720):
    (0,0) -------- (1280,0)
      |              |
      |    image     |
      |              |
  (0,720) -------- (1280,720)

POLAR COORDINATES (Menu)
  Center: Configurable (default: 640, 360)
  Radius: Distance from center
  Angle: 0-360°, measured counter-clockwise from right
  
  Reference:
    90° (up)
      |
    180° - 0° (right)
      |
    270° (down)

CONVERSION FORMULA
  Cartesian to Polar:
    r = sqrt(dx² + dy²)
    θ = atan2(-dy, dx) [note: -dy because Y increases downward]
  
  Polar to Cartesian:
    x = center_x + r * cos(θ)
    y = center_y - r * sin(θ) [note: -sin because Y inverted]


==============================================
STATE MACHINE DIAGRAM
==============================================

    ┌─────────────────────────────────────┐
    │            IDLE STATE               │
    │  (No hand or outside menu radius)  │
    └─────────────────────────────────────┘
           ↓ (hand enters sector)
    ┌─────────────────────────────────────┐
    │         HOVERING STATE              │
    │  (Over sector, waiting for trigger) │
    │  (hover_threshold_frames count)     │
    └─────────────────────────────────────┘
           ↓ (hover threshold reached + debounce)
    ┌─────────────────────────────────────┐
    │         ACTIVE STATE                │
    │  (Sound playing, interaction live)  │
    │  Event: ENTER (send to audio)       │
    └─────────────────────────────────────┘
           ├─ HOLD (same sector)
           └─ EXIT (leave sector)
              ↓
           IDLE

Key Parameters:
  hover_threshold_frames: 3 (stability filter)
  debounce_ms: 100 (prevent re-trigger spam)


==============================================
DATA FLOW DIAGRAM
==============================================

┌──────────────┐
│   Webcam     │
│   30/60 FPS  │
└──────┬───────┘
       │
       v
┌─────────────────────────┐
│  HandTracker            │
│  MediaPipe Hands        │
│  Landmark Extraction    │
└──────┬──────────────────┘
       │ (index finger position)
       v
┌─────────────────────────┐
│  GestureProcessor       │
│  Smoothing Filter       │
│  (moving_avg, exp, ...) │
└──────┬──────────────────┘
       │ (filtered position)
       v
┌─────────────────────────┐
│  SectorDetector         │
│  Polar Coordinates      │
│  Radius & Angle Check   │
└──────┬──────────────────┘
       │ (sector index or None)
       v
┌─────────────────────────┐
│  GestureStateMachine    │
│  IDLE/HOVERING/ACTIVE   │
│  Debounce Logic         │
└──────┬──────────────────┘
       │ (state change event)
       v
    ┌─────────────┬──────────────┐
    │             │              │
    v             v              v
┌───────────┐ ┌──────────┐ ┌──────────┐
│ AudioEng  │ │Renderer  │ │Logger/   │
│ Trigger   │ │UI Update │ │Debug     │
└───────────┘ └──────────┘ └──────────┘


==============================================
LOW-LATENCY OPTIMIZATIONS
==============================================

FRAME ACQUISITION
  - Buffer size = 1 (no queuing)
  - Pre-allocated frame buffer
  - Hardware frame skip enabled

HAND DETECTION
  - MediaPipe lite model (not full precision)
  - Single hand mode (faster than multi-hand)
  - Static mode off (continuous tracking)

GESTURE PROCESSING
  - Exponential smoothing (O(1) update)
  - Fixed-size circular buffer
  - No dynamic memory allocation

SECTOR DETECTION
  - Precomputed sector angle ranges
  - Integer arithmetic (no floating point)
  - Early exit on out-of-bounds

STATE MACHINE
  - Simple state enum comparison
  - Integer frame counter
  - Lightweight debounce check

AUDIO PLAYBACK
  - All sounds preloaded into memory
  - No disk I/O during interaction
  - Dedicated audio channels
  - Asynchronous playback (no blocking)

RENDERING
  - Pre-computed sector contours
  - Minimal OpenCV function calls
  - Batch operations where possible


==============================================
MEMORY MANAGEMENT
==============================================

Frame Buffer:           ~3.5 MB (1280x720 BGR)
Hand Landmarks:         ~5 KB (21 landmarks)
Sound Cache:            20-100 MB (8 sectors, 1-2s each)
State Variables:        ~10 KB
Gesture History:        ~50 KB (100-frame buffer)

Total:                  ~30-150 MB typical

Optimization:
  - Circular buffers (fixed size, no growth)
  - Lazy sound loading (load on demand)
  - Reference counting (avoid duplication)


==============================================
EXTENSIBILITY POINTS
==============================================

1. HAND TRACKING
   Location: hand_tracker.py
   Extension: Replace MediaPipe with alternative (MediaPipe Hands V2, 
             OpenPose, etc.)
   
2. SMOOTHING ALGORITHM
   Location: gesture_processor.py
   Extension: Add custom filtering (Kalman, Butterworth, IIR, etc.)

3. SECTOR DETECTION
   Location: sector_detector.py
   Extension: Different menu shapes (square grid, polygon, etc.)

4. AUDIO ENGINE
   Location: audio_engine.py
   Extension: Add synthesis (wave tables, FM, granular, etc.)
   Extension: MIDI output bridge

5. STATE MACHINE
   Location: state_machine.py
   Extension: Custom transition logic, gesture recognition

6. UI RENDERING
   Location: renderer.py
   Extension: 3D rendering (OpenGL), AR visualization, etc.

7. CONFIGURATION
   Location: config_settings.py
   Extension: YAML/TOML loading, preset system


==============================================
PERFORMANCE PROFILING GUIDE
==============================================

To measure actual latency on your system:

1. Frame Capture Latency:
   Start timer → camera.read()
   End timer
   Target: <33ms
   
2. Hand Detection Latency:
   Start timer → hand_tracker.process()
   End timer
   Target: 12-18ms
   
3. Gesture Processing Latency:
   Start timer → gesture_processor.process()
   End timer
   Target: 3-5ms
   
4. Sector Detection Latency:
   Start timer → sector_detector.detect_sector()
   End timer
   Target: 1-2ms
   
5. State Machine Latency:
   Start timer → state_machine.update()
   End timer
   Target: <1ms
   
6. Audio Triggering Latency:
   Start timer → audio_engine.trigger_sector()
   End timer
   Target: <1ms (preloaded)
   
7. Rendering Latency:
   Start timer → renderer.render()
   End timer
   Target: 8-12ms

Total End-to-End:
  Sum of all stages should be <50ms for real-time feel
  
Use PerformanceProfiler from ADVANCED_EXAMPLES.py for automated measurement.


==============================================
THREAD SAFETY CONSIDERATIONS
==============================================

Current Implementation: Single-threaded (main event loop)

For Multi-threaded Extension:

Camera Thread:
  - Reads frames continuously
  - Fills thread-safe queue
  
Hand Detection Thread:
  - Consumes frames from camera queue
  - Produces landmarks

Main Thread:
  - Consumes landmarks
  - Updates state
  - Triggers audio

Audio Thread:
  - Plays queued audio events
  - Non-blocking

Thread-safe Queue: Use queue.Queue (built-in)
Lock Strategy: Minimize lock contention, use copy-on-write


==============================================
DEBUGGING & TROUBLESHOOTING
==============================================

Enable Debug Mode:
  1. Press SPACE during execution
  2. Shows: active sector, hover sector, finger pos
  3. Can be toggled in main loop

Logging Levels:
  - DEBUG: Detailed timing, all function calls
  - INFO: Component initialization, key events
  - WARNING: Missing files, degraded performance
  - ERROR: Fatal issues, exceptions

Common Issues & Solutions:

Issue: High latency (>100ms response)
  - Check frame rate (should be 30+)
  - Reduce gesture smoothing window
  - Profile each stage with PerformanceProfiler

Issue: Hand detection loss (jitter)
  - Improve lighting
  - Reduce min_detection_confidence
  - Increase frame rate

Issue: Wrong sector triggered
  - Check menu_radius_inner and outer
  - Verify sector angle ranges
  - Test with debug mode

Issue: Audio not playing
  - Verify pygame mixer initialized
  - Check system volume
  - Test sound file exists


==============================================
DEPLOYMENT CONSIDERATIONS
==============================================

For Production Use:

1. Error Handling
   - Wrap components in try-catch
   - Implement graceful degradation
   - Log all exceptions

2. Resource Management
   - Always call cleanup() on exit
   - Monitor memory usage
   - Implement watchdog timers

3. User Interface
   - Add visual feedback for all states
   - Implement pause/resume
   - Add configuration UI

4. Performance Monitoring
   - Real-time FPS display
   - Audio latency measurement
   - CPU/memory usage graphs

5. Calibration
   - Hand position offset adjustment
   - Sector sensitivity tuning
   - Audio level normalization

See SETUP_GUIDE.md for production configuration.
