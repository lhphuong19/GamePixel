"""
pickups.py — Gem XP và Coin (gộp từ gem.py + coin.py).

Gem  : rơi khi quái chết, hút về player, trả XP khi nhặt.
Coin : rơi ngẫu nhiên, hút về player, trả value khi nhặt.
"""
import pygame, math, os, random
from settings import *

_IMG = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'images')

class Gem:
    SIZE=14; ATTRACT_DIST=90; ATTRACT_SPEED=6

    def __init__(self, x, y):
        self.x=float(x); self.y=float(y)
        self.radius=7; self.alive=True
        try:
            raw=pygame.image.load(os.path.join(_IMG,'ui','gem.png')).convert_alpha()
            self.img=pygame.transform.scale(raw,(self.SIZE,self.SIZE))
        except: self.img=None

    # World coord aliases
    @property
    def wx(self): return self.x
    @property
    def wy(self): return self.y

    def update(self, player):
        px = player.wx if hasattr(player,'wx') else player.x
        py = player.wy if hasattr(player,'wy') else player.y
        dist=math.hypot(px-self.x, py-self.y)
        if dist<self.ATTRACT_DIST and dist>0:
            self.x+=(px-self.x)/dist*self.ATTRACT_SPEED
            self.y+=(py-self.y)/dist*self.ATTRACT_SPEED
        if dist<player.radius+self.radius:
            self.alive=False
            return int(XP_PER_ENEMY*getattr(player,'xp_mult',1.0))
        return 0

    def draw(self, screen, cam=None):
        if cam:
            sx,sy=cam.world_to_screen(self.x,self.y)
        else:
            sx,sy=self.x,self.y
        if self.img:
            screen.blit(self.img,(int(sx)-self.SIZE//2,int(sy)-self.SIZE//2))
        else:
            pygame.draw.circle(screen,COL_GEM,(int(sx),int(sy)),self.radius)


class Coin:
    SIZE=16; ATTRACT_DIST=70; ATTRACT_SPEED=5

    def __init__(self, x, y, value=None):
        self.x=float(x)+random.uniform(-12,12)
        self.y=float(y)+random.uniform(-12,12)
        self.value=value or COIN_VALUE_BASE
        self.radius=7; self.alive=True
        self._bob=random.uniform(0,math.tau)
        try:
            raw=pygame.image.load(os.path.join(_IMG,'ui','coin.png')).convert_alpha()
            self.img=pygame.transform.scale(raw,(self.SIZE,self.SIZE))
        except: self.img=None

    @property
    def wx(self): return self.x
    @property
    def wy(self): return self.y

    def update(self, player):
        px=player.wx if hasattr(player,'wx') else player.x
        py=player.wy if hasattr(player,'wy') else player.y
        dist=math.hypot(px-self.x,py-self.y)
        if dist<self.ATTRACT_DIST and dist>0:
            self.x+=(px-self.x)/dist*self.ATTRACT_SPEED
            self.y+=(py-self.y)/dist*self.ATTRACT_SPEED
        if dist<player.radius+self.radius:
            self.alive=False; return self.value
        return 0

    def draw(self, screen, cam=None):
        self._bob+=0.12
        if cam:
            sx,sy=cam.world_to_screen(self.x,self.y)
        else:
            sx,sy=self.x,self.y
        by=int(sy+math.sin(self._bob)*2)
        if self.img:
            screen.blit(self.img,(int(sx)-self.SIZE//2,by-self.SIZE//2))
        else:
            pygame.draw.circle(screen,(220,180,0),(int(sx),by),7)
            pygame.draw.circle(screen,(255,220,50),(int(sx),by),7,2)
