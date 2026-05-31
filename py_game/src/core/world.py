"""
World — infinite-scroll tile background + static terrain objects
(trees, rocks, wall segments). All positions are in WORLD coords.
"""
import pygame, random, math
from settings import *

IMG_DIR = __import__('os').path.join(__import__('os').path.dirname(__file__),
                                      '..', '..', 'assets', 'images')

def _load(name, size=None):
    try:
        img = pygame.image.load(__import__('os').path.join(IMG_DIR, name)).convert_alpha()
        if size: img = pygame.transform.scale(img, size)
        return img
    except: return None

# ── Terrain Object ─────────────────────────────────────────────────────────────
class TerrainObject:
    def __init__(self, wx, wy, kind):
        self.wx = wx; self.wy = wy; self.kind = kind
        if kind == "tree":
            self.radius = random.randint(18, 26)
            self.color  = (random.randint(20,50), random.randint(90,140), random.randint(20,50))
            self.trunk  = (random.randint(80,110), random.randint(50,70), 20)
            self.h      = self.radius * 2
        elif kind == "rock":
            self.radius = random.randint(12, 22)
            c = random.randint(90, 140)
            self.color  = (c, c, c-10)
            self.h      = self.radius * 2
        else:  # wall
            self.w  = random.randint(60, 160)
            self.h  = 18
            self.radius = self.h // 2
            self.color  = (100, 80, 60)

    def collides(self, wx, wy, radius):
        if self.kind == "wall":
            rx = max(self.wx, min(self.wx+self.w, wx))
            ry = max(self.wy, min(self.wy+self.h, wy))
            return math.hypot(wx-rx, wy-ry) < radius + 4
        return math.hypot(wx-self.wx, wy-self.wy) < radius + self.radius

    def draw(self, screen, cam):
        sx, sy = cam.world_to_screen(self.wx, self.wy)
        if not (-80 < sx < WIDTH+80 and -80 < sy < HEIGHT+80): return
        if self.kind == "tree":
            # Trunk
            pygame.draw.rect(screen, self.trunk,
                             (int(sx)-5, int(sy), 10, 14))
            # Canopy (layered circles)
            for layer in [(0,0,self.radius+4,(0,0,0,60)),
                          (0,-4,self.radius,self.color),
                          (-6,-8,self.radius-4,(min(255,self.color[0]+30),
                                                min(255,self.color[1]+40),
                                                min(255,self.color[2]+20)))]:
                ox,oy,r,c = layer
                if len(c)==4:
                    s2=pygame.Surface((r*2,r*2),pygame.SRCALPHA)
                    pygame.draw.circle(s2,c,(r,r),r)
                    screen.blit(s2,(int(sx)+ox-r,int(sy)+oy-r))
                else:
                    pygame.draw.circle(screen,c,(int(sx)+ox,int(sy)+oy),r)
        elif self.kind == "rock":
            r = self.radius
            # Shadow
            s2=pygame.Surface((r*2+4,r*2+4),pygame.SRCALPHA)
            pygame.draw.ellipse(s2,(0,0,0,60),(2,r//2,r*2,r))
            screen.blit(s2,(int(sx)-r-2,int(sy)-r//2))
            # Rock body
            pts=[(int(sx)-r+4,int(sy)+r),(int(sx)-r,int(sy)),
                 (int(sx)-r//2,int(sy)-r),(int(sx)+r//2,int(sy)-r+2),
                 (int(sx)+r,int(sy)),(int(sx)+r-4,int(sy)+r)]
            pygame.draw.polygon(screen,self.color,pts)
            pygame.draw.polygon(screen,(min(255,self.color[0]+40),)*3,pts,2)
        else:  # wall
            r=pygame.Rect(int(sx),int(sy),self.w,self.h)
            pygame.draw.rect(screen,self.color,r,border_radius=4)
            pygame.draw.rect(screen,(min(255,self.color[0]+40),
                                     min(255,self.color[1]+30),
                                     min(255,self.color[2]+20)),r,2,border_radius=4)


# ── World ──────────────────────────────────────────────────────────────────────
class World:
    TILE_SIZE = 64

    def __init__(self, seed=None):
        random.seed(seed or 42)
        self._tile = _load("world/grass.png", (self.TILE_SIZE, self.TILE_SIZE))
        self._bg   = self._build_bg()
        self.terrain = self._build_terrain()

    def _build_bg(self):
        """Pre-render tiled background at world size (chunked for memory)."""
        # We don't actually render the whole world at once (too big).
        # Instead we tile on-the-fly in draw().
        return None

    def _build_terrain(self):
        objects = []
        margin  = 200   # keep center clear for player spawn
        cx, cy  = WORLD_W // 2, WORLD_H // 2

        for _ in range(TREE_COUNT):
            while True:
                wx = random.randint(80, WORLD_W-80)
                wy = random.randint(80, WORLD_H-80)
                if math.hypot(wx-cx, wy-cy) > margin:
                    objects.append(TerrainObject(wx, wy, "tree")); break

        for _ in range(ROCK_COUNT):
            while True:
                wx = random.randint(60, WORLD_W-60)
                wy = random.randint(60, WORLD_H-60)
                if math.hypot(wx-cx, wy-cy) > margin:
                    objects.append(TerrainObject(wx, wy, "rock")); break

        for _ in range(WALL_SEGMENTS):
            while True:
                wx = random.randint(100, WORLD_W-300)
                wy = random.randint(100, WORLD_H-100)
                if math.hypot(wx-cx, wy-cy) > margin+60:
                    objects.append(TerrainObject(wx, wy, "wall")); break

        return objects

    def collides(self, wx, wy, radius):
        """Check if a circle at (wx,wy) with radius collides with terrain."""
        # World boundary
        if wx < radius or wy < radius: return True
        if wx > WORLD_W-radius or wy > WORLD_H-radius: return True
        for obj in self.terrain:
            if obj.collides(wx, wy, radius): return True
        return False

    def draw(self, screen, cam):
        """Draw visible tiles + terrain objects."""
        ts = self.TILE_SIZE
        # Tile range visible on screen
        x0 = int(cam.x) // ts * ts
        y0 = int(cam.y) // ts * ts
        for ty in range(y0, int(cam.y)+HEIGHT+ts, ts):
            for tx in range(x0, int(cam.x)+WIDTH+ts, ts):
                if tx < 0 or ty < 0 or tx >= WORLD_W or ty >= WORLD_H: continue
                sx, sy = cam.world_to_screen(tx, ty)
                if self._tile:
                    screen.blit(self._tile, (int(sx), int(sy)))
                else:
                    c = (34+((tx//ts+ty//ts)%2)*8, 80, 34)
                    pygame.draw.rect(screen, c, (int(sx),int(sy),ts,ts))
        # World border highlight
        for wx,wy,ww,wh in [(0,0,WORLD_W,4),(0,WORLD_H-4,WORLD_W,4),
                             (0,0,4,WORLD_H),(WORLD_W-4,0,4,WORLD_H)]:
            sx,sy=cam.world_to_screen(wx,wy)
            pygame.draw.rect(screen,(200,80,80),(int(sx),int(sy),ww,wh))
        # Terrain
        for obj in self.terrain:
            obj.draw(screen, cam)
