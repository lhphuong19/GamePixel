"""
World Camera — smooth follow, converts world↔screen coords.
World is WORLD_W × WORLD_H; screen is WIDTH × HEIGHT.
"""
import pygame, math
from settings import *

class Camera:
    def __init__(self):
        # Camera offset: top-left corner of screen in world coords
        self.x = float(WORLD_W // 2 - WIDTH  // 2)
        self.y = float(WORLD_H // 2 - HEIGHT // 2)
        # Shake
        self._trauma   = 0.0
        self._tick     = 0
        self.shake_x   = 0.0
        self.shake_y   = 0.0

    def update(self, target_wx, target_wy):
        """Smooth-follow target world position."""
        desired_x = target_wx - WIDTH  / 2
        desired_y = target_wy - HEIGHT / 2
        # Clamp to world bounds
        desired_x = max(0, min(WORLD_W - WIDTH,  desired_x))
        desired_y = max(0, min(WORLD_H - HEIGHT, desired_y))
        # Lerp
        self.x += (desired_x - self.x) * (1 - CAMERA_SMOOTH)
        self.y += (desired_y - self.y) * (1 - CAMERA_SMOOTH)
        # Shake
        self._tick += 1
        t2 = self._trauma ** 2
        self.shake_x = 14 * t2 * math.sin(self._tick * 0.9 + 1.1)
        self.shake_y = 14 * t2 * math.sin(self._tick * 0.8)
        self._trauma = max(0.0, self._trauma - 0.03)

    def shake(self, trauma=0.4):
        self._trauma = min(1.0, self._trauma + trauma)

    # ── Coordinate transforms ──────────────────────────────────────────────
    def world_to_screen(self, wx, wy):
        sx = wx - self.x + self.shake_x
        sy = wy - self.y + self.shake_y
        return sx, sy

    def screen_to_world(self, sx, sy):
        return sx + self.x, sy + self.y

    def apply_rect(self, world_rect):
        """Return screen Rect for a world Rect."""
        sx, sy = self.world_to_screen(world_rect.x, world_rect.y)
        return pygame.Rect(int(sx), int(sy), world_rect.w, world_rect.h)

    def is_visible(self, wx, wy, margin=60):
        sx, sy = self.world_to_screen(wx, wy)
        return (-margin < sx < WIDTH+margin and -margin < sy < HEIGHT+margin)
