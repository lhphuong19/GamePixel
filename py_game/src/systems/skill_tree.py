"""
Skill Tree — nhiều nhánh, unlock dần bằng skill points.

4 nhánh chính:
  WARRIOR  — HP, defence, melee boost
  ASSASSIN — Speed, crit, dodge
  MAGE     — Weapon speed, radius, magic dmg
  HUNTER   — XP, coin, multi-hit

Mỗi nhánh có 4 tier, mỗi tier 2-3 node.
Node phải unlock cha trước mới mở được.
"""
import pygame, math
from settings import *

# ── Node definitions ─────────────────────────────────────────────────────────
# (id, label, desc, branch, tier, cost, parent_id, effect_key, effect_val)
_NODES = [
    # ── WARRIOR branch ────────────────────────────────────────────────────
    ("w1",  "Tấm Khiên",   "+2 HP tối đa",              "warrior",0,1,None,   "max_hp",    2),
    ("w2",  "Giáp Dày",    "Giảm 1 sát thương nhận",    "warrior",1,2,"w1",   "dmg_reduce",1),
    ("w3",  "Phản Đòn",    "10% phản sát thương",        "warrior",1,2,"w1",   "reflect",   0.10),
    ("w4",  "Bất Khuất",   "+3 HP tối đa, hồi 1 HP",    "warrior",2,3,"w2",   "max_hp",    3),
    ("w5",  "Khiên Thép",  "Bất tử lâu hơn +500ms",     "warrior",2,3,"w3",   "invincible",500),
    ("w6",  "Hào Quang",   "Hồi 1 HP mỗi 10 lần giết",  "warrior",3,4,"w4",   "regen_kill",10),
    ("w7",  "Ý Chí Thép",  "Thoát chết 1 lần / ải",     "warrior",3,4,"w5",   "death_save",1),

    # ── ASSASSIN branch ───────────────────────────────────────────────────
    ("a1",  "Linh Hoạt",   "+1.5 tốc độ di chuyển",     "assassin",0,1,None,  "speed",     1.5),
    ("a2",  "Né Đòn",      "+10% tỉ lệ né",             "assassin",1,2,"a1",  "dodge",     0.10),
    ("a3",  "Đòn Chí Mạng","CRIT +15% (x2 dmg)",        "assassin",1,2,"a1",  "crit",      0.15),
    ("a4",  "Bóng Tối",    "+2 tốc độ, +10% né",        "assassin",2,3,"a2",  "speed",     2.0),
    ("a5",  "Huyết Sát",   "CRIT +20%, stun 0.3s",      "assassin",2,3,"a3",  "crit",      0.20),
    ("a6",  "Vô Hình",     "3s bất tử khi HP < 20%",    "assassin",3,4,"a4",  "low_hp_inv",3000),
    ("a7",  "Thần Tốc",    "Dash khi nhấn Shift",       "assassin",3,4,"a5",  "dash",      1),

    # ── MAGE branch ───────────────────────────────────────────────────────
    ("m1",  "Phép Thuật",  "Tất cả vũ khí +1 sát thương","mage",  0,1,None,   "weapon_dmg",1),
    ("m2",  "Quỹ Đạo Rộng","Bán kính quỹ đạo +20px",   "mage",   1,2,"m1",   "radius",    20),
    ("m3",  "Xoáy Nhanh",  "Tốc độ xoay +30%",          "mage",   1,2,"m1",   "w_speed",   1.30),
    ("m4",  "Bùa Nổ",      "+2 sát thương vũ khí",      "mage",   2,3,"m2",   "weapon_dmg",2),
    ("m5",  "Đa Trường",   "Thêm 1 vũ khí ngẫu nhiên",  "mage",   2,3,"m3",   "add_weapon",1),
    ("m6",  "Hủy Diệt",    "+3 sát thương, vũ khí x1.5x","mage",  3,4,"m4",   "weapon_dmg",3),
    ("m7",  "Thiên Thạch", "Vũ khí xoay gấp đôi tốc độ","mage",  3,4,"m5",   "w_speed",   2.0),

    # ── HUNTER branch ─────────────────────────────────────────────────────
    ("h1",  "Mắt Đại Bàng","XP nhận được x1.3",         "hunter", 0,1,None,   "xp_mult",   1.3),
    ("h2",  "Vận May",     "Coin rơi +20% tỉ lệ",       "hunter", 1,2,"h1",   "coin_drop", 0.20),
    ("h3",  "Săn Mồi",     "Giết quái nhanh: +5% speed","hunter", 1,2,"h1",   "kill_speed",0.05),
    ("h4",  "Kho Báu",     "Coin trị giá x2",           "hunter", 2,3,"h2",   "coin_val",  2.0),
    ("h5",  "Cơn Lốc",     "Mỗi 20 kill: tốc độ +10s", "hunter", 2,3,"h3",   "frenzy",    20),
    ("h6",  "Thợ Săn",     "XP x2, coin x1.5",          "hunter", 3,4,"h4",   "xp_mult",   2.0),
    ("h7",  "Bất Tử Sát",  "Sau khi giết boss: full HP","hunter", 3,4,"h5",   "boss_heal", 1),
]

BRANCH_COLORS = {
    "warrior":  (220, 80,  60),
    "assassin": (80,  200, 160),
    "mage":     (140, 80,  255),
    "hunter":   (220, 180, 60),
}
BRANCH_LABELS = {
    "warrior": "⚔ Chiến Binh",
    "assassin":"🗡 Sát Thủ",
    "mage":    "✦ Pháp Sư",
    "hunter":  "🏹 Thợ Săn",
}
BRANCH_ORDER = ["warrior","assassin","mage","hunter"]


def _rr(s,c,r,rd=6,bw=0,bc=None):
    pygame.draw.rect(s,c,r,border_radius=rd)
    if bw and bc: pygame.draw.rect(s,bc,r,bw,border_radius=rd)


class SkillNode:
    def __init__(self, data):
        (self.id, self.label, self.desc, self.branch,
         self.tier, self.cost, self.parent_id,
         self.effect_key, self.effect_val) = data
        self.unlocked = False
        self.rect     = pygame.Rect(0,0,0,0)


class SkillTree:
    NODE_W = 110; NODE_H = 56
    COL_GAP = 160; ROW_GAP = 74
    PANEL_X = 40; PANEL_Y = 80

    def __init__(self):
        pygame.font.init()
        self.f_title  = pygame.font.SysFont("monospace",24,bold=True)
        self.f_branch = pygame.font.SysFont("monospace",14,bold=True)
        self.f_node   = pygame.font.SysFont("monospace",12,bold=True)
        self.f_desc   = pygame.font.SysFont("monospace",10)
        self.f_cost   = pygame.font.SysFont("monospace",11)
        self.f_pts    = pygame.font.SysFont("monospace",16,bold=True)

        self.nodes  = {n[0]: SkillNode(n) for n in _NODES}
        self.hov    = None
        self.msg    = ""; self.msg_t = 0
        self._layout()

    def _layout(self):
        """Compute screen rect for each node."""
        branch_x = {b: self.PANEL_X + i*(self.COL_GAP+self.NODE_W)
                    for i,b in enumerate(BRANCH_ORDER)}
        for n in self.nodes.values():
            bx = branch_x[n.branch]
            # Tier 0 = top, tier 3 = bottom; 2 columns within tier
            row = n.tier
            # Within each (branch, tier) we have 1-3 nodes — find index
            same = [x for x in self.nodes.values()
                    if x.branch==n.branch and x.tier==n.tier]
            col_in_tier = same.index(n)
            # Offset within tier
            x_off = col_in_tier * (self.NODE_W + 10)
            if len(same) > 1:
                x_off -= (len(same)-1)*(self.NODE_W+10)//2
            nx = bx + x_off
            ny = self.PANEL_Y + 52 + row*(self.NODE_H+self.ROW_GAP)
            n.rect = pygame.Rect(nx, ny, self.NODE_W, self.NODE_H)

    def is_available(self, node_id, owned_nodes):
        n = self.nodes[node_id]
        if n.unlocked: return False
        if n.parent_id is None: return True
        return self.nodes[n.parent_id].unlocked

    def unlock(self, node_id, skill_points):
        n = self.nodes[node_id]
        if n.unlocked: return skill_points, "Đã học rồi!"
        if not self.is_available(node_id, None):
            return skill_points, "Cần học skill cha trước!"
        if skill_points < n.cost:
            return skill_points, f"Cần {n.cost} điểm kỹ năng!"
        n.unlocked = True
        return skill_points - n.cost, f"✔ Học '{n.label}' thành công!"

    def get_unlocked_effects(self):
        effects = {}
        for n in self.nodes.values():
            if n.unlocked:
                k = n.effect_key
                v = n.effect_val
                if k in effects:
                    # Stack: add for most, max for bool
                    if isinstance(v, float) and v < 2:
                        effects[k] = effects[k] + v
                    else:
                        effects[k] = effects[k] + v
                else:
                    effects[k] = v
        return effects

    def to_save(self):
        return [nid for nid,n in self.nodes.items() if n.unlocked]

    def from_save(self, unlocked_list):
        for nid in (unlocked_list or []):
            if nid in self.nodes:
                self.nodes[nid].unlocked = True

    # ── Draw ─────────────────────────────────────────────────────────────
    def draw(self, screen, skill_points):
        screen.fill(COL_DARK)
        # Title + points
        t = self.f_title.render("✦  CÂY KỸ NĂNG  ✦", True, COL_GOLD)
        screen.blit(t,(WIDTH//2-t.get_width()//2, 18))
        pt = self.f_pts.render(f"Điểm kỹ năng: {skill_points}", True,(120,220,255))
        screen.blit(pt,(WIDTH//2-pt.get_width()//2, 50))

        # Branch headers
        for i,b in enumerate(BRANCH_ORDER):
            bx = self.PANEL_X + i*(self.COL_GAP+self.NODE_W)
            col = BRANCH_COLORS[b]
            ht = self.f_branch.render(BRANCH_LABELS[b], True, col)
            screen.blit(ht,(bx, self.PANEL_Y+12))

        # Connectors
        for n in self.nodes.values():
            if n.parent_id:
                p = self.nodes[n.parent_id]
                pc = (int(n.rect.centerx), int(n.rect.centery))
                pp = (int(p.rect.centerx), int(p.rect.centery))
                col = BRANCH_COLORS[n.branch] if n.unlocked else (60,55,80)
                pygame.draw.line(screen, col, pp, pc, 2)

        # Nodes
        for nid, n in self.nodes.items():
            avail = self.is_available(nid, None)
            col   = BRANCH_COLORS[n.branch]

            if n.unlocked:
                bg = tuple(c//3 for c in col)
                bc = col; bw = 2
            elif avail:
                bg = COL_BTN_HOV if nid==self.hov else COL_BTN
                bc = col; bw = 2
            else:
                bg = (18,15,28); bc = (45,40,60); bw = 1

            _rr(screen, bg, n.rect, 7)
            _rr(screen,(0,0,0), n.rect, 7, bw, bc)

            tc = col if (n.unlocked or avail) else (60,55,80)
            lt = self.f_node.render(n.label, True, tc)
            screen.blit(lt,(n.rect.x+4, n.rect.y+4))

            if n.unlocked:
                st = self.f_desc.render("✔", True,(100,255,150))
                screen.blit(st,(n.rect.right-14, n.rect.y+4))
            elif avail:
                ct = self.f_cost.render(f"💡{n.cost}đ", True,(200,180,100))
                screen.blit(ct,(n.rect.right-ct.get_width()-4, n.rect.y+4))

            dt = self.f_desc.render(n.desc[:22], True, (150,140,180))
            screen.blit(dt,(n.rect.x+4, n.rect.y+32))

        # Tooltip on hover
        if self.hov and self.hov in self.nodes:
            n = self.nodes[self.hov]
            self._draw_tooltip(screen, n)

        # Message
        if self.msg and pygame.time.get_ticks()-self.msg_t < 2200:
            mt=self.f_branch.render(self.msg,True,(255,220,80))
            _rr(screen,(30,25,45),(WIDTH//2-mt.get_width()//2-10,
                                   HEIGHT-52,mt.get_width()+20,28),6)
            screen.blit(mt,(WIDTH//2-mt.get_width()//2,HEIGHT-48))

        hint=self.f_desc.render("Click node để học  │  ESC / Q để thoát",
                                  True,(80,72,100))
        screen.blit(hint,(WIDTH//2-hint.get_width()//2,HEIGHT-22))

    def _draw_tooltip(self, screen, n):
        lines = [n.label, n.desc, f"Chi phí: {n.cost} điểm"]
        if n.parent_id:
            lines.append(f"Yêu cầu: {self.nodes[n.parent_id].label}")
        w = max(self.f_branch.size(l)[0] for l in lines) + 20
        h = len(lines)*18+10
        tx = min(n.rect.right+8, WIDTH-w-4)
        ty = max(4, n.rect.y)
        panel=pygame.Rect(tx,ty,w,h)
        _rr(screen,(25,20,40),panel,6)
        _rr(screen,(0,0,0),panel,6,1,BRANCH_COLORS[n.branch])
        for i,l in enumerate(lines):
            c=(240,230,255) if i==0 else (170,160,200)
            t=self.f_desc.render(l,True,c)
            screen.blit(t,(tx+6,ty+4+i*18))

    def handle(self, event, skill_points):
        if event.type==pygame.MOUSEMOTION:
            self.hov=None
            for nid,n in self.nodes.items():
                if n.rect.collidepoint(event.pos): self.hov=nid; break
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
            for nid,n in self.nodes.items():
                if n.rect.collidepoint(event.pos):
                    sp, msg = self.unlock(nid, skill_points)
                    self.msg=msg; self.msg_t=pygame.time.get_ticks()
                    return sp
        return skill_points
