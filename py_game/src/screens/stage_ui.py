"""
stage_ui.py — Stage UI (gộp stage_ui.py + stage_select.py).

StageUI         : banner intro/clear, progress bar, boss HP, phase dots.
StageSelectScreen: màn hình lưới chọn ải (grid).

stage_ui.py — UI cho hệ thống ải/phase 15 giai đoạn.

Hiển thị:
  - Banner intro khi bắt đầu mỗi giai đoạn
  - Banner "Giai đoạn X hoàn thành" / "Ải hoàn thành"
  - Thanh tiến độ kill (phase thường) hoặc boss HP bar (phase 15)
  - Phase dots: 15 chấm nhỏ cho thấy tiến độ trong ải
"""
import pygame, math
from settings import *

def _rr(s,c,r,rd=6,bw=0,bc=None):
    pygame.draw.rect(s,c,r,border_radius=rd)
    if bw and bc: pygame.draw.rect(s,bc,r,bw,border_radius=rd)


class StageUI:
    def __init__(self):
        pygame.font.init()
        self.f_huge=pygame.font.SysFont("monospace",40,bold=True)
        self.f_big =pygame.font.SysFont("monospace",26,bold=True)
        self.f_med =pygame.font.SysFont("monospace",16)
        self.f_sm  =pygame.font.SysFont("monospace",12)
        self.f_xs  =pygame.font.SysFont("monospace",11)
        self._intro_t=-99999; self._intro_phase=1; self._intro_stage=1; self._intro_boss=False
        self._clear_t=-99999; self._clear_phase=1; self._clear_boss=False

    def show_intro(self, stage, phase, is_boss=False):
        self._intro_t=pygame.time.get_ticks()
        self._intro_stage=stage; self._intro_phase=phase; self._intro_boss=is_boss

    def show_clear(self, phase, is_boss=False):
        self._clear_t=pygame.time.get_ticks()
        self._clear_phase=phase; self._clear_boss=is_boss

    @property
    def intro_visible(self): return pygame.time.get_ticks()-self._intro_t<2600
    @property
    def clear_visible(self): return pygame.time.get_ticks()-self._clear_t<2200

    # ── Intro banner ─────────────────────────────────────────────────────────
    def draw_intro(self, screen):
        if not self.intro_visible: return
        elapsed=pygame.time.get_ticks()-self._intro_t
        if   elapsed<350:  alpha=int(255*elapsed/350);        yoff=int(-50*(1-elapsed/350))
        elif elapsed<1900: alpha=255;                          yoff=0
        else:              alpha=int(255*(1-(elapsed-1900)/700)); yoff=0

        stage=self._intro_stage; phase=self._intro_phase; is_boss=self._intro_boss
        if is_boss:
            bg=(110,12,12,180); bd=(255,60,60)
            l1=f"⚠  ẢI {stage}  —  GIAI ĐOẠN {phase} / {PHASES_PER_STAGE}  ⚠"
            l2="BOSS XUẤT HIỆN! Tiêu diệt để hoàn thành ải!"
            c1,c2=(255,80,80),(255,200,200)
        else:
            bg=(12,12,90,180); bd=(100,160,255)
            l1=f"ẢI {stage}  —  GIAI ĐOẠN {phase} / {PHASES_PER_STAGE}"
            kt=max(5,int(PHASE_KILL_BASE*(PHASE_KILL_SCALE**(phase-1))))
            xm=round(PHASE_XP_MULT_BASE+(phase-1)*PHASE_XP_MULT_STEP,1)
            cm=round(PHASE_COIN_MULT_BASE+(phase-1)*PHASE_COIN_MULT_STEP,1)
            l2=f"Tiêu diệt {kt} quái  •  XP ×{xm}  •  Vàng ×{cm}"
            c1,c2=(120,200,255),(180,220,255)

        pw=560; ph2=110
        s2=pygame.Surface((pw,ph2),pygame.SRCALPHA)
        pygame.draw.rect(s2,bg,(0,0,pw,ph2),border_radius=12)
        pygame.draw.rect(s2,(*bd,200),(0,0,pw,ph2),3,border_radius=12)
        s2.set_alpha(alpha); screen.blit(s2,(WIDTH//2-pw//2,175+yoff))

        for txt,col,y,bold in [(l1,c1,178+yoff,True),(l2,c2,222+yoff,False)]:
            f=self.f_big if bold else self.f_med
            t=f.render(txt,True,col); t.set_alpha(alpha)
            screen.blit(t,(WIDTH//2-t.get_width()//2,y))

    # ── Clear banner ──────────────────────────────────────────────────────────
    def draw_clear(self, screen):
        if not self.clear_visible: return
        elapsed=pygame.time.get_ticks()-self._clear_t
        alpha=min(255,int(255*elapsed/300)) if elapsed<300 else max(0,int(255*(1-(elapsed-1500)/700)))

        phase=self._clear_phase; is_boss=self._clear_boss
        if is_boss:
            txt=f"🏆  ẢI HOÀN THÀNH!  BOSS ĐÃ BỊ TIÊU DIỆT!"
            col=(80,255,130); bg=(18,80,25,175)
        else:
            txt=f"✔  GIAI ĐOẠN {phase} HOÀN THÀNH!  Chọn nâng cấp..."
            col=(80,220,255); bg=(12,35,80,165)

        pw=520
        s2=pygame.Surface((pw,68),pygame.SRCALPHA)
        pygame.draw.rect(s2,bg,(0,0,pw,68),border_radius=10)
        s2.set_alpha(alpha); screen.blit(s2,(WIDTH//2-pw//2,HEIGHT//2-34))
        t=self.f_big.render(txt,True,col); t.set_alpha(alpha)
        screen.blit(t,(WIDTH//2-t.get_width()//2,HEIGHT//2-16))

    # ── Progress bar ──────────────────────────────────────────────────────────
    def draw_progress(self, screen, progress):
        phase=progress.get("phase",1); stage=progress.get("stage",1)
        if progress["mode"]=="kill":
            kills=progress["kills"]; target=progress["target"]
            ratio=min(1.0,kills/max(1,target))
            xm=round(PHASE_XP_MULT_BASE+(phase-1)*PHASE_XP_MULT_STEP,1)
            cm=round(PHASE_COIN_MULT_BASE+(phase-1)*PHASE_COIN_MULT_STEP,1)
            label=f"Giai đoạn {phase}/{PHASES_PER_STAGE}   {kills}/{target} quái   XP×{xm} Vàng×{cm}"
            bar_col=(80,180,255)
        else:
            secs=progress["survive_secs"]
            ratio=max(0,min(1,1-secs/BOSS_SURVIVE_SECS))
            boss_alive=progress.get("boss_alive",True)
            label=(f"👑 BOSS   Trụ vững: {secs}s" if boss_alive
                   else f"BOSS ĐÃ CHẾT! Hoàn thành ải {stage}!")
            bar_col=(255,80,80)

        bw=360; bh=18; bx=WIDTH//2-bw//2; by=HEIGHT-44
        _rr(screen,(35,28,50),(bx,by,bw,bh),6)
        _rr(screen,bar_col,(bx,by,int(bw*ratio),bh),6)
        _rr(screen,(0,0,0),(bx,by,bw,bh),6,2,(160,120,200))
        t=self.f_xs.render(label,True,(225,215,255))
        screen.blit(t,(WIDTH//2-t.get_width()//2,by+1))

        # Boss HP bar riêng ở trên cùng
        if progress["mode"]=="boss" and progress.get("boss_alive"):
            bmax=progress["boss_max"]; bhp=progress["boss_hp"]
            bratio=max(0,bhp/bmax)
            bbw=400; bbh=22; bbx=WIDTH//2-bbw//2; bby=36
            _rr(screen,(60,10,10),(bbx,bby,bbw,bbh),8)
            rc=int(255*(1-bratio)); gc=int(200*bratio)
            _rr(screen,(rc,gc,0),(bbx,bby,int(bbw*bratio),bbh),8)
            _rr(screen,(0,0,0),(bbx,bby,bbw,bbh),8,2,(220,60,60))
            bt=self.f_sm.render(f"👑 BOSS  Ải {stage}   {bhp}/{bmax}",True,(255,120,120))
            screen.blit(bt,(WIDTH//2-bt.get_width()//2,bby+2))

    # ── Phase dots (tiến độ giai đoạn trong ải) ───────────────────────────────
    def draw_phase_dots(self, screen, stage, phase):
        """15 chấm nhỏ góc trái trên, cho thấy đã qua bao nhiêu giai đoạn."""
        dx=10; dy=72; r=5; gap=13
        for i in range(PHASES_PER_STAGE):
            p=i+1
            if   p<phase:             col=(80,200,80)      # đã qua → xanh lá
            elif p==phase:            col=(255,220,50)     # hiện tại → vàng
            elif p==PHASES_PER_STAGE: col=(200,60,60)      # boss → đỏ
            else:                     col=(50,45,70)        # chưa tới → tối
            pygame.draw.circle(screen,col,(dx+i*gap,dy),r)
            if p==PHASES_PER_STAGE:
                pygame.draw.circle(screen,(255,100,100),(dx+i*gap,dy),r,1)

    def draw_failed(self, screen, stage, phase, score):
        ov=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA); ov.fill((0,0,0,165)); screen.blit(ov,(0,0))
        for t,y,c in [
            (self.f_big.render(f"ẢI {stage}  GIAI ĐOẠN {phase}/{PHASES_PER_STAGE}  — THẤT BẠI",True,(220,60,60)),HEIGHT//2-60,(220,60,60)),
            (self.f_med.render(f"Điểm: {score}",True,(255,255,255)),HEIGHT//2,(255,255,255)),
            (self.f_sm.render("R = thử lại ải   |   M = menu   |   ESC = thoát",True,(160,150,180)),HEIGHT//2+50,(160,150,180)),
        ]:
            screen.blit(t,(WIDTH//2-t.get_width()//2,y))


# ── Stage Select Screen ─────────────────────────────────────────────────────
# Grid layout constants
COLS   = 6
CELL_W = 90
CELL_H = 70
GAP    = 10
GRID_X0 = (800 - COLS*(CELL_W+GAP) + GAP) // 2
GRID_Y0 = 90

class StageSelectScreen:
    def __init__(self, save_mgr):
        pygame.font.init()
        self.save   = save_mgr
        self.f_big  = pygame.font.SysFont("monospace",26,bold=True)
        self.f_med  = pygame.font.SysFont("monospace",15)
        self.f_sm   = pygame.font.SysFont("monospace",12)
        self.f_num  = pygame.font.SysFont("monospace",20,bold=True)
        self.hov    = -1
        self.scroll = 0    # scroll offset in rows
        self._total_stages = max(30, save_mgr.last_stage+10)
        from src.screens.screens import Button
        self.btn_back = Button(WIDTH//2, HEIGHT-38, 180, 36, "◀  QUAY LẠI")

    def _cell_rect(self, idx):
        col = idx % COLS
        row = idx // COLS - self.scroll
        x = GRID_X0 + col*(CELL_W+GAP)
        y = GRID_Y0 + row*(CELL_H+GAP)
        return pygame.Rect(x, y, CELL_W, CELL_H)

    def run(self, screen, clock):
        """Returns chosen stage number (int) or None (back)."""
        while True:
            clock.tick(FPS)
            mouse = pygame.mouse.get_pos()
            self.hov = -1
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: return None
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE: return None
                    if ev.key == pygame.K_DOWN:   self.scroll+=1
                    if ev.key == pygame.K_UP:     self.scroll=max(0,self.scroll-1)
                if ev.type == pygame.MOUSEWHEEL:
                    self.scroll = max(0, self.scroll - ev.y)
                if ev.type == pygame.MOUSEBUTTONDOWN and ev.button==1:
                    for i in range(self._total_stages):
                        r = self._cell_rect(i)
                        if r.collidepoint(ev.pos):
                            stage = i+1
                            unlocked = stage <= self.save.last_stage+1
                            if unlocked: return stage
                self.btn_back.update(mouse)
                if self.btn_back.clicked(ev): return None
            # Hover
            for i in range(self._total_stages):
                if self._cell_rect(i).collidepoint(mouse): self.hov=i; break
            self.btn_back.update(mouse)
            self._draw(screen)
            pygame.display.update()

    def _draw(self, screen):
        screen.fill(COL_DARK)
        # Title
        t=self.f_big.render("CHỌN ẢI",True,COL_GOLD)
        screen.blit(t,(WIDTH//2-t.get_width()//2, 20))
        prog=self.f_sm.render(f"Đã vượt: {self.save.last_stage} ải   •   Điểm cao: {self.save.best_score}",
                               True,(120,110,160))
        screen.blit(prog,(WIDTH//2-prog.get_width()//2, 56))
        hint=self.f_sm.render("Cuộn chuột để xem thêm",True,(80,72,110))
        screen.blit(hint,(WIDTH//2-hint.get_width()//2,82))

        # Grid
        last = self.save.last_stage
        for i in range(self._total_stages):
            r = self._cell_rect(i)
            if r.y > HEIGHT-60 or r.y+r.h < GRID_Y0-10: continue
            stage    = i+1
            unlocked = stage <= last+1
            is_boss  = (stage % 10 == 0)
            done     = stage <= last
            hov      = (i == self.hov)

            # Cell background
            if not unlocked:
                bg=(20,18,30)
            elif done:
                bg=(25,55,25) if not is_boss else (55,30,15)
            elif hov:
                bg=COL_BTN_HOV
            else:
                bg=COL_BTN

            _rr(screen,bg,r,10)

            # Border colour
            if is_boss and unlocked:
                bc=(220,80,30)
            elif done:
                bc=(60,160,60)
            elif not unlocked:
                bc=(40,35,55)
            else:
                bc=COL_GOLD if hov else COL_BORDER
            _rr(screen,(0,0,0),r,10,2,bc)

            # Stage number
            if not unlocked:
                lock=self.f_num.render("🔒",True,(60,55,80))
                screen.blit(lock,(r.centerx-lock.get_width()//2,r.centery-lock.get_height()//2))
            else:
                nc=(255,220,50) if is_boss else (220,210,255) if not done else (100,220,100)
                nt=self.f_num.render(str(stage),True,nc)
                screen.blit(nt,(r.centerx-nt.get_width()//2,r.y+12))
                # Label
                if is_boss:
                    lb=self.f_sm.render("👑BOSS",True,(255,160,60))
                elif done:
                    lb=self.f_sm.render("✔",True,(80,220,80))
                else:
                    lb=self.f_sm.render("▶ CHƠI",True,(180,200,255))
                screen.blit(lb,(r.centerx-lb.get_width()//2,r.y+40))

        self.btn_back.draw(screen)
