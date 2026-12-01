"""
Harmonium synthesizer for creating harmonium-like sounds.
Applies harmonium characteristics: harmonic-rich overtones and smooth envelope.
"""

import numpy as np
import logging
from typing import List

logger = logging.getLogger(__name__)


class HarmoniumSynthesizer:
    """
    Synthesizes harmonium-like sounds with rich harmonics.
    Harmoniums have characteristic warm, full tone with multiple overtones.
    """
    
    # Harmonium harmonic profile (relative amplitudes of overtones)
    HARMONIC_PROFILE = {
        1: 1.0,      # Fundamental
        2: 0.8,      # Octave
        3: 0.6,      # Twelfth (3x freq)
        4: 0.5,      # Double octave
        5: 0.4,      # Maj third
        6: 0.3,      # Twelfth
        7: 0.2,      # Subminor seventh
        8: 0.15,     # Triple octave
    }
    
    def __init__(self, sample_rate: int = 44100):
        """
        Initialize harmonium synthesizer.
        
        Args:
            sample_rate: Audio sample rate in Hz
        """
        self.sample_rate = sample_rate
        logger.info(f"Harmonium synthesizer initialized at {sample_rate}Hz")
    
    def generate_harmonium_chord(
        self,
        frequencies: List[float],
        duration_ms: int = 500,
        attack_ms: int = 50,
        decay_ms: int = 100,
        sustain_level: float = 0.7,
        release_ms: int = 200
    ) -> np.ndarray:
        """
        Generate a harmonium-like chord sound with ADSR envelope and harmonics.
        
        Args:
            frequencies: List of note frequencies in Hz
            duration_ms: Total duration in milliseconds
            attack_ms: Attack time in milliseconds
            decay_ms: Decay time in milliseconds
            sustain_level: Sustain level (0.0-1.0)
            release_ms: Release time in milliseconds
            
        Returns:
            Audio samples as numpy array
        """
        sample_count = int(self.sample_rate * duration_ms / 1000)
        samples = np.zeros(sample_count)
        
        # Time array
        t = np.arange(sample_count) / self.sample_rate
        
        # Generate waveform for each frequency
        for freq in frequencies:
            waveform = self._generate_harmonium_tone(freq, t)
            samples += waveform / len(frequencies)
        
        # Apply ADSR envelope
        envelope = self._generate_adsr_envelope(
            sample_count, attack_ms, decay_ms, sustain_level, release_ms
        )
        samples *= envelope
        
        # Normalize
        max_val = np.max(np.abs(samples))
        if max_val > 0:
            samples = samples / max_val * 0.95
        
        # Ensure samples are 16-bit PCM
        samples = (samples * 32767).astype(np.int16)
        
        return samples
    
    def _generate_harmonium_tone(self, frequency: float, time_array: np.ndarray) -> np.ndarray:
        """
        Generate harmonium tone with rich harmonics.
        
        Args:
            frequency: Base frequency in Hz
            time_array: Time array
            
        Returns:
            Waveform samples
        """
        waveform = np.zeros_like(time_array)
        
        # Add fundamental and harmonics
        for harmonic, amplitude in self.HARMONIC_PROFILE.items():
            harmonic_freq = frequency * harmonic
            phase = 2 * np.pi * harmonic_freq * time_array
            
            # Use sine for natural harmonium tone
            waveform += amplitude * np.sin(phase)
        
        # Normalize harmonics
        waveform /= sum(self.HARMONIC_PROFILE.values())
        
        # Add slight vibrato (2-5 Hz) for harmonium character
        vibrato_freq = 3.0
        vibrato_depth = 0.02  # 2% frequency modulation
        vibrato = np.sin(2 * np.pi * vibrato_freq * time_array)
        waveform *= (1 + vibrato_depth * vibrato)
        
        return waveform
    
    def _generate_adsr_envelope(
        self,
        sample_count: int,
        attack_ms: int,
        decay_ms: int,
        sustain_level: float,
        release_ms: int
    ) -> np.ndarray:
        """
        Generate ADSR envelope.
        
        Args:
            sample_count: Total number of samples
            attack_ms: Attack time in milliseconds
            decay_ms: Decay time in milliseconds
            sustain_level: Sustain level (0-1)
            release_ms: Release time in milliseconds
            
        Returns:
            Envelope samples (0-1)
        """
        attack_samples = int(self.sample_rate * attack_ms / 1000)
        decay_samples = int(self.sample_rate * decay_ms / 1000)
        release_samples = int(self.sample_rate * release_ms / 1000)
        sustain_samples = sample_count - attack_samples - decay_samples - release_samples
        
        envelope = np.ones(sample_count)
        
        # Attack phase (0 -> 1)
        if attack_samples > 0:
            envelope[:attack_samples] = np.linspace(0, 1, attack_samples)
        
        # Decay phase (1 -> sustain_level)
        decay_start = attack_samples
        decay_end = decay_start + decay_samples
        if decay_samples > 0:
            envelope[decay_start:decay_end] = np.linspace(1, sustain_level, decay_samples)
        
        # Sustain phase (constant)
        sustain_start = decay_end
        sustain_end = sustain_start + sustain_samples
        if sustain_samples > 0:
            envelope[sustain_start:sustain_end] = sustain_level
        
        # Release phase (sustain_level -> 0)
        release_start = sustain_end
        if release_samples > 0:
            envelope[release_start:] = np.linspace(sustain_level, 0, release_samples)
        
        return envelope
    
    def generate_harmonium_single_note(
        self,
        frequency: float,
        duration_ms: int = 500
    ) -> np.ndarray:
        """
        Generate a single harmonium note.
        
        Args:
            frequency: Note frequency in Hz
            duration_ms: Duration in milliseconds
            
        Returns:
            Audio samples as numpy array
        """
        return self.generate_harmonium_chord(
            frequencies=[frequency],
            duration_ms=duration_ms,
            attack_ms=30,
            decay_ms=60,
            sustain_level=0.8,
            release_ms=100
        )
