# Virtual Instrument

Virtual Instrument turns a webcam into a two-handed chord controller. Select a root note on the left wheel and a chord quality on the right wheel. The resulting chord plays as a sustained stereo synth pad, so you can move your hands away while it continues to sound.

![Virtual Instrument interface rendered with a synthetic background and sample pointer positions](docs/interface.png)

## Play a chord

1. Put an index finger over a segment on the left side of the mirrored preview to choose a root.
2. Put an index finger over a segment on the right side to choose a chord quality. Hold briefly for the selection to register.
3. Try **C maj7 → F maj7 → G 7 → C maj**. You can change the root and quality independently.
4. Use the mouse to select an octave from **C2–C6** or click **Stop** to silence the pad. Press **Q** to quit.

| Control | Options |
| --- | --- |
| Root | C, D, E, F, G, A, B |
| Quality | Major, augmented, diminished, minor seventh, minor, suspended fourth, dominant seventh, major seventh |
| Register | Five octaves, from 2 to 6 |

The app starts on C major in octave 4. It synthesizes and caches 280 chord and octave combinations at launch.

## Run locally

Use 64-bit Python 3.11 on Windows (x86-64), a webcam, and working audio output. Open PowerShell and run:

```powershell
git clone https://github.com/KOUSHAIN/Virtual-Instrument.git
cd Virtual-Instrument
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe main.py
```

Check that `python --version` reports Python 3.11 before creating the environment. If you use the Windows Python launcher, `py -3.11 -m venv .venv` selects that version explicitly.

Give the app time to synthesize the chord bank before the window appears. If the preview fails to open, allow desktop apps to access the webcam in Windows settings and close any app already using it. If the wrong camera opens, adjust the device index in [config_settings.py](config_settings.py). The wheel layout is designed for a 1280×720 preview.

## How it works

- **Hand tracking.** OpenCV captures the mirrored webcam feed and MediaPipe locates each index fingertip. The fingertip’s screen position determines which wheel it controls.
- **Gesture selection.** Each wheel has its own motion smoothing and selection state. Stable sector entry updates the chord, and leaving the sector keeps the current selection latched.
- **Sound.** The scale manager calculates note frequencies from semitone intervals. NumPy synthesizes open-voiced stereo pads, and Pygame plays the cached loops with fades.

Start with [main.py](main.py) for the frame loop, [renderer.py](renderer.py) for the wheels, and [audio_engine.py](audio_engine.py) for synthesis and playback.

The [original project notes and examples](docs/original/) describe earlier iterations of the interface.
