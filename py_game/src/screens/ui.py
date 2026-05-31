import pygame, os
from settings import *
from src.systems.upgrades import UPGRADE_COLORS, UPGRADE_ICONS, pick_upgrades

IMG_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'images')

def _load(name, size=None):
    try:
        img = pygame.image.load(os.path.join(IMG_DIR, name)).convert_alpha()
        if size: img = pygame.transform.scale(img, size)
        return img
    except: return None

def draw_rounded_rect(surf, color, rect, radius=8, border=0, border_color=None):
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surf, border_color, rect, border, border_radius=radius)

class UI:
    def __init__(self):
        pygame.font.init()
        self.f_big  = pygame.font.SysFont("monospace", 26, bold=True)
        self.f_med  = pygame.font.SysFont("monospace", 17)
        self.f_sm   = pygame.font.SysFont("monospace", 13)
        self.f_xs   = pygame.font.SysFont("monospace", 11)
        self.heart  = _load("ui/heart.png", (18,18))

    # ── HUD ─────────────────────────────────────────────────────────────
    def draw(self, screen, player, score, level, xp, xp_needed, elapsed_sec, weapon_manager):
        # HP bar
        bx, by, bw, bh = 10, 10, 160, 14
        draw_rounded_rect(screen,(50,20,20),(bx,by,bw,bh),4)
        fill = max(0, int(bw * player.hp / player.max_hp))
        draw_rounded_rect(screen, COL_HP_BAR, (bx,by,fill,bh), 4)
        draw_rounded_rect(screen,(200,200,200),(bx,by,bw,bh),4,1,(200,200,200))
        if self.heart:
            screen.blit(self.heart,(bx, by-1))
            t = self.f_sm.render(f"{player.hp}/{player.max_hp}",True,(255,255,255))
            screen.blit(t,(bx+22, by))
        else:
            t = self.f_sm.render(f"HP {player.hp}/{player.max_hp}",True,(255,255,255))
            screen.blit(t,(bx+4, by))

        # XP bar
        xy = by + bh + 4
        draw_rounded_rect(screen,(20,20,50),(bx,xy,bw,8),4)
        xf = int(bw * xp / xp_needed)
        draw_rounded_rect(screen,COL_XP_BAR,(bx,xy,xf,8),4)
        draw_rounded_rect(screen,(80,80,160),(bx,xy,bw,8),4,1,(80,80,160))
        lv = self.f_sm.render(f"Lv{level}",True,(180,200,255))
        screen.blit(lv,(bx+bw+5, xy-1))

        # Weapon icons (bottom left)
        wx_start = 10; wy_pos = HEIGHT - 30
        for kind, count in weapon_manager.summary():
            lbl = {"sword":"⚔","spear":"↑","wand":"✦"}.get(kind, kind[0].upper())
            ic  = self.f_med.render(f"{lbl}×{count}",True,(220,200,255))
            draw_rounded_rect(screen,(30,25,50),(wx_start-2,wy_pos-2,ic.get_width()+8,ic.get_height()+4),4)
            screen.blit(ic,(wx_start, wy_pos))
            wx_start += ic.get_width() + 16

        # Timer (top center)
        mins = elapsed_sec//60; secs = elapsed_sec%60
        tt = self.f_med.render(f"{mins:02d}:{secs:02d}",True,(255,255,255))
        screen.blit(tt,(WIDTH//2 - tt.get_width()//2, 8))

        # Score (top right)
        sc = self.f_med.render(f"Score: {score}",True,(255,220,50))
        screen.blit(sc,(WIDTH-sc.get_width()-10, 8))

    # ── GAME OVER ────────────────────────────────────────────────────────
    def draw_game_over(self, screen, score, elapsed_sec):
        ov = pygame.Surface((WIDTH,HEIGHT), pygame.SRCALPHA)
        ov.fill((0,0,0,170)); screen.blit(ov,(0,0))
        t1 = self.f_big.render("YOU DIED",True,(220,50,50))
        screen.blit(t1,(WIDTH//2-t1.get_width()//2, HEIGHT//2-70))
        mins=elapsed_sec//60; secs=elapsed_sec%60
        t2 = self.f_med.render(f"Score: {score}   Time: {mins:02d}:{secs:02d}",True,(255,255,255))
        screen.blit(t2,(WIDTH//2-t2.get_width()//2, HEIGHT//2-10))
        t3 = self.f_sm.render("Nhấn R để chơi lại  |  ESC thoát",True,(180,180,180))
        screen.blit(t3,(WIDTH//2-t3.get_width()//2, HEIGHT//2+35))

    # ── LEVEL UP BANNER ──────────────────────────────────────────────────
    def draw_level_up(self, screen, level):
        t = self.f_big.render(f"LEVEL UP!  Lv {level}",True,(50,230,255))
        screen.blit(t,(WIDTH//2-t.get_width()//2, HEIGHT//2-20))


# ── UPGRADE MENU SCREEN ──────────────────────────────────────────────────────
class UpgradeMenu:
    CARD_W, CARD_H = 200, 260
    GAP = 24

    def __init__(self):
        pygame.font.init()
        self.f_title = pygame.font.SysFont("monospace", 22, bold=True)
        self.f_label = pygame.font.SysFont("monospace", 15, bold=True)
        self.f_desc  = pygame.font.SysFont("monospace", 12)
        self.f_hint  = pygame.font.SysFont("monospace", 13)
        self.choices  = []
        self.hovered  = -1

    def open(self, weapon_manager):
        self.choices = pick_upgrades(weapon_manager, 3)

    def _card_rects(self):
        total_w = self.CARD_W * 3 + self.GAP * 2
        x0 = WIDTH//2 - total_w//2
        y0 = HEIGHT//2 - self.CARD_H//2
        rects = []
        for i in range(3):
            rects.append(pygame.Rect(x0 + i*(self.CARD_W+self.GAP), y0, self.CARD_W, self.CARD_H))
        return rects

    def handle_event(self, event):
        """Return upgrade id if a card was clicked, else None."""
        rects = self._card_rects()
        if event.type == pygame.MOUSEMOTION:
            self.hovered = -1
            for i, r in enumerate(rects):
                if r.collidepoint(event.pos): self.hovered = i
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(rects):
                if r.collidepoint(event.pos) and i < len(self.choices):
                    return self.choices[i][0]
        return None

    def draw(self, screen):
        # dim background
        ov = pygame.Surface((WIDTH,HEIGHT), pygame.SRCALPHA)
        ov.fill((0,0,0,160)); screen.blit(ov,(0,0))
        # heading
        h = self.f_title.render("✦  CHỌN NÂNG CẤP  ✦", True, COL_GOLD)
        screen.blit(h,(WIDTH//2 - h.get_width()//2, HEIGHT//2 - self.CARD_H//2 - 44))

        rects = self._card_rects()
        for i, (uid, label, desc, cat) in enumerate(self.choices):
            r   = rects[i]
            col = UPGRADE_COLORS.get(cat,(200,200,200))
            hov = (i == self.hovered)
            # card bg
            bg_col = tuple(min(255,c+30) for c in COL_BTN) if hov else COL_PANEL
            draw_rounded_rect(screen, bg_col, r, 10)
            # border glow when hovered
            border_col = col if hov else COL_BORDER
            draw_rounded_rect(screen,(0,0,0,0), r, 10, 2 if not hov else 3, border_col)
            # icon bg circle
            cx = r.x + r.w//2; iy = r.y + 48
            pygame.draw.circle(screen, tuple(c//3 for c in col), (cx, iy), 30)
            pygame.draw.circle(screen, col, (cx, iy), 30, 2)
            ico = self.f_title.render(UPGRADE_ICONS.get(cat,"?"), True, col)
            screen.blit(ico,(cx - ico.get_width()//2, iy - ico.get_height()//2))
            # label
            lbl = self.f_label.render(label, True, (240,230,255))
            screen.blit(lbl,(r.x + r.w//2 - lbl.get_width()//2, r.y + 90))
            # description (word-wrap simple)
            words = desc.split(" "); line=""; lines=[]; max_w=r.w-16
            for w in words:
                test = line + (" " if line else "") + w
                if self.f_desc.size(test)[0] < max_w: line = test
                else: lines.append(line); line=w
            if line: lines.append(line)
            for j,ln in enumerate(lines):
                t = self.f_desc.render(ln, True, (180,170,210))
                screen.blit(t,(r.x+8, r.y+118+j*16))
            # category tag
            tag = self.f_hint.render(cat.upper(), True, col)
            draw_rounded_rect(screen,tuple(c//4 for c in col),(r.x+6,r.y+r.h-26,tag.get_width()+8,18),4)
            screen.blit(tag,(r.x+10, r.y+r.h-24))

        hint = self.f_hint.render("Nhấp để chọn nâng cấp", True, (140,130,160))
        screen.blit(hint,(WIDTH//2 - hint.get_width()//2, HEIGHT//2 + self.CARD_H//2 + 12))
