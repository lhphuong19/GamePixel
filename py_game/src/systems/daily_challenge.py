"""
daily_challenge.py — Hệ thống thử thách hàng ngày.

Mỗi ngày có 1 thử thách khác nhau (seed = ngày trong năm).
Thử thách gồm:
  - 3 ải liên tiếp với modifier đặc biệt
  - Mỗi ngày có tên, mô tả và modifier riêng
  - Hoàn thành → nhận coin + skill points thưởng
  - Bảng xếp hạng top 5 điểm cao nhất lưu vào savegame.json

Modifiers (điều kiện đặc biệt):
  speed_boost   — quái di chuyển nhanh hơn 50%
  tank_only     — chỉ xuất hiện quái tank (máu nhiều)
  fast_only     — chỉ quái fast (đông và nhanh)
  no_coin       — không rơi coin
  double_boss   — phase boss xuất hiện 2 boss
  glass_cannon  — player +50% sát thương, -50% HP
  xp_rush       — XP ×3 nhưng quái spawn 2× nhanh hơn
  fog_of_war    — minimap bị tắt
  one_weapon    — chỉ được dùng 1 loại vũ khí ngẫu nhiên
  horde         — số quái mỗi phase tăng gấp đôi
"""
import datetime, random, json, os
from settings import *


# ── Modifier definitions ───────────────────────────────────────────────────────
ALL_MODIFIERS = [
    {
        "id":    "speed_boost",
        "name":  "⚡ Cơn Lốc",
        "desc":  "Tất cả kẻ thù di chuyển nhanh hơn 50%",
        "color": (255, 160, 50),
        "apply": lambda stage_params: _apply_speed(stage_params, 1.5),
    },
    {
        "id":    "tank_only",
        "name":  "🛡 Đội Quân Thép",
        "desc":  "Chỉ xuất hiện quái Tank — chậm nhưng máu rất nhiều",
        "color": (100, 120, 220),
        "apply": lambda p: p.update({"force_etype": "tank"}) or p,
    },
    {
        "id":    "fast_only",
        "name":  "💨 Bầy Tốc Chiến",
        "desc":  "Chỉ xuất hiện quái Fast — đông và rất nhanh",
        "color": (255, 200, 80),
        "apply": lambda p: p.update({"force_etype": "fast"}) or p,
    },
    {
        "id":    "no_coin",
        "name":  "💸 Không Xu Dính Túi",
        "desc":  "Quái không rơi coin, nhưng XP tăng gấp đôi",
        "color": (180, 80, 80),
        "apply": lambda p: p.update({"coin_chance": 0.0, "xp_bonus": 2.0}) or p,
    },
    {
        "id":    "glass_cannon",
        "name":  "💎 Hủy Diệt Hoặc Chết",
        "desc":  "Player: sát thương ×2 nhưng HP tối đa giảm 50%",
        "color": (200, 60, 200),
        "apply": lambda p: p.update({"player_dmg_mult": 2.0, "player_hp_mult": 0.5}) or p,
    },
    {
        "id":    "xp_rush",
        "name":  "🌟 Cơn Lốc Kinh Nghiệm",
        "desc":  "XP ×3 nhưng quái spawn nhanh gấp đôi",
        "color": (80, 220, 180),
        "apply": lambda p: p.update({"xp_bonus": 3.0, "spawn_speed_mult": 2.0}) or p,
    },
    {
        "id":    "horde",
        "name":  "🌊 Đại Hồng Thủy",
        "desc":  "Số quái mỗi giai đoạn tăng gấp đôi",
        "color": (220, 80, 80),
        "apply": lambda p: p.update({"kill_target_mult": 2.0, "max_screen_mult": 2.0}) or p,
    },
    {
        "id":    "fog_of_war",
        "name":  "🌫 Sương Mù Chiến Tranh",
        "desc":  "Minimap bị tắt — chiến đấu hoàn toàn theo bản năng",
        "color": (140, 140, 180),
        "apply": lambda p: p.update({"no_minimap": True}) or p,
    },
    {
        "id":    "one_weapon",
        "name":  "⚔ Độc Cô Cầu Bại",
        "desc":  "Chỉ được dùng 1 loại vũ khí (ngẫu nhiên theo ngày)",
        "color": (220, 180, 60),
        "apply": lambda p: p.update({"one_weapon": True}) or p,
    },
    {
        "id":    "double_boss",
        "name":  "👑 Song Vương",
        "desc":  "Giai đoạn boss xuất hiện 2 boss cùng lúc",
        "color": (255, 60, 60),
        "apply": lambda p: p.update({"double_boss": True}) or p,
    },
]

def _apply_speed(params, mult):
    params["enemy_speed_mult"] = mult
    return params


# ── Daily seed & selection ─────────────────────────────────────────────────────
def _today_seed():
    """Seed dựa theo ngày — đổi lúc 00:00 mỗi ngày."""
    d = datetime.date.today()
    return d.year * 10000 + d.month * 100 + d.day

def _today_str():
    d = datetime.date.today()
    return d.strftime("%d/%m/%Y")

def get_daily_config():
    """
    Trả về config cho thử thách hôm nay:
    {seed, date_str, modifier, stages, stage_list, modifier_params}
    """
    seed = _today_seed()
    rng  = random.Random(seed)

    # Chọn 1 modifier ngẫu nhiên theo ngày
    mod = rng.choice(ALL_MODIFIERS)

    # 3 ải ngẫu nhiên (không trùng, range 1-10)
    stages = sorted(rng.sample(range(1, 11), DAILY_STAGES))

    # Tạo modifier params
    params = {
        "enemy_speed_mult":  1.0,
        "force_etype":       None,
        "coin_chance":       COIN_DROP_CHANCE,
        "xp_bonus":          1.0,
        "spawn_speed_mult":  1.0,
        "kill_target_mult":  1.0,
        "max_screen_mult":   1.0,
        "player_dmg_mult":   1.0,
        "player_hp_mult":    1.0,
        "no_minimap":        False,
        "one_weapon":        False,
        "double_boss":       False,
    }
    mod["apply"](params)

    # Vũ khí duy nhất nếu one_weapon
    if params["one_weapon"]:
        weapon_choices = ["sword","spear","wand","hammer","boomerang",
                          "shield","dual_sword","lightning"]
        params["forced_weapon"] = rng.choice(weapon_choices)

    return {
        "seed":     seed,
        "date_str": _today_str(),
        "modifier": mod,
        "stages":   stages,
        "params":   params,
    }


# ── Leaderboard ───────────────────────────────────────────────────────────────
class DailyLeaderboard:
    """
    Lưu top DAILY_LEADERBOARD_SIZE kết quả vào save_mgr.data["daily_scores"].
    Format: [{"date": "dd/mm/yyyy", "score": int, "time": secs, "mod": str}, ...]
    """
    def __init__(self, save_mgr):
        self.save = save_mgr
        if "daily_scores" not in self.save.data:
            self.save.data["daily_scores"] = []
        if "daily_completed" not in self.save.data:
            self.save.data["daily_completed"] = ""   # last completed date str

    def add_result(self, date_str, score, elapsed_sec, mod_name):
        scores = self.save.data["daily_scores"]
        scores.append({
            "date":  date_str,
            "score": score,
            "time":  elapsed_sec,
            "mod":   mod_name,
        })
        # Sort by score desc, keep top N
        scores.sort(key=lambda x: x["score"], reverse=True)
        self.save.data["daily_scores"] = scores[:DAILY_LEADERBOARD_SIZE]
        self.save.data["daily_completed"] = date_str
        self.save.save()

    def is_completed_today(self):
        return self.save.data.get("daily_completed","") == _today_str()

    def get_scores(self):
        return self.save.data.get("daily_scores", [])

    def get_best_today(self):
        today = _today_str()
        scores = [s for s in self.get_scores() if s["date"]==today]
        return scores[0] if scores else None


# ── Daily Challenge screen ─────────────────────────────────────────────────────
import pygame

def _rr(s,c,r,rd=8,bw=0,bc=None):
    pygame.draw.rect(s,c,r,border_radius=rd)
    if bw and bc: pygame.draw.rect(s,bc,r,bw,border_radius=rd)


class DailyScreen:
    """
    Màn hình thông tin + bảng xếp hạng Daily Challenge.
    Hiển thị:
      - Tên modifier + mô tả hôm nay
      - 3 ải cần vượt
      - Phần thưởng
      - Bảng xếp hạng top 5
      - Nút Bắt đầu / Đã hoàn thành hôm nay
    """
    def __init__(self, save_mgr):
        pygame.font.init()
        self.save  = save_mgr
        self.lb    = DailyLeaderboard(save_mgr)
        self.cfg   = get_daily_config()
        self.f_big  = pygame.font.SysFont("monospace",22,bold=True)
        self.f_med  = pygame.font.SysFont("monospace",15)
        self.f_sm   = pygame.font.SysFont("monospace",12)
        self.f_xs   = pygame.font.SysFont("monospace",11)

        from src.screens.screens import Button
        done = self.lb.is_completed_today()
        self.btn_start = Button(WIDTH//2, HEIGHT-52, 240, 44,
                                "✔ ĐÃ HOÀN THÀNH HÔM NAY" if done else "▶  BẮT ĐẦU THỬ THÁCH",
                                (30,80,30) if not done else (50,50,80))
        self.btn_back  = Button(WIDTH//2, HEIGHT-52+54, 200, 36, "◀  QUAY LẠI")
        self.done      = done

    def run(self, screen, clock):
        """Returns 'start' | 'back'"""
        while True:
            clock.tick(FPS)
            mouse = pygame.mouse.get_pos()
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: return "back"
                if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                    return "back"
                self.btn_start.update(mouse); self.btn_back.update(mouse)
                if self.btn_back.clicked(ev): return "back"
                if self.btn_start.clicked(ev) and not self.done: return "start"
            self.btn_start.update(mouse); self.btn_back.update(mouse)
            self._draw(screen)
            pygame.display.update()

    def _draw(self, screen):
        screen.fill(COL_DARK)
        cfg  = self.cfg
        mod  = cfg["modifier"]
        col  = mod["color"]

        # Header
        t = self.f_big.render(f"📅  THỬ THÁCH HÀNG NGÀY  —  {cfg['date_str']}", True, COL_GOLD)
        screen.blit(t,(WIDTH//2-t.get_width()//2, 18))

        # Modifier panel
        mp = pygame.Rect(WIDTH//2-280, 52, 560, 110)
        _rr(screen, tuple(c//4 for c in col), mp, 10)
        _rr(screen,(0,0,0), mp, 10, 2, col)

        mn = self.f_big.render(mod["name"], True, col)
        screen.blit(mn,(mp.centerx-mn.get_width()//2, mp.y+10))
        md = self.f_med.render(mod["desc"], True, (210,200,240))
        screen.blit(md,(mp.centerx-md.get_width()//2, mp.y+48))

        # Stages to complete
        st_lbl = self.f_sm.render("Các ải cần vượt:", True,(160,150,200))
        screen.blit(st_lbl,(mp.x+12, mp.y+78))
        xoff = mp.x+140
        for stg in cfg["stages"]:
            sb = self.f_sm.render(f"Ải {stg}", True, COL_GOLD)
            _rr(screen,(40,32,60),(xoff-4,mp.y+74,sb.get_width()+10,22),4)
            screen.blit(sb,(xoff,mp.y+76))
            xoff += sb.get_width()+20

        # Rewards
        rw = pygame.Rect(WIDTH//2-280, 172, 560, 56)
        _rr(screen,(25,40,25),rw,8)
        _rr(screen,(0,0,0),rw,8,1,(60,160,60))
        rl = self.f_med.render(
            f"Phần thưởng: 💰 {DAILY_REWARD_COINS} coin   +   💡 {DAILY_REWARD_SP} điểm kỹ năng",
            True,(80,220,130))
        screen.blit(rl,(rw.centerx-rl.get_width()//2, rw.y+18))

        # One-weapon notice
        if cfg["params"].get("one_weapon"):
            fw = cfg["params"].get("forced_weapon","?")
            wl = self.f_sm.render(f"⚔ Vũ khí bắt buộc hôm nay: {fw.upper()}", True,(255,200,80))
            screen.blit(wl,(WIDTH//2-wl.get_width()//2, 234))

        # Leaderboard
        lb_y = 256
        lh = self.f_med.render("🏆  BẢNG XẾP HẠNG CÁ NHÂN  (top 5)", True,(200,180,120))
        screen.blit(lh,(WIDTH//2-lh.get_width()//2, lb_y))

        scores = self.lb.get_scores()
        if not scores:
            nt = self.f_sm.render("Chưa có kết quả nào. Hãy là người đầu tiên!",
                                   True,(100,90,130))
            screen.blit(nt,(WIDTH//2-nt.get_width()//2, lb_y+30))
        else:
            for i,s in enumerate(scores[:5]):
                row_y = lb_y + 28 + i*32
                rr2   = pygame.Rect(WIDTH//2-240, row_y, 480, 28)
                bg    = (35,28,50) if i%2==0 else (28,22,42)
                _rr(screen,bg,rr2,5)
                rank_col = [(255,215,0),(192,192,192),(205,127,50),(180,180,180),(180,180,180)][i]
                rt = self.f_sm.render(f"#{i+1}", True, rank_col)
                screen.blit(rt,(rr2.x+8, row_y+6))
                dt = self.f_sm.render(s["date"], True,(130,120,160))
                screen.blit(dt,(rr2.x+40, row_y+6))
                sc = self.f_med.render(str(s["score"]), True,(240,230,255))
                screen.blit(sc,(rr2.x+140, row_y+4))
                tm = self.f_sm.render(f"{s['time']//60:02d}:{s['time']%60:02d}", True,(160,150,190))
                screen.blit(tm,(rr2.x+240, row_y+6))
                ml = self.f_xs.render(s.get("mod","?")[:28], True,(120,110,150))
                screen.blit(ml,(rr2.x+300, row_y+8))

        # Completed badge
        if self.done:
            bd = self.f_med.render("✔ Đã hoàn thành hôm nay!", True,(80,220,130))
            _rr(screen,(20,60,20),(WIDTH//2-bd.get_width()//2-10,HEIGHT-110,
                                   bd.get_width()+20,30),6)
            screen.blit(bd,(WIDTH//2-bd.get_width()//2, HEIGHT-106))

        self.btn_start.draw(screen)
        self.btn_back.draw(screen)
