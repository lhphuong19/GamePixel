"""
Particle System — hỗ trợ nhiều loại hiệu ứng:
  - blood / hit sparks
  - death explosion
  - weapon trail
  - level-up burst
  - gem pickup sparkle
  - screen shake (Camera)
"""
import pygame, math, random

# ── Camera / Screen Shake ────────────────────────────────────────────────────
class Camera:
    def __init__(self):
        self.offset_x = 0.0
        self.offset_y = 0.0
        self._trauma  = 0.0   # 0-1, decays each frame
        self._tick    = 0

    def shake(self, trauma=0.4):
        """Add trauma (0-1). Multiple hits stack up to 1."""
        self._trauma = min(1.0, self._trauma + trauma)

    def update(self):
        self._tick += 1
        t2 = self._trauma ** 2
        angle = math.radians(15 * t2 * math.sin(self._tick * 0.7))
        self.offset_x = 18 * t2 * math.sin(self._tick * 0.9 + 1.3)
        self.offset_y = 18 * t2 * math.sin(self._tick * 0.8)
        self._trauma  = max(0.0, self._trauma - 0.035)

    def apply(self, screen, source):
        """Blit source surface onto screen with shake offset."""
        screen.blit(source, (int(self.offset_x), int(self.offset_y)))


# ── Base Particle ────────────────────────────────────────────────────────────
class Particle:
    __slots__ = ['x','y','vx','vy','life','max_life','color','size',
                 'gravity','fade','shrink','alive']
    def __init__(self, x, y, vx, vy, life, color, size=3,
                 gravity=0.0, fade=True, shrink=True):
        self.x=float(x); self.y=float(y)
        self.vx=vx;       self.vy=vy
        self.life=life;   self.max_life=life
        self.color=color; self.size=float(size)
        self.gravity=gravity; self.fade=fade; self.shrink=shrink
        self.alive=True

    def update(self):
        self.x  += self.vx
        self.y  += self.vy
        self.vy += self.gravity
        self.vx *= 0.94
        self.vy *= 0.94
        self.life -= 1
        if self.life <= 0: self.alive = False

    def draw(self, surf):
        if not self.alive: return
        ratio = self.life / self.max_life
        alpha = int(255 * ratio) if self.fade   else 255
        size  = max(1, int(self.size * ratio)) if self.shrink else int(self.size)
        r,g,b = self.color
        # draw via small surface for alpha support
        d = size * 2 + 2
        s = pygame.Surface((d, d), pygame.SRCALPHA)
        pygame.draw.circle(s, (r,g,b,alpha), (size+1, size+1), size)
        surf.blit(s, (int(self.x)-size-1, int(self.y)-size-1))


class GlowParticle(Particle):
    """Larger soft glow dot — used for magic / level-up effects."""
    def draw(self, surf):
        if not self.alive: return
        ratio = self.life / self.max_life
        alpha = int(200 * ratio)
        size  = max(1, int(self.size * (0.5 + 0.5 * ratio)))
        r,g,b = self.color
        for layer, la, ls in [(3, alpha//4, size*3),
                               (2, alpha//2, size*2),
                               (1, alpha,    size)]:
            if ls < 1: continue
            d = ls*2+2
            s = pygame.Surface((d,d), pygame.SRCALPHA)
            pygame.draw.circle(s,(r,g,b,la),(ls+1,ls+1),ls)
            surf.blit(s,(int(self.x)-ls-1, int(self.y)-ls-1))


class LineParticle:
    """Spark / slash trail drawn as a short line."""
    __slots__ = ['x','y','vx','vy','life','max_life','color','width','alive']
    def __init__(self, x, y, vx, vy, life, color, width=2):
        self.x=float(x); self.y=float(y)
        self.vx=vx; self.vy=vy
        self.life=life; self.max_life=life
        self.color=color; self.width=width; self.alive=True

    def update(self):
        self.x+=self.vx; self.y+=self.vy
        self.vx*=0.88;   self.vy*=0.88
        self.vy+=0.15
        self.life-=1
        if self.life<=0: self.alive=False

    def draw(self, surf):
        if not self.alive: return
        ratio = self.life/self.max_life
        alpha = int(255*ratio)
        tail_x = self.x - self.vx*3
        tail_y = self.y - self.vy*3
        r,g,b=self.color
        # draw on temp surface for alpha
        tmp=pygame.Surface((800,600),pygame.SRCALPHA)
        pygame.draw.line(tmp,(r,g,b,alpha),
                         (int(tail_x),int(tail_y)),
                         (int(self.x),int(self.y)), self.width)
        surf.blit(tmp,(0,0))


# ── Particle Manager ─────────────────────────────────────────────────────────
class ParticleSystem:
    def __init__(self):
        self.particles = []

    def _add(self, p): self.particles.append(p)

    # ── Emitters ──────────────────────────────────────────────────────────
    def emit_hit(self, x, y, color=(255,80,80), count=8):
        """Blood / hit sparks when enemy takes damage."""
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            spd   = random.uniform(1.5, 4.5)
            life  = random.randint(12, 22)
            size  = random.uniform(2, 4)
            self._add(Particle(x, y,
                                math.cos(angle)*spd, math.sin(angle)*spd,
                                life, color, size, gravity=0.18))

    def emit_sparks(self, x, y, color=(255,200,80), count=6):
        """Metal sparks — used for sword/spear hit."""
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            spd   = random.uniform(2.0, 6.0)
            life  = random.randint(8, 16)
            self._add(LineParticle(x, y,
                                   math.cos(angle)*spd, math.sin(angle)*spd,
                                   life, color, width=2))

    def emit_death(self, x, y, color=(220,50,50), count=20):
        """Big explosion when enemy dies."""
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            spd   = random.uniform(1.0, 6.0)
            life  = random.randint(20, 40)
            size  = random.uniform(3, 7)
            col   = (min(255,color[0]+random.randint(-30,30)),
                     max(0,color[1]-random.randint(0,40)),
                     max(0,color[2]-random.randint(0,40)))
            self._add(Particle(x, y,
                                math.cos(angle)*spd, math.sin(angle)*spd,
                                life, col, size, gravity=0.12))
        # add a few glows
        for _ in range(6):
            angle = random.uniform(0, math.tau)
            spd   = random.uniform(0.5, 2.5)
            life  = random.randint(15, 30)
            self._add(GlowParticle(x, y,
                                   math.cos(angle)*spd, math.sin(angle)*spd,
                                   life, (255,160,60), 8))

    def emit_weapon_trail(self, x, y, kind="sword"):
        """Single trail particle behind orbiting weapon."""
        colors = {"sword":(180,210,255), "spear":(255,220,140), "wand":(200,80,255)}
        col = colors.get(kind,(255,255,255))
        size = random.uniform(2,4)
        life = random.randint(6,12)
        self._add(Particle(x, y,
                            random.uniform(-0.3,0.3), random.uniform(-0.3,0.3),
                            life, col, size, fade=True, shrink=True))

    def emit_level_up(self, x, y, count=40):
        """Star burst for level up."""
        colors = [(255,220,50),(100,220,255),(200,100,255),(100,255,180)]
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            spd   = random.uniform(1.5, 7.0)
            life  = random.randint(25, 50)
            col   = random.choice(colors)
            size  = random.uniform(3, 6)
            self._add(GlowParticle(x, y,
                                   math.cos(angle)*spd, math.sin(angle)*spd,
                                   life, col, size))

    def emit_gem_pickup(self, x, y, count=10):
        """Sparkle when collecting XP gem."""
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            spd   = random.uniform(1.0, 3.5)
            life  = random.randint(10, 20)
            self._add(GlowParticle(x, y,
                                   math.cos(angle)*spd, math.sin(angle)*spd,
                                   life, (0,255,160), random.uniform(2,5)))

    def emit_player_hit(self, x, y, count=12):
        """Red flash particles when player takes damage."""
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            spd   = random.uniform(2.0, 5.0)
            life  = random.randint(15, 28)
            size  = random.uniform(3, 6)
            self._add(GlowParticle(x, y,
                                   math.cos(angle)*spd, math.sin(angle)*spd,
                                   life, (255,60,60), size))

    def emit_dust(self, x, y, count=4):
        """Footstep dust when player moves."""
        for _ in range(count):
            vx = random.uniform(-0.8, 0.8)
            vy = random.uniform(-1.5, -0.3)
            life = random.randint(8, 15)
            gray = random.randint(100,160)
            self._add(Particle(x+random.uniform(-8,8), y+10,
                                vx, vy, life, (gray,gray,gray),
                                random.uniform(1,3), fade=True, shrink=True))

    # ── Update & Draw ─────────────────────────────────────────────────────
    def update(self):
        for p in self.particles: p.update()
        self.particles = [p for p in self.particles if p.alive]

    def draw(self, surf):
        for p in self.particles: p.draw(surf)

    def __len__(self): return len(self.particles)

    def draw_world(self, surf, cam):
        """Draw particles using camera transform for world-coord particles."""
        self.draw(surf)   # Particles are already in screen space (spawned via cam)

    # ── Camera-aware emit wrappers ────────────────────────────────────────
    def emit_hit_w(self, wx, wy, cam, **kw):
        sx,sy=cam.world_to_screen(wx,wy); self.emit_hit(sx,sy,**kw)
    def emit_sparks_w(self, wx, wy, cam, **kw):
        sx,sy=cam.world_to_screen(wx,wy); self.emit_sparks(sx,sy,**kw)
    def emit_death_w(self, wx, wy, cam, **kw):
        sx,sy=cam.world_to_screen(wx,wy); self.emit_death(sx,sy,**kw)
    def emit_trail_w(self, wx, wy, cam, kind="sword"):
        sx,sy=cam.world_to_screen(wx,wy); self.emit_weapon_trail(sx,sy,kind)
    def emit_level_up_w(self, wx, wy, cam, count=40):
        sx,sy=cam.world_to_screen(wx,wy); self.emit_level_up(sx,sy,count)
    def emit_gem_w(self, wx, wy, cam):
        sx,sy=cam.world_to_screen(wx,wy); self.emit_gem_pickup(sx,sy)
    def emit_player_hit_w(self, wx, wy, cam):
        sx,sy=cam.world_to_screen(wx,wy); self.emit_player_hit(sx,sy)
    def emit_dust_w(self, wx, wy, cam, count=4):
        sx,sy=cam.world_to_screen(wx,wy); self.emit_dust(sx,sy,count)
