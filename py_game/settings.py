WIDTH = 800
HEIGHT = 600
FPS = 60
TITLE = "Pixel Survivors"

# Player
PLAYER_SPEED = 4
PLAYER_HP = 5
PLAYER_INVINCIBLE_TIME = 1500  # ms

# Enemy
ENEMY_SPEED = 1.2
SPAWN_TIME = 1200
ENEMY_HP = 2
ENEMY_DAMAGE = 1

# XP & levelling
XP_PER_ENEMY = 10
XP_TO_LEVEL = 50

# Colours
COL_BG        = (20, 20, 20)
COL_PLAYER    = (0, 220, 80)
COL_ENEMY     = (220, 50, 50)
COL_GEM       = (0, 200, 120)
COL_UI_BG     = (30, 30, 30)
COL_UI_TEXT   = (255, 255, 255)
COL_HP_BAR    = (220, 50, 50)
COL_XP_BAR    = (50, 180, 255)
COL_GOLD      = (255, 200, 50)
COL_DARK      = (15, 12, 25)
COL_PANEL     = (30, 25, 45)
COL_BORDER    = (80, 60, 120)
COL_BTN       = (55, 45, 80)
COL_BTN_HOV   = (90, 70, 130)
COL_BTN_TXT   = (230, 220, 255)

# Weapon base stats
SWORD_DAMAGE   = 1
SWORD_RADIUS   = 55
SWORD_SPEED    = 0.08
SWORD_SIZE     = 30

SPEAR_DAMAGE   = 2
SPEAR_RADIUS   = 75
SPEAR_SPEED    = 0.08
SPEAR_SIZE     = 40

WAND_DAMAGE    = 1
WAND_RADIUS    = 65
WAND_SPEED     = 0.08
WAND_SIZE      = 20

# Upgrade menu
UPGRADE_COUNT = 3

# ── Stage / Phase system ─────────────────────────────────────────────────────
# Mỗi ải (stage) gồm PHASES_PER_STAGE giai đoạn (phase).
# Phase 1..BOSS_PHASE-1 : tiêu diệt quái thường → màn chọn nâng cấp
# Phase BOSS_PHASE (15) : boss cuối ải → thắng = hoàn thành ải, lưu tiến độ
PHASES_PER_STAGE    = 15        # tổng số giai đoạn mỗi ải
BOSS_PHASE          = 15        # giai đoạn boss (phải = PHASES_PER_STAGE)
PHASE_KILL_BASE     = 20        # quái cần giết ở giai đoạn 1
PHASE_KILL_SCALE    = 1.18      # nhân mỗi giai đoạn (giai đoạn 14 ≈ 150 quái)
BOSS_SURVIVE_SECS   = 60        # giây trụ sau khi boss xuất hiện
SAVE_FILE           = "savegame.json"

# Phần thưởng tăng theo giai đoạn (phase) trong ải
PHASE_XP_MULT_BASE  = 1.0       # XP nhân ở giai đoạn 1
PHASE_XP_MULT_STEP  = 0.15      # +15% XP mỗi giai đoạn (giai đoạn 14 = x3.0)
PHASE_COIN_MULT_BASE= 1.0       # Coin nhân ở giai đoạn 1
PHASE_COIN_MULT_STEP= 0.20      # +20% coin mỗi giai đoạn

# Độ khó tăng theo ải (stage)
STAGE_HP_SCALE      = 1.12      # HP quái nhân theo ải
STAGE_SPEED_SCALE   = 0.04      # Tốc độ quái tăng thêm mỗi ải

# Enemy type colours
COL_FAST   = (255, 160,  50)    # orange  – fast enemy
COL_TANK   = (100, 100, 220)    # blue    – tank enemy
COL_RANGE  = (200,  60, 200)    # purple  – ranged enemy
COL_BOSS   = (220,  30,  30)    # deep red

# Boss HP tăng mạnh theo ải: BOSS_HP_BASE * stage^BOSS_HP_EXP
BOSS_HP_BASE = 80
BOSS_HP_EXP  = 1.5

# ── Coin / Shop system ───────────────────────────────────────────────────────
COIN_DROP_CHANCE  = 0.35   # xác suất quái rơi coin
COIN_VALUE_BASE   = 5      # giá trị coin cơ bản
SCORE_TO_COIN     = 50     # cứ 50 điểm = 1 coin cuối ải

# ── New weapon stats ─────────────────────────────────────────────────────────
HAMMER_DAMAGE  = 3;  HAMMER_RADIUS  = 65;  HAMMER_SPEED  = 0.08
BOOMER_DAMAGE  = 1;  BOOMER_RADIUS  = 80;  BOOMER_SPEED  = 0.08
SHIELD_DAMAGE  = 1;  SHIELD_RADIUS  = 45;  SHIELD_SPEED  = 0.08
DUAL_DAMAGE    = 1;  DUAL_RADIUS    = 55;  DUAL_SPEED    = 0.08
LIGHTNING_DAMAGE=2;  LIGHTNING_RADIUS=70;  LIGHTNING_SPEED=0.08

# ── Costume definitions ──────────────────────────────────────────────────────
# (id, label, price, bonus_stat, bonus_val, color)
COSTUMES = [
    ("base",   "Chiến Binh",  0,    "none",   0,    (80,80,100)),
    ("knight", "Hiệp Sĩ",    200,  "hp",     3,    (200,170,50)),
    ("mage",   "Pháp Sư",    300,  "speed",  1.5,  (140,60,200)),
    ("ninja",  "Ninja",      400,  "dodge",  0.15, (30,30,40)),
    ("ranger", "Xạ Thủ",    500,  "xp",     1.5,  (70,110,45)),
]

# ── World / Camera ────────────────────────────────────────────────────────────
WORLD_W = 2400          # world width (pixels)
WORLD_H = 2400          # world height (pixels)
CAMERA_SMOOTH = 0.12    # lerp factor (0=instant, 1=no follow)

# ── Skill Tree ────────────────────────────────────────────────────────────────
SKILL_POINTS_PER_STAGE = 2   # points earned each stage clear
SKILL_POINT_SAVE_KEY   = "skill_points"

# ── Item / Inventory ──────────────────────────────────────────────────────────
MAX_INVENTORY_SLOTS = 6
MIDSTAGE_SHOP_COST  = 30    # coin cost per item in mid-stage shop

# ── Terrain ───────────────────────────────────────────────────────────────────
TREE_COUNT   = 40
ROCK_COUNT   = 25
WALL_SEGMENTS= 8

# ── Daily Challenge ────────────────────────────────────────────────────────────
DAILY_STAGES        = 3        # số ải phải vượt trong daily challenge
DAILY_REWARD_COINS  = 150      # coin thưởng khi hoàn thành
DAILY_REWARD_SP     = 5        # skill points thưởng
DAILY_LEADERBOARD_SIZE = 5     # top N kết quả lưu lại

# ── Achievements ──────────────────────────────────────────────────────────────
ACHIEVEMENT_COIN_REWARD = 30    # coin thưởng mỗi achievement
ACHIEVEMENT_SP_REWARD   = 1     # skill point thưởng mỗi achievement
