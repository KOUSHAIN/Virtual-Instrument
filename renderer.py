"""
Radial menu UI rendering and interaction.
Draws circular sectors and handles visual state.
"""

import cv2
import numpy as np
import logging
import math
from typing import Optional, Tuple, List
from config_settings import UIConfig
from scale_manager import ScaleManager

logger = logging.getLogger(__name__)

class Sector:
    def __init__(self, sector_id: int, wheel_type: str, start_angle: float, end_angle: float, 
                 inner_radius: int, outer_radius: int, center: Tuple[int, int], color: Tuple[int, int, int]):
        self.sector_id = sector_id
        self.wheel_type = wheel_type
        self.start_angle = start_angle
        self.end_angle = end_angle
        self.inner_radius = inner_radius
        self.outer_radius = outer_radius
        self.center = center
        self.color = color
        self.state = "inactive"
        self._compute_points()
    
    def _compute_points(self, num_points: int = 20):
        self.points_inner = []
        self.points_outer = []
        for i in range(num_points):
            t = i / (num_points - 1)
            angle = self.start_angle + t * (self.end_angle - self.start_angle)
            angle_rad = math.radians(angle)
            
            x_inner = int(self.center[0] + self.inner_radius * math.cos(angle_rad))
            y_inner = int(self.center[1] - self.inner_radius * math.sin(angle_rad))
            self.points_inner.append((x_inner, y_inner))
            
            x_outer = int(self.center[0] + self.outer_radius * math.cos(angle_rad))
            y_outer = int(self.center[1] - self.outer_radius * math.sin(angle_rad))
            self.points_outer.append((x_outer, y_outer))
    
    def get_contour(self) -> np.ndarray:
        contour = self.points_outer + self.points_inner[::-1]
        return np.array(contour, dtype=np.int32)
    
    def set_state(self, state: str):
        self.state = state
    
    def get_center_point(self) -> Tuple[int, int]:
        mid_angle = (self.start_angle + self.end_angle) / 2
        mid_angle_rad = math.radians(mid_angle)
        mid_radius = (self.inner_radius + self.outer_radius) / 2
        x = int(self.center[0] + mid_radius * math.cos(mid_angle_rad))
        y = int(self.center[1] - mid_radius * math.sin(mid_angle_rad))
        return (x, y)


class RadialMenu:
    def __init__(self, config: UIConfig, scale_manager: ScaleManager):
        self.config = config
        self.scale_manager = scale_manager
        self.sectors: List[Sector] = []
        self._create_sectors()
    
    def _create_sectors(self):
        # 1. CREATE LEFT WHEEL (Smaller Size)
        angle_step_l = 360.0 / self.config.num_sectors_left
        offset_l = 90 - angle_step_l / 2
        
        for i in range(self.config.num_sectors_left):
            start_angle = i * angle_step_l + offset_l
            end_angle = (i + 1) * angle_step_l + offset_l
            color = self.config.color_left_1 if i % 2 == 0 else self.config.color_left_2
            
            self.sectors.append(Sector(
                i, "scale_wheel", start_angle, end_angle, 
                self.config.menu_radius_inner_left, self.config.menu_radius_outer_left, self.config.center_left, color
            ))
            
        # 2. CREATE RIGHT WHEEL (Larger Size)
        angle_step_r = 360.0 / self.config.num_sectors_right
        offset_r = 90 - angle_step_r / 2
        
        for i in range(self.config.num_sectors_right):
            start_angle = i * angle_step_r + offset_r
            end_angle = (i + 1) * angle_step_r + offset_r
            
            if i == 6:
                color = self.config.color_diminished
            elif i % 2 == 0:
                color = self.config.color_right_1
            else:
                color = self.config.color_right_2
                
            self.sectors.append(Sector(
                i, "note_wheel", start_angle, end_angle, 
                self.config.menu_radius_inner_right, self.config.menu_radius_outer_right, self.config.center_right, color
            ))
    
    def update_states(self, active_tuple: Optional[Tuple[str, int]], hover_tuple: Optional[Tuple[str, int]]):
        for sector in self.sectors:
            if active_tuple and sector.wheel_type == active_tuple[0] and sector.sector_id == active_tuple[1]:
                sector.set_state("active")
            elif hover_tuple and sector.wheel_type == hover_tuple[0] and sector.sector_id == hover_tuple[1]:
                sector.set_state("hover")
            else:
                sector.set_state("inactive")
    
    def draw(self, frame: np.ndarray, current_root: str, current_quality: str) -> np.ndarray:
        output = frame.copy()
        
        for sector in self.sectors:
            contour = sector.get_contour()
            # Draw outlines
            cv2.drawContours(output, [contour], 0, (150, 150, 170), 2)
            
            # Draw overlays
            if sector.state == "active":
                cv2.drawContours(output, [contour], 0, self.config.sector_color_active, 4)
            elif sector.state == "hover":
                cv2.drawContours(output, [contour], 0, self.config.sector_color_hover, 4)
        
        # Center dead zones
        cv2.circle(output, self.config.center_left, self.config.menu_radius_inner_left, (20, 20, 30), -1)
        cv2.circle(output, self.config.center_right, self.config.menu_radius_inner_right, (20, 20, 30), -1)
        
        # Draw Text Hub
        cv2.putText(output, current_root, (self.config.center_left[0]-15, self.config.center_left[1]+10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(output, current_quality, (self.config.center_right[0]-25, self.config.center_right[1]+10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        # Draw wheel labels
        for sector in self.sectors:
            if sector.wheel_type == "scale_wheel":
                label = self.scale_manager.ROOT_NOTES[sector.sector_id]
            else:
                label = self.scale_manager.QUALITIES[sector.sector_id]
                
            center = sector.get_center_point()
            cv2.putText(output, label, (center[0] - 15, center[1] + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
            
        return output
    
    def _draw_labels(self, frame: np.ndarray):
        available_scales = self.scale_manager.get_available_scales()
        current_chords = self.scale_manager.get_chord_names() 
        
        for sector in self.sectors:
            label = ""
            font_scale = 0.55
            x_offset = 25
            
            if sector.wheel_type == "scale_wheel" and sector.sector_id < len(available_scales):
                label = available_scales[sector.sector_id].replace("_Major", " Maj")
                font_scale = 0.45  # Slightly smaller to fit 12 sectors
                x_offset = 25
            elif sector.wheel_type == "note_wheel" and sector.sector_id < len(current_chords):
                label = current_chords[sector.sector_id]
                font_scale = 0.55  # Regular size for 7 sectors
                x_offset = 35
                
            center = sector.get_center_point()
            text_pos = (center[0] - x_offset, center[1] + 5)
            
            # --- THE BOLD TEXT TRICK ---
            # 1. Draw a thick black outline first (thickness = 4)
            cv2.putText(frame, label, text_pos, cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), 4)
            # 2. Draw the slightly thinner white text on top (thickness = 2)
            cv2.putText(frame, label, text_pos, cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), 2)

class Renderer:
    def __init__(self, config: UIConfig, scale_manager: ScaleManager):
        self.config = config
        self.radial_menu = RadialMenu(config, scale_manager)
        logger.info("UI renderer initialized")
        
    def _draw_volume_slider(self, frame: np.ndarray, volume: float):
        """Draws the interactive volume bar at the top."""
        x, y = self.config.slider_x, self.config.slider_y
        w, h = self.config.slider_width, self.config.slider_height
        
        # Draw background track
        cv2.rectangle(frame, (x, y), (x + w, y + h), self.config.slider_color_bg, -1)
        cv2.rectangle(frame, (x, y), (x + w, y + h), (20, 20, 30), 2)
        
        # Draw active volume foreground
        fg_w = int(w * volume)
        cv2.rectangle(frame, (x, y), (x + fg_w, y + h), self.config.slider_color_fg, -1)
        
        # Draw Text Label
        cv2.putText(frame, f"VOL: {int(volume * 100)}%", (x - 90, y + 22), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    def draw_bottom_controls(self, frame: np.ndarray, current_octave: int, menu_open: bool, mouse_pos: tuple, is_playing: bool):
        # 1. DRAW OCTAVE DROPDOWN
        ox, oy = self.config.octave_btn_x, self.config.octave_btn_y
        ow, oh = self.config.octave_btn_width, self.config.octave_btn_height
        octaves = [2, 3, 4, 5, 6]
        
        if menu_open:
            for i, oct_val in enumerate(octaves):
                item_y = oy - ((len(octaves) - i) * oh)
                is_hovered = mouse_pos and (ox <= mouse_pos[0] <= ox + ow) and (item_y <= mouse_pos[1] <= item_y + oh)
                bg_color = self.config.color_btn_hover if is_hovered else self.config.color_btn_bg
                
                cv2.rectangle(frame, (ox, item_y), (ox + ow, item_y + oh), bg_color, -1)
                cv2.rectangle(frame, (ox, item_y), (ox + ow, item_y + oh), (100, 100, 100), 1)
                cv2.putText(frame, f"C{oct_val}", (ox + 35, item_y + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, self.config.color_btn_text, 2)

        cv2.rectangle(frame, (ox, oy), (ox + ow, oy + oh), self.config.color_btn_bg, -1)
        cv2.rectangle(frame, (ox, oy), (ox + ow, oy + oh), (200, 200, 200), 2)
        cv2.putText(frame, f"Octave: C{current_octave}", (ox + 10, oy + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.config.color_btn_text, 2)

        # 2. DRAW PLAY/STOP BUTTON
        px, py = self.config.play_btn_x, self.config.play_btn_y
        pw, ph = self.config.play_btn_width, self.config.play_btn_height
        btn_color = self.config.color_stop if is_playing else self.config.color_play
        cv2.rectangle(frame, (px, py), (px + pw, py + ph), btn_color, -1)
        cv2.rectangle(frame, (px, py), (px + pw, py + ph), (200, 200, 200), 2)
        label = "STOP" if is_playing else "PLAY"
        text_x_offset = 18 if is_playing else 20
        cv2.putText(frame, label, (px + text_x_offset, py + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.config.color_btn_text, 2)
    
    # def render(self, frame: np.ndarray, finger_pos: Optional[Tuple[int, int]], 
    #            active_sector_tuple: Optional[Tuple[str, int]], hover_sector_tuple: Optional[Tuple[str, int]], 
    #            fps: float,current_volume: float ,debug_mode: bool = False) -> np.ndarray:
        
    #     self.radial_menu.update_states(active_sector_tuple, hover_sector_tuple)
    #     output = self.radial_menu.draw(frame.copy())
        
    #     self._draw_volume_slider(output, current_volume)
        
    #     if finger_pos is not None:
    #         cv2.circle(output, finger_pos, 8, (0, 255, 0), -1)
    #         cv2.circle(output, finger_pos, 8, (255, 255, 255), 2)
        
    #     if self.config.show_fps:
    #         cv2.putText(output, f"FPS: {fps:.1f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
    #     if debug_mode:
    #         y_offset = 60
    #         info = [
    #             f"Active Tuple: {active_sector_tuple}",
    #             f"Hover Tuple: {hover_sector_tuple}",
    #             f"Finger Pos: {finger_pos}"
    #         ]
    #         for i, text in enumerate(info):
    #             cv2.putText(output, text, (10, y_offset + i * 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
        
    #     return output
    
    def render(self, frame: np.ndarray, finger_pos_left: Optional[Tuple[int, int]], 
               finger_pos_right: Optional[Tuple[int, int]],
               active_l: Optional[Tuple[str, int]], active_r: Optional[Tuple[str, int]], 
               fps: float, current_root: str, current_quality: str) -> np.ndarray:
        
        # Update states for BOTH wheels independently
        for sector in self.radial_menu.sectors:
            sector.set_state("inactive")
            if active_l and sector.wheel_type == active_l[0] and sector.sector_id == active_l[1]:
                sector.set_state("active")
            if active_r and sector.wheel_type == active_r[0] and sector.sector_id == active_r[1]:
                sector.set_state("active")

        output = self.radial_menu.draw(frame.copy(), current_root, current_quality)
        
        if finger_pos_left:
            cv2.circle(output, finger_pos_left, 8, (255, 150, 50), -1) 
            cv2.circle(output, finger_pos_left, 8, (255, 255, 255), 2)
        if finger_pos_right:
            cv2.circle(output, finger_pos_right, 8, (50, 255, 100), -1) 
            cv2.circle(output, finger_pos_right, 8, (255, 255, 255), 2)
        
        return output










# """
# Radial menu UI rendering and interaction.
# Solid, high-performance UI implementation to prevent lag.
# """

# import cv2
# import numpy as np
# import logging
# import math
# from typing import Optional, Tuple, List
# from config_settings import UIConfig
# from scale_manager import ScaleManager

# logger = logging.getLogger(__name__)

# class Sector:
#     def __init__(self, sector_id: int, wheel_type: str, start_angle: float, end_angle: float, 
#                  inner_radius: int, outer_radius: int, center: Tuple[int, int]):
#         self.sector_id = sector_id
#         self.wheel_type = wheel_type
#         self.start_angle = start_angle
#         self.end_angle = end_angle
#         self.inner_radius = inner_radius
#         self.outer_radius = outer_radius
#         self.center = center
#         self.state = "inactive"
#         self._compute_points()
    
#     def _compute_points(self, num_points: int = 20):
#         self.points_inner = []
#         self.points_outer = []
#         for i in range(num_points):
#             t = i / (num_points - 1)
#             angle = self.start_angle + t * (self.end_angle - self.start_angle)
#             angle_rad = math.radians(angle)
            
#             x_inner = int(self.center[0] + self.inner_radius * math.cos(angle_rad))
#             y_inner = int(self.center[1] - self.inner_radius * math.sin(angle_rad))
#             self.points_inner.append((x_inner, y_inner))
            
#             x_outer = int(self.center[0] + self.outer_radius * math.cos(angle_rad))
#             y_outer = int(self.center[1] - self.outer_radius * math.sin(angle_rad))
#             self.points_outer.append((x_outer, y_outer))
    
#     def get_contour(self) -> np.ndarray:
#         contour = self.points_outer + self.points_inner[::-1]
#         return np.array(contour, dtype=np.int32)
    
#     def set_state(self, state: str):
#         self.state = state
    
#     def get_center_point(self) -> Tuple[int, int]:
#         mid_angle = (self.start_angle + self.end_angle) / 2
#         mid_angle_rad = math.radians(mid_angle)
#         mid_radius = (self.inner_radius + self.outer_radius) / 2
#         x = int(self.center[0] + mid_radius * math.cos(mid_angle_rad))
#         y = int(self.center[1] - mid_radius * math.sin(mid_angle_rad))
#         return (x, y)


# class RadialMenu:
#     def __init__(self, config: UIConfig, scale_manager: ScaleManager):
#         self.config = config
#         self.scale_manager = scale_manager
#         self.sectors: List[Sector] = []
#         self._create_sectors()
    
#     def _create_sectors(self):
#         # 1. LEFT WHEEL (7 Roots)
#         angle_step_l = 360.0 / self.config.num_sectors_left
#         offset_l = 90 - angle_step_l / 2
#         for i in range(self.config.num_sectors_left):
#             start_angle = i * angle_step_l + offset_l
#             end_angle = (i + 1) * angle_step_l + offset_l
#             self.sectors.append(Sector(
#                 i, "scale_wheel", start_angle, end_angle, 
#                 self.config.menu_radius_inner_left, self.config.menu_radius_outer_left, self.config.center_left
#             ))
            
#         # 2. RIGHT WHEEL (8 Qualities)
#         angle_step_r = 360.0 / self.config.num_sectors_right
#         offset_r = 90 - angle_step_r / 2
#         for i in range(self.config.num_sectors_right):
#             start_angle = i * angle_step_r + offset_r
#             end_angle = (i + 1) * angle_step_r + offset_r
#             self.sectors.append(Sector(
#                 i, "note_wheel", start_angle, end_angle, 
#                 self.config.menu_radius_inner_right, self.config.menu_radius_outer_right, self.config.center_right
#             ))
    
#     def update_states(self, active_tuple_l: Optional[Tuple[str, int]], active_tuple_r: Optional[Tuple[str, int]]):
#         for sector in self.sectors:
#             sector.set_state("inactive")
#             if active_tuple_l and sector.wheel_type == "scale_wheel" and sector.sector_id == active_tuple_l[1]:
#                 sector.set_state("active")
#             if active_tuple_r and sector.wheel_type == "note_wheel" and sector.sector_id == active_tuple_r[1]:
#                 sector.set_state("active")
    
#     def draw(self, frame: np.ndarray, current_root: str, current_quality: str) -> np.ndarray:
#         output = frame.copy()
        
#         # 1. Draw solid fills Directly (NO TRANSPARENCY, 60fps unlocked!)
#         for sector in self.sectors:
#             contour = sector.get_contour()
#             if sector.state == "active":
#                 cv2.drawContours(output, [contour], 0, self.config.sector_color_active, -1)
#             else:
#                 cv2.drawContours(output, [contour], 0, self.config.color_base, -1)
        
#         # 2. Draw crisp borders
#         for sector in self.sectors:
#             contour = sector.get_contour()
#             cv2.drawContours(output, [contour], 0, (150, 150, 150), 2)
        
#         # 3. Center circles (Solid black)
#         cv2.circle(output, self.config.center_left, self.config.menu_radius_inner_left, (20, 20, 20), -1)
#         cv2.circle(output, self.config.center_left, self.config.menu_radius_inner_left, (150, 150, 150), 2)
#         cv2.circle(output, self.config.center_right, self.config.menu_radius_inner_right, (20, 20, 20), -1)
#         cv2.circle(output, self.config.center_right, self.config.menu_radius_inner_right, (150, 150, 150), 2)
        
#         # 4. Draw Labels
#         for sector in self.sectors:
#             if sector.wheel_type == "scale_wheel":
#                 label = self.scale_manager.ROOT_NOTES[sector.sector_id]
#             else:
#                 label = self.scale_manager.QUALITIES[sector.sector_id]
                
#             center = sector.get_center_point()
#             cv2.putText(output, label, (center[0]-15, center[1]+5), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
            
#         # Draw Center Hub Text
#         left_text = current_root if current_root else "OFF"
#         cv2.putText(output, left_text, (self.config.center_left[0]-20, self.config.center_left[1]+10), 
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                    
#         right_text = current_quality if current_quality else "..."
#         cv2.putText(output, right_text, (self.config.center_right[0]-25, self.config.center_right[1]+10), 
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                    
#         return output

# class Renderer:
#     def __init__(self, config: UIConfig, scale_manager: ScaleManager):
#         self.config = config
#         self.radial_menu = RadialMenu(config, scale_manager)
        
#     def _draw_volume_slider(self, frame: np.ndarray, volume: float):
#         x, y = self.config.slider_x, self.config.slider_y
#         w, h = self.config.slider_width, self.config.slider_height
        
#         cv2.rectangle(frame, (x, y), (x + w, y + h), self.config.slider_color_bg, -1)
#         cv2.rectangle(frame, (x, y), (x + w, y + h), (150, 150, 150), 1)
        
#         fg_w = int(w * volume)
#         cv2.rectangle(frame, (x, y), (x + fg_w, y + h), self.config.slider_color_fg, -1)
        
#         cv2.putText(frame, f"VOL: {int(volume * 100)}%", (x - 90, y + 22), 
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
#     def render(self, frame: np.ndarray, finger_pos_left: Optional[Tuple[int, int]], 
#                finger_pos_right: Optional[Tuple[int, int]],
#                active_l: Optional[Tuple[str, int]], active_r: Optional[Tuple[str, int]], 
#                fps: float, current_volume: float, current_root: str, current_quality: str) -> np.ndarray:
        
#         self.radial_menu.update_states(active_l, active_r)
#         output = self.radial_menu.draw(frame.copy(), current_root, current_quality)
#         self._draw_volume_slider(output, current_volume)
        
#         if finger_pos_left:
#             cv2.circle(output, finger_pos_left, 8, (255, 150, 50), -1) 
#             cv2.circle(output, finger_pos_left, 8, (255, 255, 255), 2)
#         if finger_pos_right:
#             cv2.circle(output, finger_pos_right, 8, (50, 255, 100), -1) 
#             cv2.circle(output, finger_pos_right, 8, (255, 255, 255), 2)
            
#         cv2.putText(output, f"FPS: {fps:.1f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#         return output