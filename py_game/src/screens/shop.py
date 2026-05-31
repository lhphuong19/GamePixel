"""Màn hình cửa hàng trang phục — mua bằng coin tích lũy."""
import pygame, os
from settings import *

IMG_DIR = os.path.join(os.path.dirname(__file__),'..','..','assets','images')

def _rr(s,c,r,rd=8,bw=0,bc=None):
    pygame.draw.rect(s,c,r,border_radius=rd)
    if bw and bc: pygame.draw.rect(s,bc,r,bw,border_radius=rd)

def _load(name,size=None):
    try:
        img=pygame.image.load(os.path.join(IMG_DIR,name)).convert_alpha()
        if size: img=pygame.transform.scale(img,size)
        return img
    except: return None

BONUS_LABELS = {
    "hp":    "+{v} HP tối đa",
    "speed": "+{v} Tốc độ",
    "xp":    "XP x{v}",
    "dodge": "Né {pct}%",
    "none":  "Nhân vật cơ bản",
}

class ShopScreen:
    CARD_W=130; CARD_H=200; GAP=20

    def __init__(self, save_mgr):
        pygame.font.init()
        self.save   = save_mgr
        self.f_title= pygame.font.SysFont("monospace",26,bold=True)
        self.f_med  = pygame.font.SysFont("monospace",14,bold=True)
        self.f_sm   = pygame.font.SysFont("monospace",12)
        self.f_coin = pygame.font.SysFont("monospace",17,bold=True)
        self.coin_img=_load("coin.png",(18,18))
        self.skins  = list(COSTUMES)  # list of tuples
        self.imgs   = {c[0]:_load(f"characters/skin_{c[0]}.png",(64,64)) for c in self.skins}
        self.hov    = -1
        self.msg    = ""
        self.msg_t  = 0
        from src.screens.screens import Button
        self.btn_back=Button(WIDTH//2, HEIGHT-40, 180, 36, "◀  QUAY LẠI")

    def _card_rects(self):
        n=len(self.skins)
        total=n*(self.CARD_W+self.GAP)-self.GAP
        x0=WIDTH//2-total//2
        return [pygame.Rect(x0+i*(self.CARD_W+self.GAP), 130, self.CARD_W, self.CARD_H)
                for i in range(n)]

    def run(self, screen, clock):
        """Returns selected skin id after confirm, or None (back)."""
        while True:
            clock.tick(FPS)
            mouse=pygame.mouse.get_pos()
            self.hov=-1
            for i,r in enumerate(self._card_rects()):
                if r.collidepoint(mouse): self.hov=i

            for ev in pygame.event.get():
                if ev.type==pygame.QUIT: return None
                if ev.type==pygame.KEYDOWN and ev.key==pygame.K_ESCAPE: return None
                self.btn_back.update(mouse)
                if self.btn_back.clicked(ev): return None
                if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
                    for i,(cid,lbl,price,bonus,bval,col) in enumerate(self.skins):
                        r=self._card_rects()[i]
                        if not r.collidepoint(ev.pos): continue
                        owned=cid in self.save.owned_skins
                        if owned:
                            self.save.set_skin(cid)
                            self.msg=f"Đã trang bị {lbl}!"; self.msg_t=pygame.time.get_ticks()
                        elif self.save.coins>=price:
                            if self.save.buy_skin(cid,price):
                                self.save.set_skin(cid)
                                self.msg=f"Mua thành công {lbl}!"; self.msg_t=pygame.time.get_ticks()
                        else:
                            need=price-self.save.coins
                            self.msg=f"Thiếu {need} coin!"; self.msg_t=pygame.time.get_ticks()

            self.btn_back.update(mouse)
            self._draw(screen)
            pygame.display.update()

    def _draw(self,screen):
        screen.fill(COL_DARK)
        t=self.f_title.render("🛒  CỬA HÀNG TRANG PHỤC",True,COL_GOLD)
        screen.blit(t,(WIDTH//2-t.get_width()//2,14))

        # ── Coin display box (nổi bật góc trên phải) ──────────────────────
        ct    = self.f_coin.render(f"{self.save.coins}", True,(255,220,50))
        box_w = ct.get_width() + (24 if self.coin_img else 8) + 16
        box_r = pygame.Rect(WIDTH-box_w-10, 10, box_w, 34)
        pygame.draw.rect(screen,(40,32,10),box_r, border_radius=8)
        pygame.draw.rect(screen,(160,120,20),box_r, 2, border_radius=8)
        lbl = self.f_sm.render("Vàng:", True,(180,150,60))
        screen.blit(lbl,(box_r.x+6, box_r.y+4))
        xoff = box_r.x+6
        if self.coin_img:
            screen.blit(self.coin_img,(xoff, box_r.y+16))
            xoff+=20
        screen.blit(ct,(xoff, box_r.y+15))

        for i,(cid,lbl,price,bonus,bval,col) in enumerate(self.skins):
            r=self._card_rects()[i]
            owned   = cid in self.save.owned_skins
            equipped= cid == self.save.skin
            hov     = (i==self.hov)
            can_buy = self.save.coins>=price and not owned

            # Card bg
            bg=tuple(min(255,c//2+20) for c in col) if (equipped or hov) else COL_PANEL
            _rr(screen,bg,r,10)
            bc=COL_GOLD if equipped else (80,220,80) if owned else COL_BORDER
            _rr(screen,(0,0,0),r,10,2 if (equipped or hov) else 1,bc)

            # Skin image
            img=self.imgs.get(cid)
            if img: screen.blit(img,(r.centerx-32,r.y+14))
            else:   pygame.draw.circle(screen,col,(r.centerx,r.y+46),28)

            # Label
            lt=self.f_med.render(lbl,True,(240,230,255))
            screen.blit(lt,(r.centerx-lt.get_width()//2,r.y+88))

            # Bonus
            tmpl=BONUS_LABELS.get(bonus,"")
            if bonus=="dodge": bl=tmpl.format(pct=int(bval*100))
            else:              bl=tmpl.format(v=bval)
            bt=self.f_sm.render(bl,True,(150,230,150))
            screen.blit(bt,(r.centerx-bt.get_width()//2,r.y+108))

            # Price / status
            if equipped:
                st=self.f_sm.render("✔ ĐANG DÙNG",True,(100,255,150))
                screen.blit(st,(r.centerx-st.get_width()//2,r.y+134))
            elif owned:
                st=self.f_sm.render("☑ ĐÃ SỞ HỮU",True,(100,200,255))
                screen.blit(st,(r.centerx-st.get_width()//2,r.y+134))
                st2=self.f_sm.render("Click để trang bị",True,(150,150,200))
                screen.blit(st2,(r.centerx-st2.get_width()//2,r.y+152))
            elif price==0:
                st=self.f_sm.render("MIỄN PHÍ",True,(200,200,200))
                screen.blit(st,(r.centerx-st.get_width()//2,r.y+134))
            else:
                pc=self.f_sm.render(f"💰 {price}",True,(255,220,50) if can_buy else (150,120,50))
                screen.blit(pc,(r.centerx-pc.get_width()//2,r.y+134))
                if not can_buy:
                    lk=self.f_sm.render("🔒",True,(100,80,80))
                    screen.blit(lk,(r.centerx-lk.get_width()//2,r.y+152))

        # Message popup
        if self.msg and pygame.time.get_ticks()-self.msg_t<2500:
            mt=self.f_med.render(self.msg,True,(255,220,100))
            _rr(screen,(30,25,45),(WIDTH//2-mt.get_width()//2-10,
                                   HEIGHT-80,mt.get_width()+20,28),6)
            screen.blit(mt,(WIDTH//2-mt.get_width()//2,HEIGHT-76))

        self.btn_back.draw(screen)
