# Dual Wheel Musical Interface - Implementation Summary

## Overview
Your virtual instrument has been upgraded with **dual circular wheels** for scale and note selection, plus **harmonium-rich sound synthesis** for professional chord generation.

## Key Features Implemented

### 1. **Dual Wheel Interface**
- **Inner Wheel**: Scale names (C Major, G Major, D Major, A Major, A Minor, E Minor, F Major, Pentatonic Major)
- **Outer Wheel**: Musical notes from the selected scale
- **Sound**: Each note plays a rich triadic chord in harmonium-like style

### 2. **Harmonium Sound Synthesis**
- Rich harmonic overtones (8 overtones) for warm, full tone
- ADSR envelope (Attack, Decay, Sustain, Release) for realistic sound
- Vibrato effect (3Hz) for harmonium character
- Professional audio quality at 44.1kHz

### 3. **Scale Manager**
- 8 pre-configured musical scales
- Automatic scale mode transitions
- Scale-specific chord generation
- Easy scale switching during playback

### 4. **Music Theory Integration**
- Each scale includes correct triadic chords
- Harmonically correct intervals
- Support for major, minor, and pentatonic scales

## New Modules Created

### `scale_manager.py`
Manages musical scales and chord generation:
```python
scale_manager = ScaleManager(initial_scale='C_Major')
scale_info = scale_manager.get_scale_info()
chord = scale_manager.get_chord(note_index=0)
```

### `harmonium_synth.py`
Synthesizes harmonium-like sounds:
```python
synth = HarmoniumSynthesizer(sample_rate=44100)
samples = synth.generate_harmonium_chord(
    frequencies=[261.63, 329.63, 392.00],
    duration_ms=500
)
```

## File Modifications

### `config_settings.py`
Added new UI configuration options:
- `use_dual_wheel: bool = True` - Enable dual wheel mode
- `use_harmonium_sounds: bool = True` - Use harmonium synthesis

### `audio_engine.py`
Updated with harmonium synthesis:
- Added `HarmoniumSynthesizer` instance
- New parameter `use_harmonium` in `load_chord()` method
- Automatic harmonium vs. simple sine wave selection

### `renderer.py`
Enhanced with dual wheel visualization:
- New `DualWheelMenu` class for scale/note selection
- Updated `Renderer` class to support both modes
- Dual wheel detection and state management
- Visual indicators for active scale and note

### `main.py`
Complete integration:
- `ScaleManager` initialization
- Dual wheel process pipeline
- Scale switching functionality
- Harmonium chord loading
- Keyboard controls for mode switching

### `utils.py`
Added scale definitions:
- Extended note frequencies for multiple octaves
- 8 predefined scales with their notes and frequencies

## Usage Controls

### Keyboard Controls
| Key | Action |
|-----|--------|
| `q` | Quit application |
| `SPACE` | Toggle debug mode |
| `m` | Toggle between single wheel and dual wheel modes |
| `c` | Cycle through available scales (dual wheel mode) |
| `s` | Switch between Harmonium and Simple sine wave sounds |

## Dual Wheel Mode Operation

1. **Hover over Inner Wheel**: Preview scale selection
2. **Click/Hold on Inner Wheel**: Select new scale (all chords update)
3. **Hover over Outer Wheel**: Preview note selection
4. **Click/Hold on Outer Wheel**: Play harmonium chord for that scale degree

## Example: Using the Interface

```python
# Start in dual wheel mode (default)
app = GesturalMusicApp(use_dual_wheel=True)

# Change scale programmatically
app.change_scale('G_Major')

# Access current scale information
scale_info = app.scale_manager.get_scale_info()
print(f"Current scale: {scale_info.scale_name}")
print(f"Notes: {scale_info.notes}")

# Run the application
app.run()
```

## Available Scales

1. **C Major** - Full bright scale (C D E F G A B)
2. **G Major** - Bright with sharp notes (G A B C D E F#)
3. **D Major** - Very bright, positive (D E F# G A B C#)
4. **A Major** - Sharp, energetic (A B C# D E F# G#)
5. **A Minor** - Natural, melancholic (A B C D E F G)
6. **E Minor** - Dark, expressive (E F# G A B C D)
7. **F Major** - Warm, sophisticated (F G A Bb C D E)
8. **Pentatonic Major** - Simple, Asian influence (C D E G A)

## Audio Characteristics

### Harmonium Sound
- **Harmonics**: 8 harmonics with decreasing amplitude
- **Attack**: 40ms smooth entry
- **Decay**: 80ms transition to sustain
- **Sustain**: 75% of peak level
- **Release**: 150ms fade out
- **Vibrato**: 3Hz modulation for natural variation

### Advantages Over Simple Sine Waves
- Richer, warmer tone
- More expressive and musical
- Natural harmonic content
- Professional synthesizer quality
- Better blending when playing multiple notes

## Technical Architecture

```
┌─────────────────────────────────────────┐
│      Gesture Recognition (hand)         │
└──────────────┬──────────────────────────┘
               │
       ┌───────▼────────┐
       │  Dual Wheel    │
       │  Detection     │
       └───────┬────────┘
               │
    ┌──────────┴──────────┐
    │                     │
┌───▼────────┐  ┌─────────▼──┐
│Scale Mgr   │  │  Audio Eng │
│(Inner)     │  │  (Outer)   │
└────────────┘  └────────────┘
    │                 │
    └────────┬────────┘
             │
      ┌──────▼──────┐
      │  Harmonium  │
      │  Synth      │
      └──────┬──────┘
             │
      ┌──────▼──────────┐
      │  Speaker/Audio  │
      └─────────────────┘
```

## Performance Notes

- Harmonium synthesis uses NumPy for efficient computation
- Audio generation happens in real-time during idle frames
- Polyphonic limit: 8 simultaneous notes
- Frame rate: ~30 FPS for gesture tracking
- Audio latency: <50ms typical

## Troubleshooting

### Sound issues:
1. Check volume settings in config (`audio.volume`)
2. Verify `use_harmonium_sounds` is True in config
3. Try switching between harmonium and simple mode (press `s`)

### Scale switching not working:
1. Ensure dual wheel mode is enabled (`use_dual_wheel=True`)
2. Press `m` to enable dual wheel if needed
3. Hover over inner wheel and hold to select scale

### Visual issues:
1. Use debug mode (`SPACE`) to see sector boundaries
2. Check that scale manager has loaded scales
3. Verify renderer has scale_manager instance

## Future Enhancement Ideas

- Add MIDI export capability
- Support for custom scales
- Chord voicing options (close, open, root position)
- Recording and playback functionality
- Scale visualization with frequency spectrum display
- Gesture-based parameter control (vibrato, decay time)
