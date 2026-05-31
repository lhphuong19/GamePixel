"""
achievements.py — Hệ thống thành tựu (Achievements).

28 thành tựu chia thành 6 danh mục:
  ⚔ Chiến Đấu   — tiêu diệt quái các loại
  🏯 Tiến Trình  — vượt ải, hoàn thành giai đoạn
  💰 Tài Sản     — tích lũy coin, điểm số
  🔮 Vũ Khí      — sử dụng vũ khí đặc biệt
  📅 Thử Thách   — daily challenge, streak
  🛡 Sinh Tồn    — không bị đánh, HP thấp, v.v.

Mỗi achievement có thể có nhiều cấp độ (tier):
  Ví dụ "Sát Thủ": 100 → 500 → 2000 → 5000 kill

Phần thưởng mỗi cấp: +30 coin + 1 skill point

AchievementTracker:
  - Lưu stats thô: total_kills, stage_clears, ...
  - Kiểm tra và unlock thành tựu mỗi lần stats cập nhật
  - Persist qua save_manager.data["achievements"]
  - notify_queue: danh sách thành tựu vừa unlock để hiện popup
"""
import pygame
from settings import *

# ── Achievement definitions ───────────────────────────────────────────────────
# (id, category, name, desc_template, icon, tiers)
# tiers: list of (threshold, label)
ACHIEVEMENTS = [

    # ⚔ CHIẾN ĐẤU
    ("kills_100",    "combat",   "Tập Sự Sát Nhân",
     "Tiêu diệt {0} kẻ thù",      "⚔",
     [(100,"Đồng"),(500,"Bạc"),(2000,"Vàng"),(5000,"Kim Cương")],
     "total_kills"),

    ("boss_kills",   "combat",   "Kẻ Giết Boss",
     "Tiêu diệt {0} boss",         "👑",
     [(1,"Đồng"),(5,"Bạc"),(15,"Vàng"),(30,"Kim Cương")],
     "boss_kills"),

    ("tank_kills",   "combat",   "Phá Giáp",
     "Tiêu diệt {0} quái Tank",    "🛡",
     [(20,"Đồng"),(100,"Bạc"),(300,"Vàng"),(600,"Kim Cương")],
     "tank_kills"),

    ("fast_kills",   "combat",   "Bắt Gió",
     "Tiêu diệt {0} quái Fast",    "💨",
     [(30,"Đồng"),(150,"Bạc"),(500,"Vàng"),(1000,"Kim Cương")],
     "fast_kills"),

    ("ranged_kills", "combat",   "Khắc Chế Xạ Thủ",
     "Tiêu diệt {0} quái Ranged",  "🎯",
     [(10,"Đồng"),(50,"Bạc"),(150,"Vàng"),(300,"Kim Cương")],
     "ranged_kills"),

    ("phase14_kills","combat",   "Nghiền Nát",
     "Tiêu diệt quái ở giai đoạn 14 ({0} lần)",  "💥",
     [(1,"Đồng"),(10,"Bạc"),(30,"Vàng"),(60,"Kim Cương")],
     "phase14_clears"),

    # 🏯 TIẾN TRÌNH
    ("stage_clear",  "progress", "Chinh Phục",
     "Hoàn thành {0} ải",          "🏯",
     [(1,"Đồng"),(5,"Bạc"),(15,"Vàng"),(30,"Kim Cương")],
     "stages_cleared"),

    ("phase_clear",  "progress", "Kiên Trì",
     "Hoàn thành {0} giai đoạn",   "📍",
     [(15,"Đồng"),(75,"Bạc"),(225,"Vàng"),(450,"Kim Cương")],
     "phases_cleared"),

    ("stage10",      "progress", "Thập Lực",
     "Vượt ải số {0}",             "🔟",
     [(5,"Đồng"),(10,"Bạc"),(20,"Vàng"),(30,"Kim Cương")],
     "max_stage"),

    ("no_damage_phase","progress","Vũ Điệu Tử Thần",
     "Hoàn thành {0} giai đoạn mà không bị đánh", "🌟",
     [(1,"Đồng"),(5,"Bạc"),(15,"Vàng"),(30,"Kim Cương")],
     "no_damage_phases"),

    # 💰 TÀI SẢN
    ("coins_earned", "wealth",   "Thương Nhân",
     "Tích lũy {0} coin tổng cộng","💰",
     [(100,"Đồng"),(500,"Bạc"),(2000,"Vàng"),(5000,"Kim Cương")],
     "total_coins_earned"),

    ("score_high",   "wealth",   "Điểm Cao",
     "Đạt {0} điểm trong 1 lần chơi","🏆",
     [(1000,"Đồng"),(5000,"Bạc"),(15000,"Vàng"),(30000,"Kim Cương")],
     "best_score"),

    ("buy_skins",    "wealth",   "Nhà Thời Trang",
     "Mua {0} trang phục",         "👕",
     [(1,"Đồng"),(2,"Bạc"),(3,"Vàng"),(4,"Kim Cương")],
     "skins_bought"),

    ("use_items",    "wealth",   "Nhà Giả Kim",
     "Dùng {0} item từ túi đồ",    "⚗",
     [(5,"Đồng"),(20,"Bạc"),(60,"Vàng"),(120,"Kim Cương")],
     "items_used"),

    # 🔮 VŨ KHÍ
    ("weapons_owned","weapon",   "Kho Vũ Khí",
     "Đồng thời sở hữu {0} loại vũ khí khác nhau","🔮",
     [(3,"Đồng"),(5,"Bạc"),(7,"Vàng"),(8,"Kim Cương")],
     "max_weapon_types"),

    ("upgrade_count","weapon",   "Nâng Cấp Sư",
     "Chọn {0} nâng cấp vũ khí",   "⬆",
     [(10,"Đồng"),(40,"Bạc"),(100,"Vàng"),(200,"Kim Cương")],
     "upgrades_chosen"),

    ("skill_unlocks","weapon",   "Cây Kỹ Năng",
     "Mở khóa {0} skill trong skill tree","✦",
     [(3,"Đồng"),(8,"Bạc"),(16,"Vàng"),(28,"Kim Cương")],
     "skills_unlocked"),

    ("lightning_kills","weapon", "Thiên Lôi",
     "Tiêu diệt {0} quái bằng Lightning","⚡",
     [(10,"Đồng"),(50,"Bạc"),(150,"Vàng"),(300,"Kim Cương")],
     "lightning_kills"),

    ("hammer_kills", "weapon",   "Đập Tan",
     "Tiêu diệt {0} quái bằng Hammer","🔨",
     [(10,"Đồng"),(50,"Bạc"),(150,"Vàng"),(300,"Kim Cương")],
     "hammer_kills"),

    # 📅 THỬ THÁCH
    ("daily_complete","challenge","Thử Thách Viên",
     "Hoàn thành {0} Daily Challenge","📅",
     [(1,"Đồng"),(5,"Bạc"),(15,"Vàng"),(30,"Kim Cương")],
     "daily_completions"),

    ("daily_score",  "challenge","Thách Đấu Cao Thủ",
     "Đạt {0} điểm trong Daily Challenge","🌟",
     [(500,"Đồng"),(2000,"Bạc"),(6000,"Vàng"),(12000,"Kim Cương")],
     "daily_best_score"),

    ("daily_all_mods","challenge","Trải Nghiệm Đầy Đủ",
     "Chơi {0} modifier khác nhau trong Daily", "🎲",
     [(3,"Đồng"),(6,"Bạc"),(8,"Vàng"),(10,"Kim Cương")],
     "daily_mods_played"),

    # 🛡 SINH TỒN
    ("low_hp_clear", "survival", "Cạn Máu Vẫn Chiến",
     "Vượt giai đoạn với HP ≤1 ({0} lần)",  "❤",
     [(1,"Đồng"),(5,"Bạc"),(15,"Vàng"),(30,"Kim Cương")],
     "low_hp_clears"),

    ("speed_level",  "survival", "Siêu Tốc",
     "Đạt tốc độ di chuyển {0}",   "🚀",
     [(7,"Đồng"),(9,"Bạc"),(12,"Vàng"),(15,"Kim Cương")],
     "max_speed"),

    ("level_up",     "survival", "Kinh Nghiệm Dày Dặn",
     "Đạt cấp {0} trong 1 lần chơi","⭐",
     [(5,"Đồng"),(10,"Bạc"),(20,"Vàng"),(30,"Kim Cương")],
     "max_level"),

    ("total_playtime","survival","Lão Làng",
     "Chơi tổng cộng {0} phút",    "⏰",
     [(30,"Đồng"),(120,"Bạc"),(360,"Vàng"),(720,"Kim Cương")],
     "total_playtime_mins"),

    ("death_saves",  "survival", "Không Thể Bị Giết",
     "Kích hoạt Death Save {0} lần (skill Chiến Binh)","💀",
     [(1,"Đồng"),(3,"Bạc"),(7,"Vàng"),(15,"Kim Cương")],
     "death_saves_used"),

    ("combo_kills",  "survival", "Sát Thủ Liên Hoàn",
     "Tiêu diệt {0} quái trong 3 giây",    "🌀",
     [(5,"Đồng"),(10,"Bạc"),(20,"Vàng"),(40,"Kim Cương")],
     "best_combo"),
]

CAT_COLORS = {
    "combat":   (220, 80,  80),
    "progress": (80,  180, 255),
    "wealth":   (220, 180, 60),
    "weapon":   (180, 80,  255),
    "challenge":(80,  220, 160),
    "survival": (255, 140, 60),
}
CAT_LABELS = {
    "combat":   "⚔ Chiến Đấu",
    "progress": "🏯 Tiến Trình",
    "wealth":   "💰 Tài Sản",
    "weapon":   "🔮 Vũ Khí",
    "challenge":"📅 Thử Thách",
    "survival": "🛡 Sinh Tồn",
}
TIER_COLORS = {
    "Đồng":       (180, 120, 60),
    "Bạc":        (180, 180, 190),
    "Vàng":       (220, 180, 50),
    "Kim Cương":  (100, 200, 255),
}


# ── AchievementTracker ────────────────────────────────────────────────────────
class AchievementTracker:
    """
    Theo dõi stats và kiểm tra achievement unlock.
    Lưu vào save_mgr.data["ach_stats"] và save_mgr.data["ach_unlocked"].
    notify_queue: list of (ach_id, tier_label, name, icon) vừa unlock.
    """

    _DEFAULT_STATS = {
        "total_kills": 0, "boss_kills": 0, "tank_kills": 0,
        "fast_kills": 0,  "ranged_kills": 0, "lightning_kills": 0,
        "hammer_kills": 0, "phase14_clears": 0,
        "stages_cleared": 0, "phases_cleared": 0, "max_stage": 0,
        "no_damage_phases": 0, "low_hp_clears": 0,
        "total_coins_earned": 0, "best_score": 0,
        "skins_bought": 0, "items_used": 0,
        "max_weapon_types": 0, "upgrades_chosen": 0,
        "skills_unlocked": 0, "max_level": 0, "max_speed": 0,
        "total_playtime_mins": 0, "death_saves_used": 0,
        "best_combo": 0, "daily_completions": 0,
        "daily_best_score": 0, "daily_mods_played": 0,
    }

    def __init__(self, save_mgr):
        self.save = save_mgr
        if "ach_stats" not in self.save.data:
            self.save.data["ach_stats"] = dict(self._DEFAULT_STATS)
        if "ach_unlocked" not in self.save.data:
            self.save.data["ach_unlocked"] = {}  # {ach_id: tier_index (0-based)}
        self.notify_queue = []   # list of (ach_id, tier_label, name, icon)
        self._combo_kills  = 0
        self._combo_timer  = 0

    @property
    def stats(self): return self.save.data["ach_stats"]
    @property
    def unlocked(self): return self.save.data["ach_unlocked"]

    # ── Stat updaters (call from main.py / run_full_stage) ────────────────
    def on_kill(self, etype="normal", weapon_kind=None):
        s = self.stats
        s["total_kills"] += 1
        if etype == "boss":    s["boss_kills"] += 1
        elif etype == "tank":  s["tank_kills"] += 1
        elif etype == "fast":  s["fast_kills"] += 1
        elif etype == "ranged":s["ranged_kills"] += 1
        if weapon_kind == "lightning": s["lightning_kills"] += 1
        if weapon_kind == "hammer":    s["hammer_kills"] += 1
        # Combo tracking
        import pygame as _pg
        now = _pg.time.get_ticks()
        if now - self._combo_timer <= 3000:
            self._combo_kills += 1
        else:
            self._combo_kills = 1
        self._combo_timer = now
        if self._combo_kills > s["best_combo"]:
            s["best_combo"] = self._combo_kills
        self._check()

    def on_phase_clear(self, phase, player_hp, player_max_hp):
        s = self.stats
        s["phases_cleared"] += 1
        if phase == 14: s["phase14_clears"] += 1
        if player_hp <= 1: s["low_hp_clears"] += 1
        if player_hp == player_max_hp: s["no_damage_phases"] += 1
        s["max_level"] = max(s["max_level"], getattr(self,'_cur_level',1))
        self._check()

    def on_stage_clear(self, stage_num, score, coins_earned):
        s = self.stats
        s["stages_cleared"] += 1
        s["max_stage"]       = max(s["max_stage"], stage_num)
        s["best_score"]      = max(s["best_score"], score)
        s["total_coins_earned"] += coins_earned
        self._check()

    def on_upgrade(self):
        self.stats["upgrades_chosen"] += 1; self._check()

    def on_item_used(self):
        self.stats["items_used"] += 1; self._check()

    def on_skin_bought(self):
        self.stats["skins_bought"] += 1; self._check()

    def on_skill_unlock(self, total_unlocked):
        self.stats["skills_unlocked"] = max(self.stats["skills_unlocked"], total_unlocked)
        self._check()

    def on_weapon_types(self, count):
        self.stats["max_weapon_types"] = max(self.stats["max_weapon_types"], count)
        self._check()

    def on_daily_complete(self, score, mod_name):
        s = self.stats
        s["daily_completions"] += 1
        s["daily_best_score"]   = max(s["daily_best_score"], score)
        # Track unique mods
        if "daily_mods_seen" not in self.save.data:
            self.save.data["daily_mods_seen"] = []
        if mod_name not in self.save.data["daily_mods_seen"]:
            self.save.data["daily_mods_seen"].append(mod_name)
        s["daily_mods_played"] = len(self.save.data["daily_mods_seen"])
        self._check()

    def on_death_save(self):
        self.stats["death_saves_used"] += 1; self._check()

    def on_frame(self, player_speed, player_level, elapsed_ms):
        s = self.stats
        s["max_speed"]  = max(s["max_speed"],  round(player_speed,1))
        self._cur_level = player_level
        # Accumulate playtime (convert ms → minutes)
        s["total_playtime_mins"] += elapsed_ms / 60000
        self._check()

    def on_coins_earned(self, amount):
        self.stats["total_coins_earned"] += amount; self._check()

    # ── Check & unlock ────────────────────────────────────────────────────
    def _check(self):
        """Kiểm tra tất cả achievement, unlock nếu đạt ngưỡng mới."""
        newly_unlocked = []
        for ach in ACHIEVEMENTS:
            aid, cat, name, desc_tmpl, icon, tiers, stat_key = ach
            cur_val = self.stats.get(stat_key, 0)
            cur_tier= self.unlocked.get(aid, -1)   # -1 = chưa unlock tier nào

            for t_idx,(threshold,tier_label) in enumerate(tiers):
                if t_idx <= cur_tier: continue   # đã unlock tier này rồi
                if cur_val >= threshold:
                    self.unlocked[aid] = t_idx
                    cur_tier = t_idx
                    newly_unlocked.append((aid, tier_label, name, icon, cat))

        if newly_unlocked:
            for item in newly_unlocked:
                self.notify_queue.append(item)
            # Thưởng coin + SP
            rewards = len(newly_unlocked)
            self.save.add_coins(rewards * ACHIEVEMENT_COIN_REWARD)
            self.save.add_skill_points(rewards * ACHIEVEMENT_SP_REWARD)
            self.save.data["ach_stats"]   = self.stats
            self.save.data["ach_unlocked"]= self.unlocked
            self.save.save()

    def total_unlocked(self):
        """Tổng số achievement tier đã unlock."""
        return sum(v+1 for v in self.unlocked.values())

    def total_possible(self):
        return sum(len(a[5]) for a in ACHIEVEMENTS)


# ── Achievement notification popup ────────────────────────────────────────────
class AchievementPopup:
    """
    Popup nhỏ ở góc phải màn hình khi unlock achievement.
    Tự slide in, giữ 3s, rồi slide out.
    Hỗ trợ queue — hiện lần lượt nếu unlock nhiều cùng lúc.
    """
    W, H = 290, 60
    SHOW_MS  = 3000
    SLIDE_MS = 350

    def __init__(self):
        pygame.font.init()
        self.f_title = pygame.font.SysFont("monospace", 12, bold=True)
        self.f_name  = pygame.font.SysFont("monospace", 14, bold=True)
        self.f_tier  = pygame.font.SysFont("monospace", 11)
        self._queue  = []     # list of (aid, tier_label, name, icon, cat)
        self._current= None
        self._t0     = 0
        self._phase  = "idle"  # "slide_in" | "hold" | "slide_out" | "idle"

    def push(self, items):
        """Đẩy list (aid, tier, name, icon, cat) vào queue."""
        self._queue.extend(items)

    def _next(self):
        if not self._queue: self._phase="idle"; self._current=None; return
        self._current = self._queue.pop(0)
        self._t0      = pygame.time.get_ticks()
        self._phase   = "slide_in"

    def update(self):
        if self._phase == "idle":
            if self._queue: self._next()
            return
        elapsed = pygame.time.get_ticks() - self._t0
        if self._phase == "slide_in" and elapsed >= self.SLIDE_MS:
            self._phase = "hold"; self._t0 = pygame.time.get_ticks()
        elif self._phase == "hold" and elapsed >= self.SHOW_MS:
            self._phase = "slide_out"; self._t0 = pygame.time.get_ticks()
        elif self._phase == "slide_out" and elapsed >= self.SLIDE_MS:
            self._next()

    def draw(self, screen):
        if self._phase == "idle" or self._current is None: return
        elapsed = pygame.time.get_ticks() - self._t0

        if   self._phase == "slide_in":
            t = min(1.0, elapsed / self.SLIDE_MS)
            x_off = int((1-t) * (self.W+10))
        elif self._phase == "hold":
            x_off = 0
        else:
            t = min(1.0, elapsed / self.SLIDE_MS)
            x_off = int(t * (self.W+10))

        aid, tier_label, name, icon, cat = self._current
        col = CAT_COLORS.get(cat, (200,200,200))
        tier_col = TIER_COLORS.get(tier_label, (200,200,200))

        x = WIDTH - self.W + x_off - 10
        y = HEIGHT - self.H - 52  # above inventory bar
        panel = pygame.Rect(x, y, self.W, self.H)

        # Background
        s2 = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        pygame.draw.rect(s2, (20,16,36,220), (0,0,self.W,self.H), border_radius=8)
        pygame.draw.rect(s2, (*col,200), (0,0,self.W,self.H), 2, border_radius=8)
        screen.blit(s2, (x,y))

        # Left color bar
        pygame.draw.rect(screen, col, (x, y+4, 4, self.H-8), border_radius=2)

        # Icon
        ic = self.f_name.render(icon, True, col)
        screen.blit(ic, (x+12, y+self.H//2-ic.get_height()//2))

        # Header
        ht = self.f_title.render("🏆 THÀNH TỰU MỚI!", True, (200,180,120))
        screen.blit(ht, (x+36, y+8))

        # Name
        nt = self.f_name.render(name, True, (235,225,255))
        screen.blit(nt, (x+36, y+26))

        # Tier badge
        tt = self.f_tier.render(tier_label, True, tier_col)
        screen.blit(tt, (x+self.W-tt.get_width()-8, y+8))

        # Reward hint
        rw = self.f_tier.render(f"+{ACHIEVEMENT_COIN_REWARD}💰 +{ACHIEVEMENT_SP_REWARD}💡",
                                 True, (140,220,140))
        screen.blit(rw, (x+36, y+44))


# ── Achievement screen (full) ──────────────────────────────────────────────────
def _rr(s,c,r,rd=6,bw=0,bc=None):
    pygame.draw.rect(s,c,r,border_radius=rd)
    if bw and bc: pygame.draw.rect(s,bc,r,bw,border_radius=rd)

class AchievementScreen:
    """
    Màn hình xem tất cả thành tựu, chia theo danh mục.
    Có thể lọc theo danh mục, cuộn danh sách.
    """
    CATS = ["combat","progress","wealth","weapon","challenge","survival"]

    def __init__(self, tracker):
        pygame.font.init()
        self.tracker   = tracker
        self.sel_cat   = "combat"
        self.scroll    = 0
        self.f_big     = pygame.font.SysFont("monospace",22,bold=True)
        self.f_med     = pygame.font.SysFont("monospace",14,bold=True)
        self.f_sm      = pygame.font.SysFont("monospace",12)
        self.f_xs      = pygame.font.SysFont("monospace",10)

    def run(self, screen, clock):
        from src.screens.screens import Button
        btn_back = Button(WIDTH//2, HEIGHT-28, 180, 34, "◀  QUAY LẠI")
        while True:
            clock.tick(FPS)
            mouse = pygame.mouse.get_pos()
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: return
                if ev.type == pygame.KEYDOWN and ev.key==pygame.K_ESCAPE: return
                if ev.type == pygame.MOUSEWHEEL: self.scroll=max(0,self.scroll-ev.y*30)
                btn_back.update(mouse)
                if btn_back.clicked(ev): return
                # Category tabs
                for i,cat in enumerate(self.CATS):
                    tab_r = self._tab_rect(i)
                    if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
                        if tab_r.collidepoint(ev.pos):
                            self.sel_cat=cat; self.scroll=0
            btn_back.update(mouse)
            self._draw(screen)
            btn_back.draw(screen)
            pygame.display.update()

    def _tab_rect(self, i):
        tw=(WIDTH-20)//6; th=32
        return pygame.Rect(10+i*tw, 52, tw-4, th)

    def _draw(self, screen):
        screen.fill(COL_DARK)

        # Title + overall progress
        total_u = self.tracker.total_unlocked()
        total_p = self.tracker.total_possible()
        t = self.f_big.render(f"🏆  THÀNH TỰU  —  {total_u}/{total_p}", True, COL_GOLD)
        screen.blit(t,(WIDTH//2-t.get_width()//2, 14))

        # Category tabs
        for i,cat in enumerate(self.CATS):
            r = self._tab_rect(i)
            sel = (cat==self.sel_cat)
            col = CAT_COLORS[cat]
            _rr(screen, tuple(c//3 for c in col) if not sel else tuple(c//2 for c in col), r, 6)
            _rr(screen,(0,0,0),r,6,2 if sel else 1, col)
            lt = self.f_xs.render(CAT_LABELS[cat], True, col if sel else tuple(c//2+40 for c in col))
            screen.blit(lt,(r.centerx-lt.get_width()//2, r.centery-lt.get_height()//2))

        # Achievement list for selected category
        achs = [a for a in ACHIEVEMENTS if a[1]==self.sel_cat]
        ITEM_H = 68; PANEL_Y = 92; visible_h = HEIGHT-PANEL_Y-48
        # Clip region
        clip_surf = pygame.Surface((WIDTH-20, visible_h), pygame.SRCALPHA)

        for i, ach in enumerate(achs):
            aid, cat, name, desc_tmpl, icon, tiers, stat_key = ach
            y   = i*ITEM_H - self.scroll
            if y+ITEM_H<0 or y>visible_h: continue

            cur_val   = self.tracker.stats.get(stat_key, 0)
            cur_tier  = self.tracker.unlocked.get(aid, -1)
            col       = CAT_COLORS[cat]
            unlocked  = cur_tier >= 0
            completed = cur_tier >= len(tiers)-1

            # Row bg
            row_r = pygame.Rect(0, y, WIDTH-20, ITEM_H-4)
            bg = tuple(c//4 for c in col) if completed else ((30,25,45) if unlocked else (18,15,28))
            _rr(clip_surf, bg, row_r, 8)
            _rr(clip_surf,(0,0,0),row_r,8,1,col if unlocked else (45,40,60))

            # Icon
            ic = self.f_med.render(icon, True, col if unlocked else (60,55,80))
            clip_surf.blit(ic,(10, y+ITEM_H//2-ic.get_height()//2))

            # Name + description
            nc = col if unlocked else (90,85,110)
            nt = self.f_med.render(name, True, nc)
            clip_surf.blit(nt,(44, y+8))
            next_t = tiers[cur_tier+1] if cur_tier+1<len(tiers) else None
            desc = desc_tmpl.format(next_t[0] if next_t else tiers[-1][0])
            dt = self.f_xs.render(desc, True,(130,120,160) if not unlocked else (160,150,190))
            clip_surf.blit(dt,(44, y+30))

            # Tier badges
            bx = 44
            for t_idx,(thr,lbl) in enumerate(tiers):
                done = t_idx<=cur_tier
                tc   = TIER_COLORS.get(lbl,(150,150,150)) if done else (45,42,60)
                tb   = self.f_xs.render(lbl,True,tc)
                _rr(clip_surf,tuple(c//4 for c in tc) if done else (25,22,38),
                    (bx,y+46,tb.get_width()+8,14),3)
                clip_surf.blit(tb,(bx+4,y+47))
                bx += tb.get_width()+14

            # Progress bar to next tier
            if next_t and cur_val is not None:
                prev_thr = tiers[cur_tier][0] if cur_tier>=0 else 0
                ratio = min(1.0,(cur_val-prev_thr)/max(1,next_t[0]-prev_thr))
                bar_x=WIDTH-180; bar_w=150
                _rr(clip_surf,(35,30,50),(bar_x,y+10,bar_w,12),4)
                _rr(clip_surf,col,(bar_x,y+10,int(bar_w*ratio),12),4)
                vt = self.f_xs.render(f"{cur_val}/{next_t[0]}",True,(180,170,210))
                clip_surf.blit(vt,(bar_x+bar_w//2-vt.get_width()//2,y+12))
            elif completed:
                ct = self.f_xs.render("✔ HOÀN THÀNH",True,(80,220,80))
                clip_surf.blit(ct,(WIDTH-ct.get_width()-24,y+14))

        screen.blit(clip_surf,(10,PANEL_Y))
        # Scroll indicator
        total_h = len(achs)*ITEM_H
        if total_h > visible_h:
            ratio = self.scroll/max(1,total_h-visible_h)
            sy = int(PANEL_Y + ratio*(visible_h-40))
            pygame.draw.rect(screen,(80,70,100),(WIDTH-8,sy,4,40),border_radius=2)
