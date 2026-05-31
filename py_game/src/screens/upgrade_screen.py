"""
upgrade_screen.py — Màn hình chọn nâng cấp GIỮA CÁC GIAI ĐOẠN.

Xuất hiện sau khi hoàn thành giai đoạn 1-14 của mỗi ải.
Người chơi chọn 1 trong 3 nâng cấp, có đếm ngược 20 giây.
Nếu hết giờ → tự chọn ngẫu nhiên.
Khác với UpgradeMenu (popup nhỏ khi lên cấp XP trong game).
"""
import pygame, random, math
from settings import *
from src.systems.upgrades import pick_upgrades, apply_upgrade, UPGRADE_COLORS, UPGRADE_ICONS

def _rr(s,c,r,rd=8,bw=0,bc=None):
    pygame.draw.rect(s,c,r,border_radius=rd)
    if bw and bc: pygame.draw.rect(s,bc,r,bw,border_radius=rd)


class UpgradeScreen:
    """
    Màn hình chọn nâng cấp giữa giai đoạn.
    run() block cho đến khi người chơi chọn hoặc hết giờ.
    """
    CARD_W=195; CARD_H=275; GAP=22; TIMER_SECS=20

    def __init__(self):
        pygame.font.init()
        self.f_title=pygame.font.SysFont("monospace",22,bold=True)
        self.f_label=pygame.font.SysFont("monospace",14,bold=True)
        self.f_desc =pygame.font.SysFont("monospace",11)
        self.f_timer=pygame.font.SysFont("monospace",22,bold=True)
        self.f_sub  =pygame.font.SysFont("monospace",14)
        self.choices=[]; self.hovered=-1

    def run(self, screen, clock, player, weapon_manager, stage, phase, audio=None):
        """Hiện màn chọn nâng cấp. Trả về uid đã chọn (hoặc None nếu thoát)."""
        self.choices=pick_upgrades(weapon_manager,3)
        start=pygame.time.get_ticks(); self.hovered=-1

        while True:
            clock.tick(FPS)
            elapsed=(pygame.time.get_ticks()-start)/1000
            remaining=max(0.0,self.TIMER_SECS-elapsed)

            if remaining<=0:
                if self.choices:
                    uid=random.choice(self.choices)[0]
                    apply_upgrade(uid,player,weapon_manager)
                    return uid
                return None

            mouse=pygame.mouse.get_pos()
            self.hovered=-1
            rects=self._card_rects()
            for i,r in enumerate(rects):
                if r.collidepoint(mouse): self.hovered=i

            for ev in pygame.event.get():
                if ev.type==pygame.QUIT: return None
                if ev.type==pygame.KEYDOWN and ev.key==pygame.K_ESCAPE: return None
                if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
                    for i,r in enumerate(rects):
                        if r.collidepoint(ev.pos) and i<len(self.choices):
                            uid=self.choices[i][0]
                            apply_upgrade(uid,player,weapon_manager)
                            if audio: audio.play("level_up")
                            return uid

            self._draw(screen,stage,phase,remaining)
            pygame.display.update()

    def _card_rects(self):
        n=len(self.choices)
        total=n*(self.CARD_W+self.GAP)-self.GAP
        x0=WIDTH//2-total//2; y0=HEIGHT//2-self.CARD_H//2+10
        return [pygame.Rect(x0+i*(self.CARD_W+self.GAP),y0,self.CARD_W,self.CARD_H)
                for i in range(n)]

    def _draw(self,screen,stage,phase,remaining):
        screen.fill((8,6,16))

        # Tiêu đề
        t=self.f_title.render(
            f"✦  CHỌN NÂNG CẤP  —  Ải {stage}  Giai đoạn {phase}/{PHASES_PER_STAGE}  ✦",
            True,COL_GOLD)
        screen.blit(t,(WIDTH//2-t.get_width()//2,18))

        # Reward info
        xm=round(PHASE_XP_MULT_BASE+(phase-1)*PHASE_XP_MULT_STEP,1)
        cm=round(PHASE_COIN_MULT_BASE+(phase-1)*PHASE_COIN_MULT_STEP,1)
        ri=self.f_sub.render(
            f"Giai đoạn {phase+1} sắp tới  •  XP ×{xm}  •  Vàng ×{cm}",
            True,(140,180,255))
        screen.blit(ri,(WIDTH//2-ri.get_width()//2,50))

        # Timer
        secs=math.ceil(remaining)
        tc=(255,80,80) if secs<=5 else (255,200,80) if secs<=10 else (160,210,255)
        tt=self.f_timer.render(f"⏱ {secs}s",True,tc)
        screen.blit(tt,(WIDTH//2-tt.get_width()//2,74))

        # Timer bar
        ratio=remaining/self.TIMER_SECS
        bw=340; by=100
        _rr(screen,(40,30,55),(WIDTH//2-bw//2,by,bw,8),4)
        _rr(screen,tc,(WIDTH//2-bw//2,by,int(bw*ratio),8),4)

        # Cards
        rects=self._card_rects()
        for i,(uid,label,desc,cat) in enumerate(self.choices):
            r=rects[i]; hov=(i==self.hovered)
            col=UPGRADE_COLORS.get(cat,(200,200,200))
            bg=tuple(min(255,c+30) for c in COL_BTN) if hov else COL_PANEL
            _rr(screen,bg,r,10)
            _rr(screen,(0,0,0),r,10,3 if hov else 2,col)

            # Glow khi hover
            if hov:
                g=pygame.Surface((r.w+10,r.h+10),pygame.SRCALPHA)
                pygame.draw.rect(g,(*col,35),(0,0,r.w+10,r.h+10),border_radius=13)
                screen.blit(g,(r.x-5,r.y-5))

            # Icon
            cx=r.centerx; iy=r.y+54
            pygame.draw.circle(screen,tuple(c//3 for c in col),(cx,iy),32)
            pygame.draw.circle(screen,col,(cx,iy),32,2)
            ico=self.f_title.render(UPGRADE_ICONS.get(cat,"?"),True,col)
            screen.blit(ico,(cx-ico.get_width()//2,iy-ico.get_height()//2))

            # Label
            lt=self.f_label.render(label,True,(240,230,255))
            screen.blit(lt,(cx-lt.get_width()//2,r.y+100))

            # Description (word-wrap)
            words=desc.split(" "); line=""; lines=[]; maxw=r.w-14
            for w in words:
                test=line+(" " if line else "")+w
                if self.f_desc.size(test)[0]<maxw: line=test
                else: lines.append(line); line=w
            if line: lines.append(line)
            for j,ln in enumerate(lines):
                dt=self.f_desc.render(ln,True,(170,160,205))
                screen.blit(dt,(r.x+7,r.y+128+j*16))

            # Category tag
            tag=self.f_desc.render(cat.upper(),True,col)
            _rr(screen,tuple(c//4 for c in col),(r.x+6,r.y+r.h-28,tag.get_width()+8,20),4)
            screen.blit(tag,(r.x+10,r.y+r.h-26))

        hint=self.f_desc.render("Nhấp để chọn  •  Tự động sau khi hết giờ đếm ngược",
                                  True,(80,72,110))
        screen.blit(hint,(WIDTH//2-hint.get_width()//2,HEIGHT-18))
