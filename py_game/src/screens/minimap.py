"""
Minimap — small top-right corner overview.
Shows: player (green dot), enemies (red dots), gems (cyan), boss (skull).
"""
import pygame, math

MAP_W  = 110
MAP_H  = 82
MARGIN = 10    # from screen edge
ALPHA  = 190

class Minimap:
    def __init__(self, screen_w, screen_h):
        self.sw = screen_w; self.sh = screen_h
        self.x  = screen_w - MAP_W - MARGIN
        self.y  = MARGIN + 30          # below score label
        self._surf = pygame.Surface((MAP_W, MAP_H), pygame.SRCALPHA)
        try:
            self._font = pygame.font.SysFont("monospace", 9)
        except:
            self._font = None

    def _world_to_map(self, wx, wy):
        # Map world coords (0..WORLD_W, 0..WORLD_H) to minimap pixels
        from settings import WORLD_W, WORLD_H
        mx = int((wx / WORLD_W) * MAP_W)
        my = int((wy / WORLD_H) * MAP_H)
        return (max(0,min(MAP_W-1,mx)), max(0,min(MAP_H-1,my)))

    def draw(self, screen, player, enemies, gems):
        s = self._surf
        s.fill((10, 8, 20, ALPHA))
        pygame.draw.rect(s, (80,60,120), (0,0,MAP_W,MAP_H), 1)

        # Gems
        for g in gems:
            gx = g.wx if hasattr(g,'wx') else g.x
            gy = g.wy if hasattr(g,'wy') else g.y
            mx, my = self._world_to_map(gx, gy)
            pygame.draw.circle(s, (0,200,180), (mx,my), 1)

        # Enemies
        for e in enemies:
            ex = e.wx if hasattr(e,'wx') else e.x
            ey = e.wy if hasattr(e,'wy') else e.y
            mx, my = self._world_to_map(ex, ey)
            is_boss = getattr(e,'etype','') == 'boss'
            col = (255,60,60) if not is_boss else (255,200,50)
            r   = 3 if is_boss else 2
            pygame.draw.circle(s, col, (mx,my), r)

        # Player
        px = player.wx if hasattr(player,'wx') else player.x
        py = player.wy if hasattr(player,'wy') else player.y
        mpx, mpy = self._world_to_map(px, py)
        pygame.draw.circle(s, (80,255,120), (mpx,mpy), 3)
        pygame.draw.circle(s, (200,255,220),(mpx,mpy), 3, 1)

        # Label
        if self._font:
            t = self._font.render("MAP", True, (100,90,140))
            s.blit(t, (MAP_W//2 - t.get_width()//2, 1))

        screen.blit(s, (self.x, self.y))
