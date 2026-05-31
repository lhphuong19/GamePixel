"""
Inventory + Equipment system + Mid-stage Shop.

Items có 2 loại:
  - Consumable: dùng 1 lần (HP potion, Speed boost...)
  - Passive:    trang bị lâu dài trong ải (ring, amulet...)

Mid-stage shop: xuất hiện sau mỗi 50 kill, mua bằng coin.
"""
import pygame, random
from settings import *

def _rr(s,c,r,rd=6,bw=0,bc=None):
    pygame.draw.rect(s,c,r,border_radius=rd)
    if bw and bc: pygame.draw.rect(s,bc,r,bw,border_radius=rd)

# ── Item definitions ──────────────────────────────────────────────────────────
ITEMS = {
    # Consumables
    "hp_potion":  dict(label="⚗ Thuốc Máu",    type="consumable",
                       desc="+3 HP ngay lập tức", color=(220,50,80),
                       price=20, effect="heal",    value=3),
    "speed_boost":dict(label="💨 Tốc Độ",       type="consumable",
                       desc="+2 speed trong 20s", color=(80,200,255),
                       price=25, effect="speed_temp", value=20),
    "xp_magnet":  dict(label="🧲 Nam Châm XP",  type="consumable",
                       desc="Hút XP tự động 15s", color=(0,220,180),
                       price=30, effect="xp_magnet",  value=15),
    "bomb":       dict(label="💣 Bom",           type="consumable",
                       desc="Nổ diệt mọi quái trên màn", color=(255,140,40),
                       price=40, effect="bomb",    value=1),
    # Passives (lasts whole stage)
    "iron_ring":  dict(label="💍 Nhẫn Sắt",     type="passive",
                       desc="-1 sát thương nhận", color=(180,180,200),
                       price=35, effect="dmg_reduce", value=1),
    "gold_amulet":dict(label="📿 Bùa Vàng",     type="passive",
                       desc="Coin rơi +30%",      color=(220,180,50),
                       price=40, effect="coin_drop",  value=0.30),
    "crit_gem":   dict(label="💎 Đá Chí Mạng",  type="passive",
                       desc="CRIT +15%",          color=(100,200,255),
                       price=50, effect="crit",   value=0.15),
    "blood_ruby": dict(label="🔴 Hồng Ngọc",    type="passive",
                       desc="Hồi 1 HP mỗi 15 kill", color=(200,30,30),
                       price=55, effect="regen_kill", value=15),
    "swift_boots":dict(label="👟 Giày Tốc Biến", type="passive",
                       desc="+2 tốc độ di chuyển", color=(120,220,120),
                       price=45, effect="speed",  value=2),
    "magic_orb":  dict(label="🔮 Ngọc Phép",    type="passive",
                       desc="+2 sát thương vũ khí", color=(160,80,255),
                       price=60, effect="weapon_dmg", value=2),
}

SHOP_POOL_NORMAL = list(ITEMS.keys())
SHOP_POOL_SIZE   = 3   # items shown per shop visit


class Item:
    def __init__(self, item_id):
        self.id   = item_id
        data      = ITEMS[item_id]
        self.label= data["label"]
        self.type = data["type"]
        self.desc = data["desc"]
        self.color= data["color"]
        self.price= data["price"]
        self.effect=data["effect"]
        self.value = data["value"]
        self.used  = False   # for consumables

    def use(self, player, weapon_manager=None):
        """Apply consumable immediately. Returns description of what happened."""
        if self.type != "consumable" or self.used:
            return ""
        self.used = True
        e = self.effect
        if e == "heal":
            player.heal(int(self.value))
            return f"+{int(self.value)} HP"
        if e == "speed_temp":
            player._speed_boost      = self.value
            player._speed_boost_left = self.value
            return f"Tốc độ +2 trong {self.value}s"
        if e == "xp_magnet":
            player._xp_magnet_left = self.value
            return "Nam châm XP bật!"
        if e == "bomb":
            return "BOOM!"   # handled by caller
        return ""


class Inventory:
    def __init__(self):
        self.slots   : list[Item|None] = [None]*MAX_INVENTORY_SLOTS
        self.passives: list[Item]      = []

    def add(self, item: Item):
        """Add item to first empty slot. Returns True if OK."""
        for i,s in enumerate(self.slots):
            if s is None:
                self.slots[i] = item
                if item.type == "passive":
                    self.passives.append(item)
                return True
        return False   # full

    def remove(self, slot_idx):
        item = self.slots[slot_idx]
        if item and item in self.passives:
            self.passives.remove(item)
        self.slots[slot_idx] = None

    def use_slot(self, slot_idx, player, weapon_manager=None):
        item = self.slots[slot_idx]
        if not item or item.type != "consumable": return ""
        result = item.use(player, weapon_manager)
        if item.used:
            self.slots[slot_idx] = None
        return result

    def get_passive_effects(self):
        effects = {}
        for item in self.passives:
            k,v = item.effect, item.value
            effects[k] = effects.get(k,0) + v
        return effects

    def clear(self):
        self.slots    = [None]*MAX_INVENTORY_SLOTS
        self.passives = []


# ── Mid-stage Shop (popup) ─────────────────────────────────────────────────────
class MidStageShop:
    CARD_W=150; CARD_H=190; GAP=18

    def __init__(self):
        pygame.font.init()
        self.f_title= pygame.font.SysFont("monospace",20,bold=True)
        self.f_lbl  = pygame.font.SysFont("monospace",14,bold=True)
        self.f_desc = pygame.font.SysFont("monospace",11)
        self.f_price= pygame.font.SysFont("monospace",13,bold=True)
        self.f_hint = pygame.font.SysFont("monospace",11)
        self.items  : list[Item] = []
        self.hov    = -1
        self.msg    = ""; self.msg_t = 0
        self.open   = False

    def populate(self, stage):
        pool = list(ITEMS.keys())
        random.shuffle(pool)
        self.items  = [Item(k) for k in pool[:SHOP_POOL_SIZE]]
        self.open   = True

    def _card_rects(self):
        n = len(self.items)
        total = n*(self.CARD_W+self.GAP)-self.GAP
        x0 = WIDTH//2-total//2
        return [pygame.Rect(x0+i*(self.CARD_W+self.GAP),
                            HEIGHT//2-self.CARD_H//2, self.CARD_W, self.CARD_H)
                for i in range(n)]

    def handle(self, event, player, inventory, save_mgr):
        """Returns 'close' | None. Modifies player/inventory directly."""
        if not self.open: return None
        rects = self._card_rects()
        if event.type==pygame.MOUSEMOTION:
            self.hov=-1
            for i,r in enumerate(rects):
                if r.collidepoint(event.pos): self.hov=i
        if event.type==pygame.KEYDOWN and event.key in (pygame.K_b, pygame.K_ESCAPE):
            self.open=False; return "close"
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
            for i,r in enumerate(rects):
                if r.collidepoint(event.pos) and i<len(self.items):
                    item=self.items[i]
                    if save_mgr.coins < item.price:
                        self.msg=f"Thiếu {item.price-save_mgr.coins} coin!"
                        self.msg_t=pygame.time.get_ticks()
                    elif not inventory.add(item):
                        self.msg="Túi đồ đầy rồi!"
                        self.msg_t=pygame.time.get_ticks()
                    else:
                        save_mgr.spend_coins(item.price)
                        self.items.pop(i)
                        self.msg=f"Đã mua {item.label}!"
                        self.msg_t=pygame.time.get_ticks()
                    break
            # Close button area (X top-right)
            if pygame.Rect(WIDTH-50,10,40,30).collidepoint(event.pos):
                self.open=False; return "close"
        return None

    def draw(self, screen, save_mgr):
        if not self.open: return
        ov=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
        ov.fill((0,0,0,170)); screen.blit(ov,(0,0))

        # Panel
        pw=len(self.items)*(self.CARD_W+self.GAP)+40
        panel=pygame.Rect(WIDTH//2-pw//2, HEIGHT//2-self.CARD_H//2-48, pw, self.CARD_H+96)
        _rr(screen,COL_PANEL,panel,12)
        _rr(screen,(0,0,0),panel,12,2,COL_BORDER)

        t=self.f_title.render("🛒  CỬA HÀNG GIỮA ẢI",True,COL_GOLD)
        screen.blit(t,(WIDTH//2-t.get_width()//2, panel.y+10))
        ct=self.f_price.render(f"💰 {save_mgr.coins} coin",True,(255,220,50))
        screen.blit(ct,(panel.right-ct.get_width()-12, panel.y+12))

        rects=self._card_rects()
        for i,item in enumerate(self.items):
            r=rects[i]; hov=(i==self.hov)
            bg=COL_BTN_HOV if hov else COL_PANEL
            _rr(screen,bg,r,8)
            _rr(screen,(0,0,0),r,8,2,item.color if hov else COL_BORDER)
            # Icon circle
            pygame.draw.circle(screen,tuple(c//3 for c in item.color),(r.centerx,r.y+36),26)
            pygame.draw.circle(screen,item.color,(r.centerx,r.y+36),26,2)
            ic=self.f_title.render(item.label[0],True,item.color)
            screen.blit(ic,(r.centerx-ic.get_width()//2,r.y+36-ic.get_height()//2))
            # Label
            lt=self.f_lbl.render(item.label[2:],True,(230,220,255))
            screen.blit(lt,(r.centerx-lt.get_width()//2,r.y+68))
            # Type badge
            tc=(100,255,150) if item.type=="consumable" else (180,140,255)
            tb=self.f_desc.render("Tiêu thụ" if item.type=="consumable" else "Bị động",True,tc)
            screen.blit(tb,(r.centerx-tb.get_width()//2,r.y+86))
            # Desc
            dt=self.f_desc.render(item.desc,True,(150,140,180))
            screen.blit(dt,(r.centerx-dt.get_width()//2,r.y+104))
            # Price
            can=save_mgr.coins>=item.price
            pc=self.f_price.render(f"💰{item.price}",True,(255,220,50) if can else (130,100,50))
            screen.blit(pc,(r.centerx-pc.get_width()//2,r.y+144))

        hint=self.f_hint.render("Click mua  │  B / ESC đóng shop",True,(80,72,110))
        screen.blit(hint,(WIDTH//2-hint.get_width()//2,panel.bottom-22))

        # Message
        if self.msg and pygame.time.get_ticks()-self.msg_t<2000:
            mt=self.f_lbl.render(self.msg,True,(255,220,80))
            screen.blit(mt,(WIDTH//2-mt.get_width()//2,panel.bottom+6))

        # Close X
        _rr(screen,(70,30,30),pygame.Rect(WIDTH-50,10,40,28),6)
        xt=self.f_lbl.render("✕",True,(220,100,100))
        screen.blit(xt,(WIDTH-50+20-xt.get_width()//2,14))


# ── Inventory HUD bar ─────────────────────────────────────────────────────────
class InventoryHUD:
    SLOT_SIZE = 34
    GAP       = 4

    def __init__(self):
        pygame.font.init()
        self.f = pygame.font.SysFont("monospace",9)

    def draw(self, screen, inventory, selected=-1):
        n    = MAX_INVENTORY_SLOTS
        total= n*(self.SLOT_SIZE+self.GAP)-self.GAP
        x0   = WIDTH//2-total//2
        y0   = HEIGHT-self.SLOT_SIZE-8

        for i,item in enumerate(inventory.slots):
            x = x0+i*(self.SLOT_SIZE+self.GAP)
            r = pygame.Rect(x,y0,self.SLOT_SIZE,self.SLOT_SIZE)
            bg=(40,32,55) if i!=selected else (60,50,80)
            _rr(screen,bg,r,5)
            _rr(screen,(0,0,0),r,5,1,COL_GOLD if i==selected else COL_BORDER)
            if item:
                col=item.color
                pygame.draw.circle(screen,tuple(c//2 for c in col),r.center,12)
                pygame.draw.circle(screen,col,r.center,12,2)
                t=self.f.render(item.label[0],True,col)
                screen.blit(t,(r.centerx-t.get_width()//2,r.centery-t.get_height()//2))
                # Consumable indicator
                if item.type=="consumable":
                    pygame.draw.circle(screen,(100,255,150),(r.right-6,r.y+6),4)
            # Slot number hint
            ht=self.f.render(str(i+1),True,(60,55,80))
            screen.blit(ht,(r.x+2,r.y+2))
