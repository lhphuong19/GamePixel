"""Main Menu + Settings screens."""
import pygame, os, math
from settings import *

IMG_DIR = os.path.join(os.path.dirname(__file__),'..','..','assets','images')

def _load(name,size=None):
    try:
        img=pygame.image.load(os.path.join(IMG_DIR,name)).convert_alpha()
        if size: img=pygame.transform.scale(img,size)
        return img
    except: return None

def draw_rounded_rect(surf,color,rect,radius=8,border=0,border_color=None):
    pygame.draw.rect(surf,color,rect,border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surf,border_color,rect,border,border_radius=radius)

class Button:
    def __init__(self,x,y,w,h,text,color=None,text_color=None):
        self.rect=pygame.Rect(x-w//2,y-h//2,w,h)
        self.text=text; self.color=color or COL_BTN; self.tc=text_color or COL_BTN_TXT
        self.font=pygame.font.SysFont("monospace",15,bold=True); self.hov=False
    def update(self,mp): self.hov=self.rect.collidepoint(mp)
    def clicked(self,e): return e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and self.hov
    def draw(self,screen):
        col=COL_BTN_HOV if self.hov else self.color
        draw_rounded_rect(screen,col,self.rect,8)
        draw_rounded_rect(screen,(0,0,0),self.rect,8,2,COL_BORDER)
        t=self.font.render(self.text,True,self.tc)
        screen.blit(t,(self.rect.centerx-t.get_width()//2,
                       self.rect.centery-t.get_height()//2))

class MainMenuScreen:
    def __init__(self):
        pygame.font.init()
        self.f_title=pygame.font.SysFont("monospace",48,bold=True)
        self.f_sub  =pygame.font.SysFont("monospace",13)
        self.bg     =_load("world/menu_bg.png",(WIDTH,HEIGHT))
        self.tick   =0
        cx=WIDTH//2
        self.btn_start =Button(cx,275,230,38,"▶  CHƠI NGAY")
        self.btn_daily =Button(cx,319,230,38,"📅  THỬ THÁCH NGÀY")
        self.btn_ach   =Button(cx,363,230,38,"🏆  THÀNH TỰU")
        self.btn_shop  =Button(cx,407,230,38,"🛒  TRANG PHỤC")
        self.btn_skill =Button(cx,451,230,38,"✦  CÂY KỸ NĂNG")
        self.btn_set   =Button(cx,495,230,38,"⚙  CÀI ĐẶT")
        self.btn_quit  =Button(cx,539,230,38,"✕  THOÁT",(70,30,30))
        self.buttons=[self.btn_start,self.btn_daily,self.btn_ach,self.btn_shop,self.btn_skill,self.btn_set,self.btn_quit]
        import random; random.seed(99)
        self.particles=[(random.randint(0,WIDTH),random.randint(0,HEIGHT),
                         __import__('random').uniform(0.3,1.2),random.randint(1,3))
                        for _ in range(40)]

    def run(self,screen,clock):
        while True:
            self.tick+=1; clock.tick(FPS)
            mouse=pygame.mouse.get_pos()
            for e in pygame.event.get():
                if e.type==pygame.QUIT: return 'quit'
                if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE: return 'quit'
                for b in self.buttons:
                    if b.clicked(e):
                        if b is self.btn_start: return 'start'
                        if b is self.btn_daily: return 'daily'
                        if b is self.btn_ach:   return 'achievements'
                        if b is self.btn_shop:  return 'shop'
                        if b is self.btn_skill: return 'skill'
                        if b is self.btn_set:   return 'settings'
                        if b is self.btn_quit:  return 'quit'
            for b in self.buttons: b.update(mouse)
            self._draw(screen); pygame.display.update()

    def _draw(self,screen):
        if self.bg: screen.blit(self.bg,(0,0))
        else: screen.fill(COL_DARK)
        import math
        for i,(px,py,spd,sz) in enumerate(self.particles):
            ny=(py-spd)%HEIGHT; self.particles[i]=(px,ny,spd,sz)
            alpha=120+int(60*math.sin(self.tick/30+i))
            s2=pygame.Surface((sz*2,sz*2),pygame.SRCALPHA)
            pygame.draw.circle(s2,(180,120,255,alpha),(sz,sz),sz)
            screen.blit(s2,(int(px)-sz,int(ny)-sz))
        gc=(int(120+60*math.sin(self.tick/40)),
            int(60+30*math.sin(self.tick/40+1)),
            int(200+55*math.sin(self.tick/40+2)))
        t1=self.f_title.render("PIXEL",True,gc)
        t2=self.f_title.render("SURVIVORS",True,(230,210,255))
        screen.blit(t1,(WIDTH//2-t1.get_width()//2,130))
        screen.blit(t2,(WIDTH//2-t2.get_width()//2,185))
        sub=self.f_sub.render("— Survive as long as you can —",True,(110,100,150))
        screen.blit(sub,(WIDTH//2-sub.get_width()//2,242))
        for b in self.buttons: b.draw(screen)


class SettingsScreen:
    def __init__(self,settings_dict):
        pygame.font.init()
        self.f_title=pygame.font.SysFont("monospace",26,bold=True)
        self.f_lbl  =pygame.font.SysFont("monospace",14)
        self.f_val  =pygame.font.SysFont("monospace",14,bold=True)
        self.f_sm   =pygame.font.SysFont("monospace",11)
        self.bg=_load("world/menu_bg.png",(WIDTH,HEIGHT))
        self.s=settings_dict
        self.btn_back=Button(WIDTH//2,HEIGHT-55,180,38,"◀  QUAY LẠI")

    def run(self,screen,clock):
        while True:
            clock.tick(FPS); mouse=pygame.mouse.get_pos()
            for e in pygame.event.get():
                if e.type==pygame.QUIT: return self.s
                if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE: return self.s
                self.btn_back.update(mouse)
                if self.btn_back.clicked(e): return self.s
                self._handle(e,mouse)
            self.btn_back.update(mouse)
            self._draw(screen); pygame.display.update()

    def _toggle(self,key): self.s[key]=not self.s.get(key,False)

    def _handle(self,ev,mouse):
        if ev.type!=pygame.MOUSEBUTTONDOWN or ev.button!=1: return
        mx,my=ev.pos
        if pygame.Rect(WIDTH//2+28,198,32,26).collidepoint(mx,my):
            self.s["volume"]=min(10,self.s["volume"]+1)
        if pygame.Rect(WIDTH//2-60,198,32,26).collidepoint(mx,my):
            self.s["volume"]=max(0,self.s["volume"]-1)
        gfx=["Low","Normal","High"]
        if pygame.Rect(WIDTH//2-55,258,110,26).collidepoint(mx,my):
            self.s["graphics"]=gfx[(gfx.index(self.s.get("graphics","Normal"))+1)%3]
        fps=[30,60,120]
        if pygame.Rect(WIDTH//2-55,318,110,26).collidepoint(mx,my):
            cur=self.s.get("fps_cap",60)
            self.s["fps_cap"]=fps[(fps.index(cur) if cur in fps else 1)+1 if (fps.index(cur) if cur in fps else 1)<2 else 0]
        for key,_,rect in self._fx_rows():
            if rect.collidepoint(mx,my): self._toggle(key)

    def _fx_rows(self):
        return [
            ("bloom",     "Bloom / Glow",  pygame.Rect(WIDTH//2-55,378,110,24)),
            ("vignette_on","Vignette",     pygame.Rect(WIDTH//2-55,410,110,24)),
            ("scanlines", "Scanlines CRT", pygame.Rect(WIDTH//2-55,442,110,24)),
            ("particles", "Particles",     pygame.Rect(WIDTH//2-55,474,110,24)),
        ]

    def _draw(self,screen):
        if self.bg: screen.blit(self.bg,(0,0))
        else: screen.fill(COL_DARK)
        t=self.f_title.render("CÀI ĐẶT",True,COL_GOLD)
        screen.blit(t,(WIDTH//2-t.get_width()//2,40))
        panel=pygame.Rect(WIDTH//2-185,145,370,370)
        draw_rounded_rect(screen,COL_PANEL,panel,12)
        draw_rounded_rect(screen,(0,0,0),panel,12,2,COL_BORDER)
        # Volume row
        self._row(screen,"🔊  Âm Lượng",182,str(self.s["volume"]),True,198)
        bx=WIDTH//2-55; by=228
        pygame.draw.rect(screen,(50,40,70),(bx,by,110,7),border_radius=4)
        pygame.draw.rect(screen,(100,180,255),(bx,by,int(110*self.s["volume"]/10),7),border_radius=4)
        self._row(screen,"🖥  Đồ Hoạ",248,self.s.get("graphics","Normal"),False,0,True,258)
        self._row(screen,"⏱  FPS",308,str(self.s.get("fps_cap",60)),False,0,True,318)
        # FX toggles
        fl=self.f_lbl.render("✦  Hiệu Ứng",True,(170,150,240))
        screen.blit(fl,(WIDTH//2-fl.get_width()//2,354))
        for key,label,rect in self._fx_rows():
            v=self.s.get(key,True)
            draw_rounded_rect(screen,(30,80,30) if v else (60,30,30),rect,5)
            draw_rounded_rect(screen,(0,0,0),rect,5,1,COL_BORDER)
            tx=self.f_sm.render(("✔ " if v else "✕ ")+label,
                                 True,(100,255,150) if v else (200,100,100))
            screen.blit(tx,(rect.x+5,rect.y+5))
        self.btn_back.draw(screen)

    def _row(self,screen,label,y,value,
             show_arrows=False,ay=0,show_cycle=False,cy=0):
        l=self.f_lbl.render(label,True,(195,185,225))
        screen.blit(l,(WIDTH//2-170,y))
        v=self.f_val.render(value,True,(235,225,255))
        screen.blit(v,(WIDTH//2+85,y))
        if show_arrows:
            draw_rounded_rect(screen,COL_BTN,(WIDTH//2-60,ay,32,26),5)
            m=self.f_val.render("−",True,COL_BTN_TXT)
            screen.blit(m,(WIDTH//2-60+8,ay+4))
            draw_rounded_rect(screen,COL_BTN,(WIDTH//2+28,ay,32,26),5)
            p=self.f_val.render("+",True,COL_BTN_TXT)
            screen.blit(p,(WIDTH//2+28+9,ay+4))
        if show_cycle:
            draw_rounded_rect(screen,COL_BTN,(WIDTH//2-55,cy,110,26),5)
            ct=self.f_lbl.render("◀ "+value+" ▶",True,COL_BTN_TXT)
            screen.blit(ct,(WIDTH//2-ct.get_width()//2,cy+4))
