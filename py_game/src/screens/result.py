"""
result.py — Màn hình kết quả (gộp result_screen.py + daily_result.py).

ResultScreen      : kết quả sau khi chết trong ải thường.
DailyResultScreen : kết quả sau khi hoàn thành Daily Challenge.
Result screen — shown after death or clearing a boss stage."""
import pygame, math
from settings import *
from src.screens.screens import Button

def _rr(s,c,r,rd=8,bw=0,bc=None):
    pygame.draw.rect(s,c,r,border_radius=rd)
    if bw and bc: pygame.draw.rect(s,bc,r,bw,border_radius=rd)

class ResultScreen:
    def __init__(self):
        pygame.font.init()
        self.f_big=pygame.font.SysFont("monospace",26,bold=True)
        self.f_med=pygame.font.SysFont("monospace",15)
        self.f_sm =pygame.font.SysFont("monospace",12)
        self.tick =0

    def run(self, screen, clock, run_data, save_mgr, outcome):
        """outcome: 'death' | 'clear'.  Returns 'retry'|'menu'|'quit'."""
        cx=WIDTH//2
        btn_r=Button(cx-120,HEIGHT-68,200,44,"↺  THỬ LẠI")
        btn_m=Button(cx+120,HEIGHT-68,200,44,"◀  VỀ MENU",(50,30,80))
        new_best=run_data["score"]>save_mgr.best_score and run_data["score"]>0
        while True:
            self.tick+=1; clock.tick(FPS)
            mouse=pygame.mouse.get_pos()
            for e in pygame.event.get():
                if e.type==pygame.QUIT: return "quit"
                if e.type==pygame.KEYDOWN:
                    if e.key==pygame.K_r: return "retry"
                    if e.key in (pygame.K_m,pygame.K_ESCAPE): return "menu"
                btn_r.update(mouse); btn_m.update(mouse)
                if btn_r.clicked(e): return "retry"
                if btn_m.clicked(e): return "menu"
            btn_r.update(mouse); btn_m.update(mouse)
            self._draw(screen,run_data,save_mgr,outcome,new_best,[btn_r,btn_m])
            pygame.display.update()

    def _draw(self,screen,d,save_mgr,outcome,new_best,btns):
        screen.fill(COL_DARK)
        # Animated bg glow circles
        import math
        for i in range(7):
            r=int(55+35*math.sin(self.tick/38+i*0.9))
            a=int(25+18*math.sin(self.tick/28+i))
            col=(80,20,20) if outcome=="death" else (20,60,20)
            s2=pygame.Surface((r*2,r*2),pygame.SRCALPHA)
            pygame.draw.circle(s2,col+(a,),(r,r),r)
            screen.blit(s2,(70+i*96-r,240-r))

        panel=pygame.Rect(WIDTH//2-240,75,480,460)
        _rr(screen,COL_PANEL,panel,14)
        _rr(screen,(0,0,0),panel,14,2,COL_BORDER)

        # Title
        if outcome=="death":
            tc=(220,60,60); tt="💀  GAME OVER"
        else:
            tc=(80,255,130); tt="🏆  VƯỢT ẢI THÀNH CÔNG!"
        t=self.f_big.render(tt,True,tc)
        screen.blit(t,(WIDTH//2-t.get_width()//2,94))

        # Stats rows
        stats=[
            ("Ải đạt được",    str(d.get("stage",1))),
            ("Điểm",           str(d.get("score",0))),
            ("Cấp độ",         str(d.get("level",1))),
            ("Số quái đã diệt",str(d.get("kills",0))),
            ("Thời gian",      self._fmt(d.get("elapsed_sec",0))),
            ("Kỷ lục",         str(save_mgr.best_score)),
        ]
        y0=148
        for i,(lbl,val) in enumerate(stats):
            ry=y0+i*42
            rw=pygame.Rect(WIDTH//2-210,ry,420,34)
            _rr(screen,(35,28,55) if i%2==0 else (28,22,45),rw,6)
            lt=self.f_med.render(lbl,True,(155,145,195))
            screen.blit(lt,(rw.x+10,ry+8))
            vc=(255,220,50) if (lbl=="Kỷ lục" and new_best) else (230,220,255)
            vt=self.f_med.render(val,True,vc)
            screen.blit(vt,(rw.right-vt.get_width()-10,ry+8))

        if new_best:
            nb=self.f_sm.render("★ KỶ LỤC MỚI!",True,(255,220,50))
            screen.blit(nb,(WIDTH//2-nb.get_width()//2,y0+6*42+4))

        # Weapon summary
        ws=d.get("weapon_summary",[])
        if ws:
            wy=y0+6*42+26
            wl=self.f_sm.render("Vũ khí:",True,(130,120,170))
            screen.blit(wl,(WIDTH//2-210,wy))
            icons={"sword":"⚔","spear":"↑","wand":"✦"}
            xo=WIDTH//2-210+58
            for kind,count in ws:
                ic=self.f_med.render(f"{icons.get(kind,'?')}×{count}",True,(200,180,255))
                _rr(screen,(40,32,64),(xo-4,wy-2,ic.get_width()+10,ic.get_height()+4),4)
                screen.blit(ic,(xo,wy)); xo+=ic.get_width()+18

        hint=self.f_sm.render("R = thử lại  │  M / ESC = menu",True,(80,72,110))
        screen.blit(hint,(WIDTH//2-hint.get_width()//2,HEIGHT-98))
        for b in btns: b.draw(screen)

    def _fmt(self,s): return f"{s//60:02d}:{s%60:02d}"


# ── Daily Challenge Result ──────────────────────────────────────────────────
class DailyResultScreen:
    def __init__(self):
        pygame.font.init()
        self.f_big = pygame.font.SysFont("monospace",26,bold=True)
        self.f_med = pygame.font.SysFont("monospace",16)
        self.f_sm  = pygame.font.SysFont("monospace",12)
        self.tick  = 0

    def run(self, screen, clock, result_data, save_mgr):
        """
        result_data: {score, elapsed_sec, kills, stages_cleared,
                      mod_name, mod_color, coins_earned, sp_earned, failed}
        Returns: 'menu'
        """
        from src.screens.screens import Button
        btn = Button(WIDTH//2, HEIGHT-55, 220, 42, "◀  VỀ MENU CHÍNH")
        while True:
            self.tick += 1
            clock.tick(FPS)
            mouse = pygame.mouse.get_pos()
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: return 'menu'
                if ev.type == pygame.KEYDOWN: return 'menu'
                btn.update(mouse)
                if btn.clicked(ev): return 'menu'
            btn.update(mouse)
            self._draw(screen, result_data, save_mgr)
            btn.draw(screen)
            pygame.display.update()

    def _draw(self, screen, d, save_mgr):
        import math
        screen.fill(COL_DARK)

        failed = d.get("failed", False)
        mod_col = d.get("mod_color", (200,200,200))

        # Animated bg circles
        for i in range(6):
            r = int(50+30*math.sin(self.tick/35+i*1.1))
            a = int(20+15*math.sin(self.tick/25+i))
            col = (40,15,15) if failed else (15,40,15)
            s2 = pygame.Surface((r*2,r*2), pygame.SRCALPHA)
            pygame.draw.circle(s2, col+(a,), (r,r), r)
            screen.blit(s2, (60+i*112-r, 260-r))

        # Main panel
        panel = pygame.Rect(WIDTH//2-250, 60, 500, 480)
        _rr(screen, COL_PANEL, panel, 14)
        _rr(screen, (0,0,0), panel, 14, 2, mod_col)

        # Title
        if failed:
            t = self.f_big.render("💀  THỬ THÁCH THẤT BẠI", True, (220,60,60))
        else:
            t = self.f_big.render("🏆  THỬ THÁCH HOÀN THÀNH!", True, (80,255,130))
        screen.blit(t, (WIDTH//2-t.get_width()//2, 78))

        # Modifier badge
        mn = self.f_med.render(d.get("mod_name",""), True, mod_col)
        _rr(screen, tuple(c//4 for c in mod_col),
            (WIDTH//2-mn.get_width()//2-10, 114, mn.get_width()+20, 26), 6)
        screen.blit(mn, (WIDTH//2-mn.get_width()//2, 117))

        # Stats
        stats = [
            ("Điểm số",         str(d.get("score",0))),
            ("Thời gian",        f"{d.get('elapsed_sec',0)//60:02d}:{d.get('elapsed_sec',0)%60:02d}"),
            ("Số quái diệt",     str(d.get("kills",0))),
            ("Ải hoàn thành",    f"{d.get('stages_cleared',0)}/{DAILY_STAGES}"),
            ("Kỷ lục cá nhân",   str(save_mgr.best_score)),
        ]
        y0 = 152
        for i,(lbl,val) in enumerate(stats):
            ry = y0 + i*42
            rw = pygame.Rect(WIDTH//2-210, ry, 420, 34)
            _rr(screen, (35,28,55) if i%2==0 else (28,22,45), rw, 6)
            lt = self.f_med.render(lbl, True, (155,145,195))
            screen.blit(lt, (rw.x+10, ry+8))
            vt = self.f_med.render(val, True, (230,220,255))
            screen.blit(vt, (rw.right-vt.get_width()-10, ry+8))

        # Rewards (only if completed)
        if not failed:
            ry2 = y0 + 5*42 + 8
            rw2 = pygame.Rect(WIDTH//2-210, ry2, 420, 60)
            _rr(screen, (20,55,25), rw2, 8)
            _rr(screen, (0,0,0), rw2, 8, 1, (60,180,60))
            rt = self.f_med.render("🎁  Phần thưởng nhận được:", True, (80,220,130))
            screen.blit(rt, (rw2.x+10, ry2+8))
            rw_line = self.f_med.render(
                f"💰 +{d.get('coins_earned',0)} coin   💡 +{d.get('sp_earned',0)} điểm kỹ năng",
                True, (200,240,200))
            screen.blit(rw_line, (rw2.x+10, ry2+30))
        else:
            fy = y0 + 5*42 + 8
            ft = self.f_sm.render("Hoàn thành tất cả ải để nhận phần thưởng.", True,(160,130,130))
            screen.blit(ft, (WIDTH//2-ft.get_width()//2, fy+15))
