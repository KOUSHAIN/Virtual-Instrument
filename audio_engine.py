# """
# Audio engine for low-latency sound triggering.
# Implements pre-rendered caching and SEAMLESS infinite looping.
# """

# import pygame
# import logging
# import numpy as np
# from typing import Optional, Dict, List
# from pathlib import Path
# from dataclasses import dataclass

# logger = logging.getLogger(__name__)


# @dataclass
# class AudioConfig:
#     """Audio engine configuration."""
#     sample_rate: int = 44100
#     chunk_size: int = 1024
#     channels: int = 2
#     backend: str = "pygame"
#     preload_all: bool = True
#     polyphonic_limit: int = 8
#     volume: float = 0.7


# class AudioEngine:
#     def __init__(self, config: AudioConfig):
#         self.config = config
#         self.sound_map: Dict[int, pygame.mixer.Sound] = {}
#         self.sound_cache: Dict[str, Dict[int, pygame.mixer.Sound]] = {}
#         self.active_channels: Dict[int, pygame.mixer.Channel] = {}
#         self.polyphonic_limit = config.polyphonic_limit
        
#         self._initialize_audio()
#         logger.info(f"Audio engine initialized (backend: {config.backend})")
    
#     def _initialize_audio(self):
#         try:
#             pygame.mixer.init(
#                 frequency=self.config.sample_rate,
#                 size=-16,  
#                 channels=self.config.channels,
#                 buffer=self.config.chunk_size
#             )
#         except Exception as e:
#             logger.error(f"Audio initialization failed: {e}")
#             raise

#     # def preload_all_scales(self, scale_manager):
#     #     logger.info("Pre-rendering audio cache... This takes a few seconds.")
#     #     for scale_key in scale_manager.get_available_scales():
#     #         self.sound_cache[scale_key] = {}
#     #         for sector_id in range(7):
#     #             chord_freqs = scale_manager.get_chord(sector_id, scale_key=scale_key)
#     #             if chord_freqs:
#     #                 sound = self._create_harmonium_sound(chord_freqs, duration_ms=2000)
#     #                 self.sound_cache[scale_key][sector_id] = sound
#     #     logger.info(f"Pre-rendered {len(self.sound_cache)} scales successfully!")

#     # def _create_harmonium_sound(self, note_frequencies: List[float], duration_ms: int = 2000) -> pygame.mixer.Sound:
#     #     """Generates a perfectly seamless looping buffer."""
        
#     #     # We generate slightly more audio than we need for the crossfade
#     #     crossfade_ms = 100
#     #     sample_count = int(self.config.sample_rate * duration_ms / 1000)
#     #     crossfade_samples = int(self.config.sample_rate * crossfade_ms / 1000)
#     #     total_samples = sample_count + crossfade_samples
        
#     #     samples = np.zeros(total_samples)
#     #     t = np.linspace(0, total_samples / self.config.sample_rate, total_samples, False)
        
#     #     for freq in note_frequencies:
#     #         fundamental = np.sin(2 * np.pi * freq * t)
#     #         octave_up = 0.4 * np.sin(2 * np.pi * (freq * 2) * t)
#     #         buzz = 0.15 * np.sign(np.sin(2 * np.pi * freq * t)) 
            
#     #         wave = fundamental + octave_up + buzz
#     #         samples += wave / len(note_frequencies)
        
#     #     # Apply a short soft attack so the loop starts smoothly instead of jumping loud
#     #     attack_ms = 50
#     #     attack_samples = int(self.config.sample_rate * attack_ms / 1000)
#     #     if attack_samples > 0 and attack_samples < len(samples):
#     #         fade_in = np.linspace(0.0, 1.0, attack_samples)
#     #         samples[:attack_samples] *= fade_in
        
#     #     # --- THE SEAMLESS LOOP CROSSFADE ALGORITHM ---
#     #     # 1. Grab the "head" (start) and the "tail" (the extra audio at the end)
#     #     head = samples[:crossfade_samples]
#     #     tail = samples[sample_count:sample_count + crossfade_samples]
        
#     #     # 2. Create linear fade curves
#     #     fade_in = np.linspace(0, 1, crossfade_samples)
#     #     fade_out = np.linspace(1, 0, crossfade_samples)
        
#     #     # 3. Blend the tail into the head to perfectly match the phases
#     #     blended = (head * fade_in) + (tail * fade_out)
        
#     #     # 4. Replace the start of the audio with the blended segment
#     #     samples[:crossfade_samples] = blended
        
#     #     # 5. Truncate the array back to exactly 2000ms
#     #     samples = samples[:sample_count]
#     #     # ---------------------------------------------
        
#     #     # Normalize to 16-bit integer range
#     #     samples = (samples * 32767 / np.max(np.abs(samples))).astype(np.int16)
        
#     #     sound = pygame.sndarray.make_sound(
#     #         samples.reshape(-1, 1) if self.config.channels == 1 
#     #         else np.repeat(samples.reshape(-1, 1), 2, axis=1)
#     #     )
#     #     sound.set_volume(self.config.volume)
#     #     return sound
    
    
    
    
    
    
    
    
    
    
    
    
    
#     def preload_all_scales(self, scale_manager):
#         logger.info("Pre-rendering audio cache... This takes a few seconds.")
#         for scale_key in scale_manager.get_available_scales():
#             self.sound_cache[scale_key] = {}
#             for sector_id in range(7):
#                 chord_freqs = scale_manager.get_chord(sector_id, scale_key=scale_key)
#                 if chord_freqs:
#                     # ---> CHANGE: Call the new custom instrument method here <---
#                     sound = self._create_instrument_sound(
#                         chord_freqs, 
#                         instrument="electric_piano", # Change this to 'harmonium' or 'organ' later
#                         duration_ms=2000
#                     )
#                     self.sound_cache[scale_key][sector_id] = sound
#         logger.info(f"Pre-rendered {len(self.sound_cache)} scales successfully!")

#     def _create_instrument_sound(self, note_frequencies: List[float], instrument: str = "electric_piano", duration_ms: int = 2000) -> pygame.mixer.Sound:
#         """Generates audio buffers using customizable mathematical synthesis."""
        
#         crossfade_ms = 100
#         sample_count = int(self.config.sample_rate * duration_ms / 1000)
#         crossfade_samples = int(self.config.sample_rate * crossfade_ms / 1000)
#         total_samples = sample_count + crossfade_samples
        
#         samples = np.zeros(total_samples)
#         t = np.linspace(0, total_samples / self.config.sample_rate, total_samples, False)
        
#         # --- 1. INSTRUMENT SYNTHESIS (TIMBRE) ---
#         for freq in note_frequencies:
#             wave = np.zeros(total_samples)
            
#             if instrument == "electric_piano":
#                 # Electric Piano (Rhodes): Bright strike, slight detune, warm sustain
#                 for h in range(1, 6): # 5 Harmonics
#                     amp = 1.0 / (h ** 1.5) # Higher harmonics are much quieter
#                     # Center string
#                     wave += amp * np.sin(2 * np.pi * (freq * h) * t)
#                     # Detuned virtual strings to create "Piano Chorus" thickness
#                     wave += (amp * 0.4) * np.sin(2 * np.pi * (freq * h * 1.002) * t) 
#                     wave += (amp * 0.4) * np.sin(2 * np.pi * (freq * h * 0.998) * t)
                    
#             elif instrument == "organ":
#                 # Hammond Organ style: Pure sine waves added at specific octave intervals
#                 wave += 1.00 * np.sin(2 * np.pi * (freq * 1) * t) # Fundamental
#                 wave += 0.50 * np.sin(2 * np.pi * (freq * 2) * t) # Octave up
#                 wave += 0.25 * np.sin(2 * np.pi * (freq * 3) * t) # Perfect 5th up
#                 wave += 0.12 * np.sin(2 * np.pi * (freq * 4) * t) # Two octaves up
                
#             else: # Fallback to original Harmonium
#                 fundamental = np.sin(2 * np.pi * freq * t)
#                 octave_up = 0.4 * np.sin(2 * np.pi * (freq * 2) * t)
#                 buzz = 0.15 * np.sign(np.sin(2 * np.pi * freq * t)) # Square wave buzz
#                 wave = fundamental + octave_up + buzz

#             # Add this note's wave to the total chord samples
#             samples += wave / len(note_frequencies)
            
            
#         # --- 2. ENVELOPE SHAPING (ATTACK / DECAY) ---
#         if instrument == "electric_piano":
#             # Piano: Instant attack (0ms), immediate decay to a lower sustain level
#             attack_samples = int(self.config.sample_rate * 5 / 1000) # 5ms pop
#             decay_samples = int(self.config.sample_rate * 400 / 1000) # 400ms decay
#             sustain_level = 0.5
            
#             envelope = np.ones(total_samples) * sustain_level
#             if attack_samples > 0:
#                 envelope[:attack_samples] = np.linspace(0.0, 1.0, attack_samples)
#             if decay_samples > 0:
#                 envelope[attack_samples:attack_samples+decay_samples] = np.linspace(1.0, sustain_level, decay_samples)
#             samples *= envelope
            
#         else:
#             # Organ/Harmonium: Gentle fade in, full sustain (Original logic)
#             attack_samples = int(self.config.sample_rate * 50 / 1000)
#             if attack_samples > 0:
#                 fade_in = np.linspace(0.0, 1.0, attack_samples)
#                 samples[:attack_samples] *= fade_in


#         # --- 3. SEAMLESS LOOP CROSSFADE ---
#         head = samples[:crossfade_samples]
#         tail = samples[sample_count:sample_count + crossfade_samples]
        
#         fade_in = np.linspace(0, 1, crossfade_samples)
#         fade_out = np.linspace(1, 0, crossfade_samples)
        
#         samples[:crossfade_samples] = (head * fade_in) + (tail * fade_out)
#         samples = samples[:sample_count]
        
#         # Normalize and convert to Pygame Sound Object
#         samples = (samples * 32767 / np.max(np.abs(samples))).astype(np.int16)
#         sound = pygame.sndarray.make_sound(
#             samples.reshape(-1, 1) if self.config.channels == 1 
#             else np.repeat(samples.reshape(-1, 1), 2, axis=1)
#         )
#         sound.set_volume(self.config.volume)
#         return sound
    
    
    
    
    
    
    
    
    
    
    
    

#     def set_active_scale(self, scale_key: str):
#         if scale_key in self.sound_cache:
#             self.sound_map = self.sound_cache[scale_key]
#         else:
#             logger.error(f"Scale {scale_key} not found in cache!")

#     def trigger_sector(self, sector_id: int) -> bool:
#         if sector_id not in self.sound_map:
#             return False
        
#         try:
#             sound = self.sound_map[sector_id]
#             if len(self.active_channels) < self.polyphonic_limit:
#                 channel = pygame.mixer.find_channel()
#                 if channel:
#                     # ADDED fade_ms=50 HERE! 
#                     # This gives us the soft harmonium attack dynamically instead of baking it into the array!
#                     channel.play(sound, loops=-1, fade_ms=50)
#                     self.active_channels[sector_id] = channel
#                     return True
#             return False
#         except Exception as e:
#             logger.error(f"Failed to trigger sector {sector_id}: {e}")
#             return False
    
#     def release_sector(self, sector_id: int):
#         if sector_id in self.active_channels:
#             try:
#                 # Keep the fadeout here for the soft release when leaving the sector
#                 self.active_channels[sector_id].fadeout(150)
#                 del self.active_channels[sector_id]
#             except Exception as e:
#                 logger.error(f"Failed to release sector: {e}")
            
#     def set_volume(self, volume: float):
#         """
#         Dynamically adjusts the master volume based on the UI slider.
#         """
#         # Clamp volume between 0.0 and 1.0 just to be mathematically safe
#         volume = max(0.0, min(1.0, float(volume)))
        
#         # Save it to the config so new notes use this volume
#         self.config.volume = volume
        
#         # Instantly update the volume of any notes that are currently playing!
#         for channel in self.active_channels.values():
#             channel.set_volume(volume)
            
#         # Also update the base volume of the cached sounds
#         for scale_dict in self.sound_cache.values():
#             for sound in scale_dict.values():
#                 sound.set_volume(volume)
    
#     def stop_all(self):
#         pygame.mixer.stop()
#         self.active_channels.clear()
    
#     def cleanup(self):
#         self.stop_all()
#         pygame.mixer.quit()








"""
audio_engine.py
Cinematic Ambient Audio Engine for Gestural Interface.
Implements multi-oscillator detuning, open chord voicing, stereo width, 
and baked-in ambient delays for a lush, modern Instagram-reel aesthetic.
"""

import pygame
import logging
import numpy as np
from typing import Optional, Dict, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class AudioConfig:
    sample_rate: int = 44100
    chunk_size: int = 1024
    channels: int = 2  # CRITICAL: Must be 2 for Stereo Width/Chorus
    backend: str = "pygame"
    preload_all: bool = True
    polyphonic_limit: int = 12
    volume: float = 0.7

class AudioEngine:
    def __init__(self, config: AudioConfig):
        self.config = config
        self.sound_map: Dict[int, pygame.mixer.Sound] = {}
        self.sound_cache: Dict[str, Dict[int, pygame.mixer.Sound]] = {}
        self.active_channels: Dict[int, pygame.mixer.Channel] = {}
        self.polyphonic_limit = config.polyphonic_limit
        
        self._initialize_audio()
        logger.info("Cinematic Audio Engine initialized")
    
    def _initialize_audio(self):
        pygame.mixer.pre_init(
            frequency=self.config.sample_rate,
            size=-16,  
            channels=self.config.channels,
            buffer=self.config.chunk_size
        )
        pygame.mixer.init()

    # def preload_all_scales(self, scale_manager):
    #     logger.info("Baking Cinematic Audio Cache (Applying Reverbs & Chorus)...")
    #     for scale_key in scale_manager.get_available_scales():
    #         self.sound_cache[scale_key] = {}
    #         for sector_id in range(7):
    #             chord_freqs = scale_manager.get_chord(sector_id, scale_key=scale_key)
    #             if chord_freqs:
    #                 # Generate a 4-second loopable buffer to allow delays/reverbs to breathe
    #                 sound = self._create_cinematic_pad(chord_freqs, duration_ms=4000)
    #                 self.sound_cache[scale_key][sector_id] = sound
    #     logger.info("Cinematic audio pre-rendering complete!")
    
    
    def preload_all_chords(self, scale_manager, octaves=[2, 3, 4, 5, 6]):
        logger.info("Baking 280 Cinematic Chords (5 Octaves)... This will take ~40-60 seconds.")
        self.sound_cache = {}
        for oct_val in octaves:
            self.sound_cache[oct_val] = {}
            multiplier = 2.0 ** (oct_val - 4)
            for r in range(7):
                self.sound_cache[oct_val][r] = {}
                for q in range(8):
                    base_freqs = scale_manager.get_chord_freqs(r, q)
                    shifted_freqs = [f * multiplier for f in base_freqs]
                    sound = self._create_cinematic_pad(shifted_freqs, duration_ms=4000)
                    self.sound_cache[oct_val][r][q] = sound
        logger.info("All 5 octaves pre-rendered! Application starting.")

    def change_octave(self, new_octave: int, scale_manager):
        """
        Ensures the requested octave exists in the cache.
        If it was preloaded, this is a no-op; otherwise it generates that octave.
        """
        logger.info(f"Ensuring octave C{new_octave} is available in the cache...")
        if new_octave in self.sound_cache:
            logger.info(f"Octave C{new_octave} already preloaded.")
            return
        
        self.sound_cache[new_octave] = {}
        multiplier = 2.0 ** (new_octave - 4)
        for r in range(7):
            self.sound_cache[new_octave][r] = {}
            for q in range(8):
                base_freqs = scale_manager.get_chord_freqs(r, q)
                shifted_freqs = [f * multiplier for f in base_freqs]
                sound = self._create_cinematic_pad(shifted_freqs, duration_ms=4000)
                self.sound_cache[new_octave][r][q] = sound
        logger.info("Octave cache generation complete!")
        

    def _apply_open_voicing(self, freqs: List[float]) -> List[float]:
        """
        Prevents muddiness by spreading the chord across multiple octaves.
        Example (C4 E4 G4) -> (C3, G3, E4, G4)
        """
        if len(freqs) < 3:
            return freqs
            
        root = freqs[0] / 2.0        # Drop root down an octave
        fifth = freqs[2] / 2.0       # Drop fifth down an octave
        third = freqs[1]             # Keep third in original octave
        high_fifth = freqs[2]        # Keep high fifth
        high_root = freqs[0] * 2.0   # Add a shimmering high octave
        
        return [root, fifth, third, high_fifth, high_root]

    def _create_cinematic_pad(self, note_frequencies: List[float], duration_ms: int = 4000) -> pygame.mixer.Sound:
        """
        DSP Pipeline: Open Voicing -> Multi-Oscillator -> Stereo Pan -> Delay/Reverb -> Saturation
        """
        crossfade_ms = 400
        sample_count = int(self.config.sample_rate * duration_ms / 1000)
        crossfade_samples = int(self.config.sample_rate * crossfade_ms / 1000)
        total_samples = sample_count + crossfade_samples
        
        # Initialize STEREO array (Left and Right channels)
        samples = np.zeros((total_samples, 2))
        t = np.linspace(0, total_samples / self.config.sample_rate, total_samples, False)
        
        # 1. OPEN VOICING
        voiced_freqs = self._apply_open_voicing(note_frequencies)
        
        # 2. MULTI-OSCILLATOR SYNTHESIS (Warmth & Chorus)
        for i, freq in enumerate(voiced_freqs):
            # Main Oscillator (Sine/Triangle hybrid for Rhodes feel)
            osc_main = 0.6 * np.sin(2 * np.pi * freq * t) + 0.4 * np.abs(np.arcsin(np.sin(2 * np.pi * freq * t)))
            
            # Detuned Oscillators (+/- 3Hz) for lush Chorus
            osc_left = np.sin(2 * np.pi * (freq * 0.994) * t)
            osc_right = np.sin(2 * np.pi * (freq * 1.006) * t)
            
            # Shimmer (High octave, very quiet, pure sine)
            shimmer = 0.1 * np.sin(2 * np.pi * (freq * 2) * t)

            # Stereo Panning Strategy
            # Lower notes centered, higher notes spread wide
            pan_spread = min(1.0, (i / len(voiced_freqs)) + 0.2) 
            
            # Mix down into Left and Right channels
            samples[:, 0] += (osc_main * 0.5 + osc_left * pan_spread + shimmer) / len(voiced_freqs)
            samples[:, 1] += (osc_main * 0.5 + osc_right * pan_spread + shimmer) / len(voiced_freqs)

        # 3. ENVELOPE (Attack / Decay / Sustain)
        # Release is handled dynamically by Pygame's fadeout!
        attack_samples = int(self.config.sample_rate * 60 / 1000)  # 60ms smooth attack
        decay_samples = int(self.config.sample_rate * 500 / 1000)  # 500ms decay
        sustain_level = 0.75                                       # 75% sustain
        
        envelope = np.ones(total_samples) * sustain_level
        if attack_samples > 0:
            envelope[:attack_samples] = np.linspace(0.0, 1.0, attack_samples)
        if decay_samples > 0:
            envelope[attack_samples:attack_samples+decay_samples] = np.linspace(1.0, sustain_level, decay_samples)
        
        # Apply envelope to both stereo channels
        samples[:, 0] *= envelope
        samples[:, 1] *= envelope

        # 4. AMBIENT DELAY / REVERB NETWORK
        # Adding multi-tap tempo-independent echoes to create a "Hall" feel
        delay_times = [0.33, 0.66, 0.89] # Ping-pong delay times in seconds
        delay_gains = [0.4, 0.25, 0.15]
        
        wet_samples = np.copy(samples)
        for idx, (dt, gain) in enumerate(zip(delay_times, delay_gains)):
            shift = int(dt * self.config.sample_rate)
            # Ping pong left/right alternating
            l_src, r_src = (0, 1) if idx % 2 == 0 else (1, 0)
            wet_samples[shift:, l_src] += samples[:-shift, r_src] * gain
            wet_samples[shift:, r_src] += samples[:-shift, l_src] * gain
            
        samples = wet_samples

        # 5. SEAMLESS LOOP CROSSFADE
        head = samples[:crossfade_samples]
        tail = samples[sample_count:sample_count + crossfade_samples]
        
        # Create 2D fade curves for stereo
        fade_in = np.linspace(0, 1, crossfade_samples)[:, None]
        fade_out = np.linspace(1, 0, crossfade_samples)[:, None]
        
        samples[:crossfade_samples] = (head * fade_in) + (tail * fade_out)
        samples = samples[:sample_count]

        # 6. SOFT SATURATION (LIMITER)
        # np.tanh provides warm analogue-style clipping prevention
        samples = np.tanh(samples * 1.5) 
        
        # Normalize to 16-bit PCM
        samples = (samples * 32767).astype(np.int16)
        
        sound = pygame.sndarray.make_sound(samples)
        sound.set_volume(self.config.volume)
        return sound

    def set_active_scale(self, scale_key: str):
        if scale_key in self.sound_cache:
            self.sound_map = self.sound_cache[scale_key]

    # def trigger_sector(self, sector_id: int) -> bool:
    #     if sector_id not in self.sound_map:
    #         return False
            
    #     sound = self.sound_map[sector_id]
        
    #     # Prevent abrupt re-triggering (debounce interpolation)
    #     if sector_id in self.active_channels and self.active_channels[sector_id].get_busy():
    #         return True # Note is already playing smoothly
            
    #     if len(self.active_channels) < self.polyphonic_limit:
    #         channel = pygame.mixer.find_channel()
    #         if channel:
    #             # 60ms fade-in ensures it never clicks, even on rapid gestures
    #             channel.play(sound, loops=-1, fade_ms=60)
    #             self.active_channels[sector_id] = channel
    #             return True
    #     return False
    
    
    def trigger_chord(self, root_idx: int, quality_idx: int, octave_val: int = 4):
        """Crossfades seamlessly from the old chord into the new chord."""
        new_sound = self.sound_cache[octave_val][root_idx][quality_idx]
        
        current_key = f"{octave_val}_{root_idx}_{quality_idx}"
        if current_key in self.active_channels and self.active_channels[current_key].get_busy():
            return
            
        for channel in self.active_channels.values():
            channel.fadeout(1500)
        self.active_channels.clear()
        
        channel = pygame.mixer.find_channel()
        if channel:
            channel.play(new_sound, loops=-1, fade_ms=1000)
            self.active_channels[current_key] = channel
    
    def release_sector(self, sector_id: int):
        if sector_id in self.active_channels:
            try:
                # THE CINEMATIC RELEASE TAIL (3 seconds / 3000ms)
                # This makes the pad "float" away naturally when the hand leaves
                self.active_channels[sector_id].fadeout(3000)
                del self.active_channels[sector_id]
            except Exception as e:
                logger.error(f"Failed to release sector: {e}")

    def update_gesture_expression(self, velocity: float, distance_from_center: float):
        """
        Hook for the main loop to pass gesture dynamics.
        Maps movement speed and hand position to audio expression.
        """
        # Example mapping: Move hand further out to increase volume/intensity
        dynamic_vol = np.clip(0.3 + (distance_from_center / 1000.0), 0.0, 1.0)
        self.set_volume(dynamic_vol * self.config.volume)
            
    def set_volume(self, volume: float):
        volume = max(0.0, min(1.0, float(volume)))
        for channel in self.active_channels.values():
            channel.set_volume(volume)
    
    def stop_all(self):
        pygame.mixer.fadeout(1000) # Soft stop on global quit
        self.active_channels.clear()
    
    def cleanup(self):
        self.stop_all()
        pygame.mixer.quit()