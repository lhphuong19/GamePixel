"""
Pause Menu — nút tạm dừng trên màn hình + phím P.
Gồm: Tiếp tục, Cài đặt (inline), Thoát trò chơi.
"""
import pygame
from settings import *

def _rr(s,c,r,rd=8,bw=0,bc=None):
    pygame.draw.rect(s,c,r,border_radius=rd)
    if bw and bc: pygame.draw.rect(s,bc,r,bw,border_radius=rd)

# ── Nút tạm dừng nhỏ trên màn hình ──────────────────────────────────────────
class PauseButton:
    """Nút ⏸ góc trên phải màn hình."""
    W, H = 38, 28
    MARGIN = 8

    def __init__(self):
        pygame.font.init()
        self.font = pygame.font.SysFont("monospace", 13, bold=True)
        self.rect = pygame.Rect(WIDTH - self.W - self.MARGIN,
                                self.MARGIN, self.W, self.H)
        self.hov  = False

    def update(self, mouse):
        self.hov = self.rect.collidepoint(mouse)

    def clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1 and self.hov)

    def draw(self, surf):
        col = COL_BTN_HOV if self.hov else COL_BTN
        _rr(surf, col, self.rect, 6)
        _rr(surf, (0,0,0), self.rect, 6, 1, COL_BORDER)
        t = self.font.render("⏸", True, COL_BTN_TXT)
        surf.blit(t, (self.rect.centerx - t.get_width()//2,
                      self.rect.centery - t.get_height()//2))


# ── Pause Menu overlay ────────────────────────────────────────────────────────
class PauseMenu:
    # Main items
    MAIN_ITEMS = [
        ("resume",   "▶  TIẾP TỤC"),
        ("settings", "⚙  CÀI ĐẶT"),
        ("menu",     "◀  VỀ MENU"),
        ("quit",     "✕  THOÁT TRÒ CHƠI"),
    ]
    # Settings sub-items (shown when settings is open)
    SET_ITEMS = [
        ("bloom",     ""),
        ("music",     ""),
        ("particles", ""),
        ("back_set",  "◀  QUAY LẠI"),
    ]
    BW, BH = 270, 44

    def __init__(self, app_settings, audio=None):
        pygame.font.init()
        self.s    = app_settings
        self.audio= audio
        self.f_title = pygame.font.SysFont("monospace", 30, bold=True)
        self.f_med   = pygame.font.SysFont("monospace", 16)
        self.f_sm    = pygame.font.SysFont("monospace", 12)
        self.sel     = 0
        self.in_settings = False   # True khi đang xem sub-menu cài đặt

    def _label(self, k):
        def oo(key): return "✔ BẬT" if self.s.get(key, True) else "✕ TẮT"
        if k == "bloom":      return f"Bloom / Shader    {oo('bloom')}"
        if k == "music":      return f"Nhạc nền          {oo('music')}"
        if k == "particles":  return f"Particles         {oo('particles')}"
        return ""

    def _items(self):
        return self.SET_ITEMS if self.in_settings else self.MAIN_ITEMS

    def _rects(self):
        items = self._items()
        y0 = HEIGHT//2 - (len(items)*(self.BH+8))//2 + 40
        return {k: pygame.Rect(WIDTH//2-self.BW//2, y0+i*(self.BH+8), self.BW, self.BH)
                for i,(k,_) in enumerate(items)}

    def _toggle(self, k):
        if k == "bloom":
            self.s["bloom"] = not self.s.get("bloom", True)
            self.s["vignette_on"] = self.s["bloom"]
        elif k == "music":
            self.s["music"] = not self.s.get("music", True)
            if self.audio:
                if self.s["music"]:
                    self.audio.start_bgm(getattr(self.audio,"_bgm_mood","normal") or "normal")
                else:
                    self.audio.stop_bgm()
        elif k == "particles":
            self.s["particles"] = not self.s.get("particles", True)

    def _activate(self, k):
        if k == "resume":   return "resume"
        if k == "menu":     return "menu"
        if k == "quit":     return "quit"
        if k == "settings":
            self.in_settings = True; self.sel = 0; return None
        if k == "back_set":
            self.in_settings = False; self.sel = 0; return None
        self._toggle(k); return None

    def handle(self, event):
        """Returns: None | 'resume' | 'menu' | 'quit'"""
        items = self._items()
        keys  = [k for k,_ in items]
        rects = self._rects()

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_p, pygame.K_ESCAPE):
                if self.in_settings: self.in_settings=False; self.sel=0; return None
                return "resume"
            if event.key == pygame.K_UP:
                self.sel = (self.sel-1) % len(keys)
            if event.key == pygame.K_DOWN:
                self.sel = (self.sel+1) % len(keys)
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self._activate(keys[self.sel])

        if event.type == pygame.MOUSEMOTION:
            for i,(k,r) in enumerate(rects.items()):
                if r.collidepoint(event.pos): self.sel=i

        if event.type == pygame.MOUSEBUTTONDOWN and event.button==1:
            for k,r in rects.items():
                if r.collidepoint(event.pos): return self._activate(k)
        return None

    def draw(self, screen):
        # Dim overlay
        ov = pygame.Surface((WIDTH,HEIGHT), pygame.SRCALPHA)
        ov.fill((0,0,0,165)); screen.blit(ov,(0,0))

        items = self._items()
        panel_h = len(items)*(self.BH+8) + 120
        panel   = pygame.Rect(WIDTH//2-160, HEIGHT//2-panel_h//2, 320, panel_h)
        _rr(screen, COL_PANEL, panel, 14)
        _rr(screen, (0,0,0), panel, 14, 2, COL_BORDER)

        title = "⚙  CÀI ĐẶT" if self.in_settings else "⏸  TẠM DỪNG"
        t = self.f_title.render(title, True, COL_GOLD)
        screen.blit(t,(WIDTH//2-t.get_width()//2, panel.y+16))

        hint = self.f_sm.render("P / ESC = tiếp tục  │  ↑↓ Enter = điều hướng",
                                 True,(90,80,120))
        screen.blit(hint,(WIDTH//2-hint.get_width()//2, panel.y+52))

        rects = self._rects()
        for i,(k,_) in enumerate(items):
            r   = rects[k]
            sel = (i == self.sel)
            # Special color for quit
            bg  = (90,20,20) if k=="quit" and not sel else (COL_BTN_HOV if sel else COL_BTN)
            bc  = (220,60,60) if k=="quit" else (COL_GOLD if sel else COL_BORDER)
            _rr(screen, bg, r, 8)
            _rr(screen, (0,0,0), r, 8, 2 if sel else 1, bc)

            if k in ("bloom","music","particles"):
                lbl = self._label(k)
            else:
                lbl = dict(items)[k]
            col = COL_GOLD if sel else (220,100,100) if k=="quit" else COL_BTN_TXT
            t2  = self.f_med.render(lbl, True, col)
            screen.blit(t2,(r.centerx-t2.get_width()//2,
                            r.centery-t2.get_height()//2))

        # Volume bar in settings
        if self.in_settings:
            by = panel.bottom - 30
            vl = self.f_sm.render(f"🔊 Âm lượng: {self.s.get('volume',5)}/10",
                                   True,(90,80,120))
            screen.blit(vl,(WIDTH//2-vl.get_width()//2, by))
