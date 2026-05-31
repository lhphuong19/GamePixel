"""
stage.py — Hệ thống ải theo Phase mới.

Mỗi ải (stage) = 15 giai đoạn (phase):
  Phase 1..14 : tiêu diệt đủ quái → cleared → main hiện UpgradeScreen
  Phase 15    : Boss xuất hiện → tiêu diệt = hoàn thành ải

Phần thưởng tăng theo phase:
  xp_mult   = 1.0 + (phase-1) * PHASE_XP_MULT_STEP
  coin_mult = 1.0 + (phase-1) * PHASE_COIN_MULT_STEP

Độ khó tăng theo stage + phase:
  HP quái: ENEMY_HP * STAGE_HP_SCALE^(stage-1) * (1 + phase*0.08)
  Speed  : base + stage*STAGE_SPEED_SCALE + phase*0.03
"""
import pygame, math, random
from settings import *


# ── Projectile ────────────────────────────────────────────────────────────────
class EnemyProjectile:
    """Đạn của quái ranged. Bay thẳng, hủy khi ra ngoài hoặc trúng player."""
    def __init__(self, x, y, dx, dy, damage=1):
        self.x=float(x); self.y=float(y)
        self.dx=dx*3.2; self.dy=dy*3.2
        self.radius=5; self.damage=damage; self.alive=True

    def update(self, player):
        self.x+=self.dx; self.y+=self.dy
        if not (0<self.x<WORLD_W and 0<self.y<WORLD_H):
            self.alive=False; return
        px=player.wx if hasattr(player,'wx') else player.x
        py=player.wy if hasattr(player,'wy') else player.y
        if math.hypot(self.x-px, self.y-py)<self.radius+player.radius:
            player.take_damage(self.damage); self.alive=False

    def draw(self, screen, cam=None):
        if cam: sx,sy=cam.world_to_screen(self.x,self.y)
        else: sx,sy=self.x,self.y
        s=pygame.Surface((14,14),pygame.SRCALPHA)
        pygame.draw.circle(s,(200,60,200,200),(7,7),5)
        pygame.draw.circle(s,(255,150,255,150),(7,7),3)
        screen.blit(s,(int(sx)-7,int(sy)-7))


# ── Phase Enemy ───────────────────────────────────────────────────────────────
class PhaseEnemy:
    """
    Kẻ thù trong 1 phase. Độ khó scale theo stage (ải) và phase (giai đoạn).
    wx/wy là alias world coords để tương thích minimap và camera.
    """
    TYPE_STATS = {
        "normal": (1.0,  1.0,  28, (200,40,40),  1),
        "fast":   (0.6,  2.2,  20, COL_FAST,      1),
        "tank":   (3.5,  0.55, 38, COL_TANK,      2),
        "ranged": (0.8,  0.6,  24, COL_RANGE,     1),
        "boss":   (1.0,  0.75, 60, COL_BOSS,      3),
    }

    def __init__(self, x, y, etype="normal", stage=1, phase=1):
        self.x=float(x); self.y=float(y)
        self.etype=etype
        hp_mul,spd_mul,self.size,self.color,self.base_dmg=self.TYPE_STATS[etype]

        if etype=="boss":
            base_hp=int(BOSS_HP_BASE*(stage**BOSS_HP_EXP))
        else:
            base_hp=max(1,int(ENEMY_HP*(STAGE_HP_SCALE**(stage-1))*(1+phase*0.08)))

        self.max_hp=max(1,int(base_hp*hp_mul))
        self.hp=self.max_hp
        self.speed=(ENEMY_SPEED+stage*STAGE_SPEED_SCALE+phase*0.03)*spd_mul
        self.radius=self.size//2
        self.alive=True
        self._shoot_cd=random.randint(80,140)
        self._spawn_cd=200 if etype=="boss" else 0
        self.projectiles=[]

    @property
    def wx(self): return self.x
    @property
    def wy(self): return self.y

    def update(self, player):
        px=player.wx if hasattr(player,'wx') else player.x
        py=player.wy if hasattr(player,'wy') else player.y
        dx=px-self.x; dy=py-self.y
        dist=math.hypot(dx,dy)
        if dist==0: return

        if self.etype=="ranged":
            desired=160
            if   dist>desired+10: self.x+=dx/dist*self.speed; self.y+=dy/dist*self.speed
            elif dist<desired-10: self.x-=dx/dist*self.speed; self.y-=dy/dist*self.speed
            self._shoot_cd-=1
            if self._shoot_cd<=0:
                self._shoot_cd=random.randint(80,140)
                if dist<420:
                    self.projectiles.append(EnemyProjectile(self.x,self.y,dx/dist,dy/dist))
        else:
            self.x+=dx/dist*self.speed; self.y+=dy/dist*self.speed

        if dist<self.radius+player.radius:
            player.take_damage(self.base_dmg)

        for p in self.projectiles: p.update(player)
        self.projectiles=[p for p in self.projectiles if p.alive]
        if self.etype=="boss": self._spawn_cd-=1

    def should_spawn_minions(self):
        if self.etype=="boss" and self._spawn_cd<=0:
            self._spawn_cd=200; return True
        return False

    def hit(self, damage=1):
        self.hp-=damage
        if self.hp<=0: self.alive=False; return True
        return False

    def draw(self, screen, cam=None):
        if cam:
            if not cam.is_visible(self.x,self.y,self.size+10): return
            sx,sy=cam.world_to_screen(self.x,self.y)
        else:
            sx,sy=self.x,self.y
        sx,sy=int(sx),int(sy)

        # Shadow
        sh=pygame.Surface((self.size+4,8),pygame.SRCALPHA)
        pygame.draw.ellipse(sh,(0,0,0,70),(0,0,self.size+4,8))
        screen.blit(sh,(sx-self.size//2-2,sy+self.size//2-4))

        # Body
        s=pygame.Surface((self.size,self.size),pygame.SRCALPHA)
        r,g,b=self.color
        pygame.draw.ellipse(s,(r,g,b),(0,6,self.size,self.size-6))
        pygame.draw.ellipse(s,(min(255,r+50),min(255,g+50),min(255,b+50)),
                            (2,4,self.size-4,self.size-8))
        ew=6 if self.etype=="boss" else 3
        for ex2 in [self.size//2-ew-2, self.size//2+2]:
            pygame.draw.rect(s,(255,255,255),(ex2,self.size//3,ew,ew))
            pygame.draw.rect(s,(20,20,20),(ex2+1,self.size//3+1,ew-1,ew-1))
        if self.etype=="boss":
            pts=[(4,6),(10,0),(16,6),(22,0),(28,6),(34,0),(40,6)]
            pygame.draw.polygon(s,(255,200,0),pts)
        screen.blit(s,(sx-self.size//2,sy-self.size//2))

        # HP bar
        bw=max(self.size,50) if self.etype=="boss" else self.size
        bx=sx-bw//2; by=sy-self.size//2-8
        pygame.draw.rect(screen,(80,0,0),(bx,by,bw,5))
        ratio=self.hp/self.max_hp
        col=(0,220,0) if ratio>0.5 else (220,180,0) if ratio>0.25 else (220,0,0)
        pygame.draw.rect(screen,col,(bx,by,max(0,int(bw*ratio)),5))
        for p in self.projectiles: p.draw(screen,cam)
        if self.etype=="boss":
            try:
                f=pygame.font.SysFont("monospace",12,bold=True)
                t=f.render(f"BOSS  {self.hp}/{self.max_hp}",True,(255,80,80))
                screen.blit(t,(sx-t.get_width()//2,by-16))
            except: pass


# ── Wave composition ──────────────────────────────────────────────────────────
def _phase_composition(stage, phase):
    """Tỉ lệ loại quái theo giai đoạn — phase cao hơn = loại nguy hiểm hơn."""
    if phase<=3:  return [("normal",1)]
    if phase<=6:  return [("normal",3),("fast",1)]
    if phase<=9:  return [("normal",3),("fast",2),("tank",1)]
    if phase<=12: return [("normal",2),("fast",2),("tank",1),("ranged",1)]
    return           [("normal",2),("fast",2),("tank",2),("ranged",2)]


# ── PhaseManager ──────────────────────────────────────────────────────────────
class PhaseManager:
    """
    Quản lý 1 giai đoạn (phase) trong ải.

    Normal phase (phase < BOSS_PHASE):
      Kill target = PHASE_KILL_BASE * PHASE_KILL_SCALE^(phase-1)
      Spawn quái liên tục đến khi đủ kill → cleared = True

    Boss phase (phase == BOSS_PHASE):
      Boss spawn ngay → tiêu diệt boss = cleared = True
      Dự phòng: trụ BOSS_SURVIVE_SECS giây cũng tính thắng

    Reward multipliers (tăng theo phase):
      xp_mult   = 1.0 + (phase-1) * PHASE_XP_MULT_STEP
      coin_mult = 1.0 + (phase-1) * PHASE_COIN_MULT_STEP
    """
    MAX_ON_SCREEN = 28

    def __init__(self, stage, phase, particles=None, daily_params=None):
        self.stage   = stage
        self.phase   = phase
        self.is_boss = (phase == BOSS_PHASE)
        self.enemies : list = []
        self.cleared  = False
        self.just_killed: list = []
        self._ps      = particles
        self._dp      = daily_params or {}   # daily modifier params

        # Reward multipliers (daily xp_bonus stacks on top)
        xp_bonus = self._dp.get("xp_bonus", 1.0)
        self.xp_mult   = (PHASE_XP_MULT_BASE   + (phase-1)*PHASE_XP_MULT_STEP) * xp_bonus
        self.coin_mult =  PHASE_COIN_MULT_BASE  + (phase-1)*PHASE_COIN_MULT_STEP

        self._start       = pygame.time.get_ticks()
        self._kill_count  = 0
        self._elapsed_ms  = 0
        self._spawn_timer = 0
        # Daily: spawn_speed_mult làm giảm cooldown spawn
        spawn_mult = self._dp.get("spawn_speed_mult", 1.0)
        self._spawn_cd = max(80, int((900-stage*20-phase*15) / spawn_mult))
        self._pool     = self._build_pool()

        if self.is_boss:
            self._boss_spawned = False
            self.time_limit    = BOSS_SURVIVE_SECS * 1000
        else:
            # Daily: kill_target_mult (horde modifier)
            kt_mult = self._dp.get("kill_target_mult", 1.0)
            self.kill_target = max(5, int(
                PHASE_KILL_BASE * (PHASE_KILL_SCALE**(phase-1)) * kt_mult
            ))

    def _build_pool(self):
        pool=[]
        for etype,w in _phase_composition(self.stage, self.phase):
            pool.extend([etype]*w)
        random.shuffle(pool); return pool

    def _pop(self):
        if not self._pool: self._pool=self._build_pool()
        return self._pool.pop()

    def _edge(self):
        """Vị trí spawn ở rìa vùng xung quanh trung tâm world."""
        cx,cy=WORLD_W//2,WORLD_H//2
        margin=320
        side=random.randint(0,3)
        if side==0: return random.randint(cx-margin,cx+margin),cy-margin-random.randint(60,180)
        if side==1: return random.randint(cx-margin,cx+margin),cy+margin+random.randint(60,180)
        if side==2: return cx-margin-random.randint(60,180),random.randint(cy-margin,cy+margin)
        return cx+margin+random.randint(60,180),random.randint(cy-margin,cy+margin)

    def update(self, player, weapon_manager, dt_ms,
               particles=None, dmg_numbers=None, audio=None):
        if self.cleared: return

        now=pygame.time.get_ticks()
        self._elapsed_ms=now-self._start
        self._spawn_timer+=dt_ms

        # ── Boss phase ────────────────────────────────────────────────
        if self.is_boss:
            if not self._boss_spawned:
                cx,cy=WORLD_W//2,WORLD_H//2
                self.enemies.append(PhaseEnemy(cx,cy-220,"boss",self.stage,self.phase))
                # Daily double_boss: 2 bosses
                if self._dp.get("double_boss"):
                    self.enemies.append(PhaseEnemy(cx+120,cy-180,"boss",self.stage,self.phase))
                for _ in range(3+self.stage//3):
                    ex,ey=self._edge()
                    e=PhaseEnemy(ex,ey,random.choice(["fast","normal"]),self.stage,self.phase)
                    e.speed *= self._dp.get("enemy_speed_mult", 1.0)
                    self.enemies.append(e)
                self._boss_spawned=True
                if audio: audio.play("boss_appear")

            boss_alive=any(e.etype=="boss" and e.alive for e in self.enemies)
            for e in self.enemies:
                if e.should_spawn_minions():
                    for _ in range(2+self.stage//4):
                        ex,ey=self._edge()
                        self.enemies.append(
                            PhaseEnemy(ex,ey,random.choice(["normal","fast"]),self.stage,self.phase))

            # Bổ sung hộ tống nếu quá ít
            escorts=[e for e in self.enemies if e.etype!="boss" and e.alive]
            if len(escorts)<4 and self._spawn_timer>=self._spawn_cd:
                self._spawn_timer=0
                ex,ey=self._edge()
                self.enemies.append(PhaseEnemy(ex,ey,"fast",self.stage,self.phase))

            if not boss_alive or self._elapsed_ms>=self.time_limit:
                self.cleared=True; return

        # ── Normal phase ──────────────────────────────────────────────
        else:
            remaining=self.kill_target-self._kill_count
            if remaining>0 and len(self.enemies)<self.MAX_ON_SCREEN:
                if self._spawn_timer>=self._spawn_cd:
                    self._spawn_timer=0
                    batch=1 if self.phase<=5 else (2 if self.phase<=10 else 3)
                    for _ in range(batch):
                        if len(self.enemies)<self.MAX_ON_SCREEN:
                            ex,ey=self._edge()
                            etype = self._dp.get("force_etype") or self._pop()
                            e = PhaseEnemy(ex,ey,etype,self.stage,self.phase)
                            e.speed *= self._dp.get("enemy_speed_mult", 1.0)
                            self.enemies.append(e)

        # ── Weapon hits ───────────────────────────────────────────────
        killed=weapon_manager.update(self.enemies,particles,dmg_numbers,audio)
        self.just_killed=killed
        for e in killed:
            self._kill_count+=1
            if particles:
                sx,sy=(particles._cam.world_to_screen(e.x,e.y)
                       if hasattr(particles,'_cam') else (e.x,e.y))
                particles.emit_death(sx,sy,count=14)

        # ── Enemy AI ──────────────────────────────────────────────────
        for e in self.enemies: e.update(player)
        self.enemies=[e for e in self.enemies if e.alive]

        if not self.is_boss and self._kill_count>=self.kill_target:
            self.cleared=True

    def progress(self):
        """Dict thông tin tiến độ cho HUD."""
        if self.is_boss:
            boss_hp =next((e.hp     for e in self.enemies if e.etype=="boss"),0)
            boss_max=next((e.max_hp for e in self.enemies if e.etype=="boss"),1)
            remaining=max(0,self.time_limit-self._elapsed_ms)
            return dict(mode="boss",
                        survive_secs=math.ceil(remaining/1000),
                        boss_hp=boss_hp, boss_max=boss_max,
                        boss_alive=any(e.etype=="boss" and e.alive for e in self.enemies),
                        phase=self.phase, stage=self.stage)
        return dict(mode="kill",
                    kills=self._kill_count, target=self.kill_target,
                    phase=self.phase, stage=self.stage)

    def draw(self, screen, cam=None):
        for e in self.enemies: e.draw(screen,cam)

