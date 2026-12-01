# """
# scale_manager.py
# Manages musical scales and chord structures.
# Maps UI sectors to specific chord frequencies.
# """

# from utils import Constants
# from typing import List, Optional

# class ScaleManager:
#     def __init__(self, initial_scale='C_Major'):
#         self.current_scale = initial_scale
        
#         # Map the 7 sectors of the right wheel to the chords in your target key
#         # (Assuming C Major for this example)
#         self.chord_mapping = [
#             'C_MAJOR',  # Sector 0: I chord
#             'D_MINOR',  # Sector 1: ii chord (Using D_MAJOR from utils as placeholder, ideally map to minor)
#             'E_MINOR',  # Sector 2: iii chord
#             'F_MAJOR',  # Sector 3: IV chord
#             'G_MAJOR',  # Sector 4: V chord
#             'A_MINOR',  # Sector 5: vi chord
#             'B_MAJOR'   # Sector 6: vii° chord (Using B_MAJOR as placeholder)
#         ]
        
#         # Labels for the Renderer to display on the UI
#         self.ROOT_NOTES = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
#         self.QUALITIES = ['Maj', 'Min', 'Min', 'Maj', 'Maj', 'Min', 'Dim']

#     def get_available_scales(self) -> List[str]:
#         """Returns a list of scales the user can select on the left wheel."""
#         return ['C_Major', 'G_Major', 'F_Major'] # Add more as needed

#     def set_scale(self, scale_key: str):
#         """Updates the active scale (called when left wheel is triggered)."""
#         self.current_scale = scale_key
#         # Here you could dynamically update self.chord_mapping based on the scale_key

#     def get_chord(self, sector_id: int, scale_key: str = None) -> Optional[List[float]]:
#         """
#         Returns the list of frequencies for the requested chord.
#         Example: Sector 0 -> 'C_MAJOR' -> [261.63, 329.63, 392.00]
#         """
#         if 0 <= sector_id < len(self.chord_mapping):
#             chord_name = self.chord_mapping[sector_id]
#             # Fetch the [Root, Third, Fifth] frequency array from utils.py
#             return Constants.CHORDS.get(chord_name, [261.63]) # Fallback to C4
#         return None
        
#     def get_chord_names(self) -> List[str]:
#         """Returns formatted strings for the UI wheel (e.g., 'C Maj')."""
#         return [f"{r} {q}" for r, q in zip(self.ROOT_NOTES, self.QUALITIES)]
    
    
    
    
"""
scale_manager.py
Handles dynamic chord generation based on independent Root and Quality selections.
"""

class ScaleManager:
    # 7 Roots and 8 Qualities based on your request
    ROOT_NOTES = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
    QUALITIES = ['maj', 'aug', 'dim', 'm7', 'm', 'sus4', '7', 'maj7']
    
    # Base frequencies starting at C4 (one octave higher)
    BASE_FREQS = [261.63, 293.66, 329.63, 349.23, 392.00, 440.00, 493.88]
    
    # Semitone offsets for each chord variation
    QUALITY_INTERVALS = {
        'maj':  [0, 4, 7],
        'aug':  [0, 4, 8],
        'dim':  [0, 3, 6],
        'm7':   [0, 3, 7, 10],
        'm':    [0, 3, 7],
        'sus4': [0, 5, 7],
        '7':    [0, 4, 7, 10],
        'maj7': [0, 4, 7, 11]
    }

    def get_chord_freqs(self, root_idx: int, quality_idx: int):
        """Calculates exact frequencies for a given root and quality combo."""
        root_freq = self.BASE_FREQS[root_idx]
        quality_name = self.QUALITIES[quality_idx]
        intervals = self.QUALITY_INTERVALS[quality_name]
        
        # Calculate frequency: f = root * (2^(semitones/12))
        return [root_freq * (2 ** (i / 12)) for i in intervals]