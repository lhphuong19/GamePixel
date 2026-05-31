import pygame, os, math, random
from settings import *

IMG_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'images')

def _get_costumes():
    return {c[0]: {"label":c[1],"price":c[2],"bonus":c[3],
                   "bonus_val":c[4],"color":c[5]} for c in COSTUMES}

SIZE = 32

class Player:
    def __init__(self, x, y, skin="base", skill_effects=None, passive_effects=None):
        self.wx = float(x); self.wy = float(y)   # WORLD coords
        self.radius = 14; self.skin = skin
        info   = _get_costumes().get(skin, _get_costumes()["base"])
        bonus  = info["bonus"]; bval = info["bonus_val"]
        se     = skill_effects  or {}
        pe     = passive_effects or {}

        base_hp    = PLAYER_HP + (int(bval) if bonus=="hp" else 0) + int(se.get("max_hp",0))
        self.max_hp= base_hp
        self.hp    = self.max_hp
        self.speed = PLAYER_SPEED + (bval if bonus=="speed" else 0) + se.get("speed",0) + pe.get("speed",0)
        self.xp_mult = (bval if bonus=="xp" else 1.0) * se.get("xp_mult",1.0)
        self.dodge   = (bval if bonus=="dodge" else 0.0) + se.get("dodge",0.0)
        self.crit    = se.get("crit",0.0) + pe.get("crit",0.0)
        self.dmg_reduce = int(se.get("dmg_reduce",0)) + int(pe.get("dmg_reduce",0))
        self.regen_kill_n= int(se.get("regen_kill", pe.get("regen_kill",0)))
        self.has_dash    = bool(se.get("dash",0))
        self.death_save  = bool(se.get("death_save",0))
        self._death_save_used = False
        self.reflect     = se.get("reflect",0.0)
        self.low_hp_inv  = se.get("low_hp_inv",0)
        self.boss_heal   = bool(se.get("boss_heal",0))
        self.frenzy_n    = int(se.get("frenzy",0))
        # Runtime
        self.last_hit       = -PLAYER_INVINCIBLE_TIME
        self.facing_right   = True
        self.kill_count     = 0
        self._speed_boost   = 0
        self._speed_boost_t = 0
        self._xp_magnet_left= 0
        self._dash_cd       = 0
        self._frenzy_active = 0   # ticks remaining

        try:
            raw = pygame.image.load(os.path.join(IMG_DIR,"characters",f"skin_{skin}.png")).convert_alpha()
            self.img = pygame.transform.scale(raw,(SIZE,SIZE))
        except: self.img = None
        self.color = info["color"]

    @property
    def x(self): return self.wx
    @property
    def y(self): return self.wy

    def effective_speed(self):
        s = self.speed
        if self._speed_boost_t > 0: s += 2
        if self._frenzy_active > 0: s += 2
        return s

    def move(self, keys, world=None):
        spd = self.effective_speed()
        dx = dy = 0
        if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= spd
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += spd
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= spd; self.facing_right=False
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += spd; self.facing_right=True

        # Dash (Shift key)
        if self.has_dash and keys[pygame.K_LSHIFT] and self._dash_cd <= 0:
            mag = math.hypot(dx,dy)
            if mag:
                self.wx += dx/mag*80; self.wy += dy/mag*80
            self._dash_cd = 90   # frames
        self._dash_cd = max(0, self._dash_cd-1)

        new_x = self.wx + dx; new_y = self.wy + dy
        # Terrain collision
        if world and world.collides(new_x, self.wy, self.radius):
            new_x = self.wx
        if world and world.collides(self.wx, new_y, self.radius):
            new_y = self.wy
        self.wx = max(self.radius, min(WORLD_W-self.radius, new_x))
        self.wy = max(self.radius, min(WORLD_H-self.radius, new_y))

        # Timers
        now = pygame.time.get_ticks()
        if self._speed_boost > 0:
            self._speed_boost_t -= 1
            if self._speed_boost_t <= 0: self._speed_boost = 0
        if self._frenzy_active > 0:
            self._frenzy_active -= 1

    def take_damage(self, amount):
        now = pygame.time.get_ticks()
        if now - self.last_hit < PLAYER_INVINCIBLE_TIME: return False
        # Low HP invincibility (assassin skill)
        if self.low_hp_inv and self.hp <= max(1, self.max_hp*0.2):
            if now - self.last_hit < self.low_hp_inv: return False
        if self.dodge > 0 and random.random() < self.dodge: return False
        actual = max(1, amount - self.dmg_reduce)
        # Death save
        if self.death_save and not self._death_save_used and self.hp - actual <= 0:
            self._death_save_used = True
            self.hp = 1; self.last_hit = now; return True
        self.hp = max(0, self.hp - actual)
        self.last_hit = now
        return True

    def on_kill(self):
        """Call every time player kills an enemy."""
        self.kill_count += 1
        if self.regen_kill_n and self.kill_count % self.regen_kill_n == 0:
            self.heal(1)
        if self.frenzy_n and self.kill_count % self.frenzy_n == 0:
            self._frenzy_active = 60*10  # 10 seconds

    def heal(self, amount=1):
        self.hp = min(self.max_hp, self.hp + amount)

    @property
    def is_invincible(self): return pygame.time.get_ticks()-self.last_hit<PLAYER_INVINCIBLE_TIME
    @property
    def alive(self): return self.hp > 0

    def draw(self, screen, cam):
        if self.is_invincible and (pygame.time.get_ticks()//80)%2==0: return
        sx, sy = cam.world_to_screen(self.wx, self.wy)
        if self.img:
            img = self.img if self.facing_right else pygame.transform.flip(self.img,True,False)
            screen.blit(img,(int(sx)-SIZE//2, int(sy)-SIZE//2))
        else:
            pygame.draw.circle(screen,self.color,(int(sx),int(sy)),self.radius)
        # Dash indicator
        if self.has_dash and self._dash_cd <= 0:
            pygame.draw.circle(screen,(80,200,255),(int(sx)+16,int(sy)-16),4)
