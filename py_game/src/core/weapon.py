"""
Orbital weapons — 8 loại: Sword, Spear, Wand, Hammer, Boomerang, Shield, DualSword, Lightning
"""
import pygame, math, os, random
from settings import *

IMG_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'images')

def _load(name, size=None):
    try:
        img = pygame.image.load(os.path.join(IMG_DIR, "weapons", name)).convert_alpha()
        if size: img = pygame.transform.scale(img, size)
        return img
    except: return None


class OrbitalWeapon:
    KIND='base'; DAMAGE=1; RADIUS=60; SPEED=0.08
    IMG_NAME=None; SPRITE_W=32; SPRITE_H=8
    HIT_COOLDOWN=600; TRAIL_COLOR=(180,210,255); SFX_KEY="sword_hit"

    def __init__(self, player, index=0, total=1):
        self.player = player
        self.angle  = (2*math.pi/total)*index
        self.damage = self.DAMAGE
        self.radius = self.RADIUS
        self.speed  = self.SPEED
        self._hit_times = {}
        self.img_orig = _load(self.IMG_NAME, (self.SPRITE_W, self.SPRITE_H))
        self._trail_t = 0

    @property
    def pos(self):
        return (self.player.x + math.cos(self.angle)*self.radius,
                self.player.y + math.sin(self.angle)*self.radius)

    @property
    def hit_radius(self): return max(self.SPRITE_W, self.SPRITE_H)//2

    def update(self, enemies, particles=None, dmg_numbers=None, audio=None):
        self.angle += self.speed
        self._trail_t += 1
        if particles and self._trail_t % 2 == 0:
            wx,wy = self.pos
            particles.emit_weapon_trail(wx, wy, self.KIND)

        killed = []; now = pygame.time.get_ticks(); wx,wy = self.pos
        for e in enemies:
            if not e.alive: continue
            dist = math.hypot(wx-e.x, wy-e.y)
            if dist < self.hit_radius + e.radius:
                last = self._hit_times.get(id(e), 0)
                if now - last >= self.HIT_COOLDOWN:
                    self._hit_times[id(e)] = now
                    if particles:
                        particles.emit_sparks(wx, wy, self.TRAIL_COLOR, 5)
                        particles.emit_hit(e.x, e.y, count=6)
                    if audio: audio.play(self.SFX_KEY)
                    if dmg_numbers:
                        kind = 'boss' if getattr(e,'etype','')=='boss' else 'damage'
                        dmg_numbers.add(e.x, e.y-20, self.damage, kind)
                    if e.hit(self.damage):
                        if particles: particles.emit_death(e.x, e.y, count=18)
                        if audio: audio.play("enemy_death", 0.7)
                        killed.append(e)
        return killed

    def draw(self, screen, cam=None):
        wx,wy = self.pos
        if cam: sx,sy = cam.world_to_screen(wx,wy)
        else: sx,sy = wx,wy
        if self.img_orig:
            deg = -math.degrees(self.angle)
            rot = pygame.transform.rotate(self.img_orig, deg)
            screen.blit(rot, rot.get_rect(center=(int(sx),int(sy))))
        else:
            pygame.draw.circle(screen,(200,200,255),(int(sx),int(sy)),8)

    def apply_upgrade(self, stat):
        if stat=="damage": self.damage += 1
        if stat=="radius": self.radius += 15
        if stat=="speed":  self.speed  *= 1.25


# ── Original 3 ───────────────────────────────────────────────────────────────
class Sword(OrbitalWeapon):
    KIND="sword"; DAMAGE=SWORD_DAMAGE; RADIUS=SWORD_RADIUS; SPEED=SWORD_SPEED
    IMG_NAME="weapon_sword.png"; SPRITE_W=36; SPRITE_H=10
    HIT_COOLDOWN=500; TRAIL_COLOR=(180,220,255); SFX_KEY="sword_hit"

class Spear(OrbitalWeapon):
    KIND="spear"; DAMAGE=SPEAR_DAMAGE; RADIUS=SPEAR_RADIUS; SPEED=SPEAR_SPEED
    IMG_NAME="weapon_spear.png"; SPRITE_W=52; SPRITE_H=8
    HIT_COOLDOWN=700; TRAIL_COLOR=(255,220,140); SFX_KEY="spear_hit"

    def __init__(self, player, index=0, total=1):
        super().__init__(player, index, total)
        self._phase = 0.0; self._stab = 0.0

    def update(self, enemies, particles=None, dmg_numbers=None, audio=None):
        self._phase += self.speed*2
        self._stab = math.sin(self._phase)*20
        return super().update(enemies, particles, dmg_numbers, audio)

    @property
    def pos(self):
        r = self.radius + self._stab
        return (self.player.x+math.cos(self.angle)*r,
                self.player.y+math.sin(self.angle)*r)

class Wand(OrbitalWeapon):
    KIND="wand"; DAMAGE=WAND_DAMAGE; RADIUS=WAND_RADIUS; SPEED=WAND_SPEED
    IMG_NAME="weapon_wand.png"; SPRITE_W=28; SPRITE_H=8
    HIT_COOLDOWN=400; TRAIL_COLOR=(200,80,255); SFX_KEY="wand_hit"

    def draw(self, screen, cam=None):
        wx,wy = self.pos
        for i in range(5):
            a = self.angle - i*0.15
            tx = self.player.x + math.cos(a)*self.radius
            ty = self.player.y + math.sin(a)*self.radius
            if cam: tx,ty = cam.world_to_screen(tx,ty)
            alpha = max(0,180-i*35); r = max(1,7-i)
            s2 = pygame.Surface((r*2,r*2), pygame.SRCALPHA)
            pygame.draw.circle(s2,(180,60,255,alpha),(r,r),r)
            screen.blit(s2,(int(tx)-r,int(ty)-r))
        super().draw(screen, cam)


# ── 5 New weapons ─────────────────────────────────────────────────────────────
class Hammer(OrbitalWeapon):
    """Búa — high damage, slow, wide hit area"""
    KIND="hammer"; DAMAGE=HAMMER_DAMAGE; RADIUS=HAMMER_RADIUS; SPEED=HAMMER_SPEED
    IMG_NAME="weapon_hammer.png"; SPRITE_W=44; SPRITE_H=16
    HIT_COOLDOWN=800; TRAIL_COLOR=(200,200,160); SFX_KEY="spear_hit"

    @property
    def hit_radius(self): return 20   # wide area


class Boomerang(OrbitalWeapon):
    """Boomerang — spins fast, hits multiple times, longer cooldown"""
    KIND="boomerang"; DAMAGE=BOOMER_DAMAGE; RADIUS=BOOMER_RADIUS; SPEED=BOOMER_SPEED
    IMG_NAME="weapon_boomerang.png"; SPRITE_W=32; SPRITE_H=14
    HIT_COOLDOWN=350; TRAIL_COLOR=(220,160,60); SFX_KEY="sword_hit"

    def draw(self, screen, cam=None):
        wx,wy = self.pos
        if cam: sx,sy = cam.world_to_screen(wx,wy)
        else: sx,sy = wx,wy
        if self.img_orig:
            spin = -math.degrees(self.angle * 3)
            rot  = pygame.transform.rotate(self.img_orig, spin)
            screen.blit(rot, rot.get_rect(center=(int(sx),int(sy))))
        else:
            pygame.draw.circle(screen,(220,160,60),(int(sx),int(sy)),10)


class Shield(OrbitalWeapon):
    """Khiên — slow orbit, large hit area, blocks close enemies (pushback)"""
    KIND="shield"; DAMAGE=SHIELD_DAMAGE; RADIUS=SHIELD_RADIUS; SPEED=SHIELD_SPEED
    IMG_NAME="weapon_shield.png"; SPRITE_W=20; SPRITE_H=24
    HIT_COOLDOWN=300; TRAIL_COLOR=(100,150,255); SFX_KEY="sword_hit"

    @property
    def hit_radius(self): return 18

    def update(self, enemies, particles=None, dmg_numbers=None, audio=None):
        killed = super().update(enemies, particles, dmg_numbers, audio)
        # Pushback: push nearby enemies away
        wx,wy = self.pos
        for e in enemies:
            if not e.alive: continue
            dist = math.hypot(wx-e.x, wy-e.y)
            if dist < 30 and dist > 0:
                e.x += (e.x-wx)/dist * 4
                e.y += (e.y-wy)/dist * 4
        return killed


class DualSword(OrbitalWeapon):
    """Kiếm kép — 2 blades at fixed offset angles, very fast"""
    KIND="dual_sword"; DAMAGE=DUAL_DAMAGE; RADIUS=DUAL_RADIUS; SPEED=DUAL_SPEED
    IMG_NAME="weapon_dual_sword.png"; SPRITE_W=40; SPRITE_H=14
    HIT_COOLDOWN=300; TRAIL_COLOR=(200,230,255); SFX_KEY="sword_hit"

    def __init__(self, player, index=0, total=1):
        super().__init__(player, index, total)
        self._offset = math.pi / 2   # second blade 90° apart

    def update(self, enemies, particles=None, dmg_numbers=None, audio=None):
        self.angle += self.speed
        self._trail_t += 1
        killed = []
        now = pygame.time.get_ticks()
        # Hit check for BOTH blade positions
        for blade_angle in [self.angle, self.angle + self._offset]:
            wx = self.player.x + math.cos(blade_angle)*self.radius
            wy = self.player.y + math.sin(blade_angle)*self.radius
            if particles and self._trail_t % 3 == 0:
                particles.emit_weapon_trail(wx, wy, self.KIND)
            for e in enemies:
                if not e.alive: continue
                if math.hypot(wx-e.x, wy-e.y) < self.hit_radius + e.radius:
                    key = (id(e), blade_angle > self.angle)
                    last = self._hit_times.get(key, 0)
                    if now - last >= self.HIT_COOLDOWN:
                        self._hit_times[key] = now
                        if particles: particles.emit_sparks(wx,wy,self.TRAIL_COLOR,4)
                        if audio: audio.play(self.SFX_KEY)
                        if dmg_numbers: dmg_numbers.add(e.x,e.y-20,self.damage,'damage')
                        if e.hit(self.damage):
                            if particles: particles.emit_death(e.x,e.y)
                            if audio: audio.play("enemy_death",0.7)
                            killed.append(e)
        return killed

    def draw(self, screen, cam=None):
        px,py = self.player.x,self.player.y
        if cam: psx,psy = cam.world_to_screen(px,py)
        else: psx,psy = px,py
        for blade_angle in [self.angle, self.angle + self._offset]:
            wx = px + math.cos(blade_angle)*self.radius
            wy = py + math.sin(blade_angle)*self.radius
            if cam: sx,sy = cam.world_to_screen(wx,wy)
            else: sx,sy = wx,wy
            if self.img_orig:
                deg = -math.degrees(blade_angle)
                rot = pygame.transform.rotate(self.img_orig, deg)
                screen.blit(rot, rot.get_rect(center=(int(sx),int(sy))))
            else:
                pygame.draw.line(screen,(200,230,255),(int(psx),int(psy)),(int(sx),int(sy)),3)


class Lightning(OrbitalWeapon):
    """Cầu sét — zaps nearest enemy with chain lightning"""
    KIND="lightning"; DAMAGE=LIGHTNING_DAMAGE; RADIUS=LIGHTNING_RADIUS; SPEED=LIGHTNING_SPEED
    IMG_NAME="weapon_lightning.png"; SPRITE_W=20; SPRITE_H=20
    HIT_COOLDOWN=450; TRAIL_COLOR=(180,140,255); SFX_KEY="wand_hit"

    def __init__(self, player, index=0, total=1):
        super().__init__(player, index, total)
        self._zap_target = None
        self._zap_timer  = 0

    def update(self, enemies, particles=None, dmg_numbers=None, audio=None):
        self.angle += self.speed
        killed = super().update(enemies, particles, dmg_numbers, audio)

        # Chain: zap a nearby enemy from orb position
        now = pygame.time.get_ticks()
        wx,wy = self.pos
        if now - self._zap_timer > 600:
            nearby = [e for e in enemies if e.alive
                      and math.hypot(wx-e.x,wy-e.y) < 120]
            if nearby:
                target = min(nearby, key=lambda e: math.hypot(wx-e.x,wy-e.y))
                self._zap_target = (target.x, target.y)  # world coords
                self._zap_timer  = now
                if target.hit(self.damage):
                    killed.append(target)
                    if particles: particles.emit_death(target.x, target.y)
                if particles:
                    particles.emit_sparks(target.x, target.y, (200,180,255), 8)
        return killed

    def draw(self, screen, cam=None):
        super().draw(screen, cam)
        if self._zap_target and pygame.time.get_ticks()-self._zap_timer < 120:
            wx,wy = self.pos
            tx,ty = self._zap_target
            if cam:
                wx,wy = cam.world_to_screen(wx,wy)
                tx,ty = cam.world_to_screen(tx,ty)
            pts = [(int(wx),int(wy))]
            for i in range(1,5):
                t=i/5
                mx=wx+(tx-wx)*t+random.randint(-12,12)
                my=wy+(ty-wy)*t+random.randint(-12,12)
                pts.append((int(mx),int(my)))
            pts.append((int(tx),int(ty)))
            if len(pts)>=2:
                pygame.draw.lines(screen,(200,180,255),False,pts,2)
                pygame.draw.lines(screen,(255,255,255),False,pts,1)


# ── WeaponManager ─────────────────────────────────────────────────────────────
WEAPON_CLASSES = {
    "sword":      Sword,
    "spear":      Spear,
    "wand":       Wand,
    "hammer":     Hammer,
    "boomerang":  Boomerang,
    "shield":     Shield,
    "dual_sword": DualSword,
    "lightning":  Lightning,
}

class WeaponManager:
    def __init__(self, player):
        self.player = player
        self.slots  = {}
        self._add("sword")

    def _rebuild_angles(self, kind):
        ws = self.slots[kind]; n = len(ws)
        for i,w in enumerate(ws): w.angle = (2*math.pi/n)*i

    def _add(self, kind):
        cls = WEAPON_CLASSES.get(kind)
        if not cls: return
        if kind not in self.slots: self.slots[kind] = []
        ws = self.slots[kind]
        ws.append(cls(self.player, len(ws), len(ws)+1))
        self._rebuild_angles(kind)

    def add_weapon(self, kind): self._add(kind)
    def add_count(self, kind):
        if kind in self.slots: self._add(kind)

    def upgrade_all(self, stat):
        for ws in self.slots.values():
            for w in ws: w.apply_upgrade(stat)

    def upgrade_all_val(self, stat, val):
        """Apply a specific numeric boost to all weapons."""
        for ws in self.slots.values():
            for w in ws:
                if stat == "damage": w.damage += val
                elif stat == "radius": w.radius += val
                elif stat == "speed": w.speed = min(0.30, w.speed + val)

    def update(self, enemies, particles=None, dmg_numbers=None, audio=None):
        killed = []
        for ws in self.slots.values():
            for w in ws:
                killed.extend(w.update(enemies, particles, dmg_numbers, audio))
        return killed

    def draw(self, screen, cam=None):
        for ws in self.slots.values():
            for w in ws: w.draw(screen, cam)

    def summary(self): return [(k,len(v)) for k,v in self.slots.items()]

