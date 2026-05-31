# 🎮 Pixel Survivors — Tài liệu Dự án

> Game hành động 2D thể loại Survivors xây dựng bằng Python + Pygame  
> **11,221 dòng code** · **24 file Python** · **3 giai đoạn phát triển hoàn thành**

---

## 📁 Cấu trúc Dự án

```
py_game/
├── main.py                      # Điểm vào chính, game loop
├── settings.py                  # Cấu hình toàn cục
├── PROJECT.md                   # Tài liệu này
│
├── assets/
│   ├── images/
│   │   ├── characters/          # 5 skin nhân vật (skin_*.png)
│   │   ├── weapons/             # 8 vũ khí (weapon_*.png)
│   │   ├── world/               # Terrain: grass, menu_bg, enemy
│   │   └── ui/                  # HUD: gem, heart, coin
│   └── sounds/
│       └── sfx/                 # 10 file âm thanh (.wav)
│
└── src/
    ├── core/                    # Game logic cốt lõi
    │   ├── player.py
    │   ├── weapon.py
    │   ├── stage.py
    │   ├── world.py
    │   ├── camera.py
    │   └── pickups.py           # Gem + Coin (gộp)
    │
    ├── screens/                 # Màn hình & UI
    │   ├── screens.py           # Main menu, Settings
    │   ├── ui.py                # HUD in-game, UpgradeMenu popup
    │   ├── stage_ui.py          # StageUI + StageSelectScreen (gộp)
    │   ├── result.py            # ResultScreen + DailyResultScreen (gộp)
    │   ├── pause.py             # Pause button + pause menu
    │   ├── shop.py              # Cửa hàng trang phục
    │   ├── upgrade_screen.py    # Màn chọn nâng cấp giữa phase
    │   ├── minimap.py           # Bản đồ thu nhỏ
    │   └── damage_numbers.py    # Số sát thương floating
    │
    ├── systems/                 # Hệ thống nền tảng
    │   ├── save_manager.py      # Lưu/đọc JSON
    │   ├── audio.py             # SFX + BGM procedural
    │   ├── achievements.py      # 28 thành tựu / 112 tier
    │   ├── daily_challenge.py   # Thử thách hàng ngày
    │   ├── inventory.py         # Túi đồ + mid-stage shop
    │   ├── skill_tree.py        # Cây kỹ năng 28 node
    │   └── upgrades.py          # 21 loại nâng cấp khi lên cấp
    │
    └── effects/                 # Hiệu ứng hình ảnh
        ├── particles.py         # Particle system + screen shake
        └── postfx.py            # ModernGL shaders
```

---

## 📄 Mô tả từng file

### `main.py` — Điểm vào chính
**Game loop và điều phối toàn bộ luồng chương trình.**

| Hàm | Chức năng |
|-----|-----------|
| `main()` | Vòng lặp app: menu → chọn ải → chơi → kết quả |
| `run_full_stage()` | Chạy 1 ải (15 phase liên tiếp) |
| `_run_one_phase()` | Vòng lặp 1 giai đoạn: update + draw |
| `new_run()` | Tạo trạng thái mới (player, weapon, inventory) |
| `_draw_phase()` | Vẽ toàn bộ world + HUD mỗi frame |
| `_show_clear_banner()` | Hiện banner "vượt giai đoạn" 2s |
| `run_daily_challenge()` | Chạy Daily Challenge qua 3 ải đặc biệt |
| `run_skill_tree_screen()` | Màn hình cây kỹ năng full-screen |

**Hệ thống toạ độ:**
- Objects lưu **WORLD coords** `(0..2400, 0..2400)`
- Camera: `cam.world_to_screen(wx, wy)` → screen coords
- Particles & DamageNumbers: **SCREEN coords**

---

### `settings.py` — Cấu hình toàn cục

| Nhóm | Hằng số chính |
|------|---------------|
| Màn hình | `WIDTH=800`, `HEIGHT=600`, `FPS=60` |
| Nhân vật | `PLAYER_HP=5`, `PLAYER_SPEED=4` |
| Phase | `PHASES_PER_STAGE=15`, `BOSS_PHASE=15` |
| Phase rewards | `PHASE_XP_MULT_STEP=0.15`, `PHASE_COIN_MULT_STEP=0.20` |
| Boss | `BOSS_HP_BASE=80`, `BOSS_HP_EXP=1.5` |
| World | `WORLD_W=2400`, `WORLD_H=2400` |
| Vũ khí (8 loại) | `SWORD_SPEED`, `HAMMER_DAMAGE`, ... |
| Trang phục | `COSTUMES` — 5 skin với bonus chỉ số |
| Daily | `DAILY_STAGES=3`, `DAILY_REWARD_COINS=150` |
| Achievement | `ACHIEVEMENT_COIN_REWARD=30`, `ACHIEVEMENT_SP_REWARD=1` |

---

## 📂 src/core/ — Game Logic Cốt Lõi

### `player.py`
**Nhân vật người chơi với hệ thống chỉ số đa nguồn.**

Vị trí lưu WORLD coords `(wx, wy)`. Properties `x, y` là alias.

| Chỉ số | Nguồn |
|--------|-------|
| `max_hp` | base + skin bonus + skill |
| `speed` | base + skin bonus + skill |
| `xp_mult` | skin × skill |
| `dodge` | skin + skill `a2` |
| `crit` | skill `a3/a5` + passive item |
| `has_dash` | skill `a7` |
| `death_save` | skill `w7` |

| Phương thức | Chức năng |
|-------------|-----------|
| `move(keys, world)` | Di chuyển + va chạm terrain + dash |
| `take_damage(amount)` | Kiểm tra bất tử, né đòn, dmg_reduce, death_save |
| `on_kill()` | Hồi máu regen_kill, kích hoạt frenzy |
| `draw(screen, cam)` | Vẽ với camera transform, nhấp nháy khi bất tử |

---

### `weapon.py`
**8 vũ khí quỹ đạo xoay quanh nhân vật.**

| Vũ khí | Đặc điểm |
|--------|----------|
| `Sword` | Cơ bản, ổn định |
| `Spear` | Đâm ra/vào theo sin, sát thương cao |
| `Wand` | Trail tím, tốc độ cao |
| `Hammer` | Damage cao nhất, diện rộng |
| `Boomerang` | Tự xoay trục riêng |
| `Shield` | Đẩy lùi quái (pushback) |
| `DualSword` | 2 lưỡi cách nhau 90° |
| `Lightning` | Sét dây chuyền tới quái gần nhất |

**WeaponManager:** quản lý nhiều vũ khí, phân bổ góc tự động.

---

### `stage.py`
**Hệ thống ải 15 giai đoạn.**

```
Phase 1-14  → tiêu diệt đủ quái → cleared
Phase 15    → boss → tiêu diệt = ải hoàn thành
```

**Công thức độ khó:**
- HP: `ENEMY_HP × STAGE_HP_SCALE^(stage-1) × (1 + phase×0.08)`
- Kill target: `PHASE_KILL_BASE × PHASE_KILL_SCALE^(phase-1)`
- Boss HP: `BOSS_HP_BASE × stage^1.5`

| Class | Chức năng |
|-------|-----------|
| `EnemyProjectile` | Đạn ranged, bay thẳng |
| `PhaseEnemy` | 5 loại: normal/fast/tank/ranged/boss |
| `PhaseManager` | Quản lý 1 phase, spawn, weapon hits, clear check |

---

### `world.py`
**Map 2400×2400 với terrain ngẫu nhiên theo seed ải.**

- **40 cây**, **25 đá**, **8 tường** — va chạm thật
- Viewport culling: chỉ render tile đang hiển thị
- Seed = stage → mỗi ải có địa hình riêng

---

### `camera.py`
**Camera smooth-follow nhân vật.**

```python
cam.update(wx, wy)                  # gọi mỗi frame
sx, sy = cam.world_to_screen(wx, wy) # trước khi vẽ object
cam.shake(trauma=0.5)               # khi bị đánh
cam.is_visible(wx, wy, margin=60)   # culling
```

---

### `pickups.py` *(gộp từ gem.py + coin.py)*
**XP Gem và Coin pickup.**

| Class | Chức năng |
|-------|-----------|
| `Gem` | Hút về player khi gần, trả XP × phase_mult khi nhặt |
| `Coin` | Rơi ngẫu nhiên, bob animation, trả value khi nhặt |

---

## 📂 src/screens/ — Màn Hình & UI

### `screens.py`
**Main Menu và Settings.**

- `MainMenuScreen` — 7 nút: Chơi, Daily, Thành tựu, Trang phục, Kỹ năng, Cài đặt, Thoát
- `SettingsScreen` — âm lượng, đồ hoạ, FPS, bật/tắt effects
- `Button` — widget nút tái sử dụng

### `ui.py`
**HUD in-game và popup nâng cấp XP.**

- `UI` — thanh HP, XP, đồng hồ, điểm, icon vũ khí
- `UpgradeMenu` — popup 3 card khi lên cấp XP trong game

### `stage_ui.py` *(gộp từ stage_ui.py + stage_select.py)*
**UI ải và màn chọn ải.**

- `StageUI` — banner intro/clear, progress bar, boss HP bar, phase dots
- `StageSelectScreen` — lưới 6 cột, cuộn chuột, khóa ải chưa vượt

### `result.py` *(gộp từ result_screen.py + daily_result.py)*
**Màn hình kết quả.**

- `ResultScreen` — thống kê sau khi chết (điểm, cấp, kill, thời gian)
- `DailyResultScreen` — kết quả Daily Challenge + phần thưởng

### `pause.py`
**Nút ⏸ và menu tạm dừng.**

- `PauseButton` — nút nhỏ góc trên phải
- `PauseMenu` — 2 chế độ: main (Tiếp tục/Cài đặt/Menu/Thoát) và settings (toggle effects)

### `shop.py`
**Cửa hàng trang phục mua bằng coin.**

5 skin với bonus riêng, ô hiển thị vàng nổi bật.

### `upgrade_screen.py`
**Màn chọn nâng cấp giữa các giai đoạn.**

3 card, đếm ngược 20s, tự chọn ngẫu nhiên nếu hết giờ.

### `minimap.py`
**Bản đồ thu nhỏ 110×82px góc trên phải.**

Scale theo `WORLD_W/WORLD_H`. Chấm: xanh (player), đỏ (quái), vàng (boss), cyan (gem).

### `damage_numbers.py`
**Số sát thương floating.**

5 loại: đỏ (damage), vàng (CRIT), xanh lá (heal), xanh dương (XP), đỏ đậm (boss).

---

## 📂 src/systems/ — Hệ Thống Nền Tảng

### `save_manager.py`
**Lưu tiến độ vào `savegame.json`.**

```json
{
  "last_stage": 0,        "best_score": 0,
  "skin": "base",         "coins": 0,
  "owned_skins": [],      "skill_points": 0,
  "unlocked_skills": [],  "ach_stats": {},
  "ach_unlocked": {},     "daily_scores": [],
  "daily_completed": "",  "daily_mods_seen": []
}
```

### `audio.py`
**SFX + BGM procedural.**

10 SFX + 3 BGM mood (normal/boss/clear) tạo bằng numpy sine waves, stereo.

### `achievements.py`
**28 thành tựu / 112 tier / 6 danh mục.**

| Danh mục | Ví dụ |
|----------|-------|
| ⚔ Chiến Đấu (6) | Tập Sự Sát Nhân: 100→500→2000→5000 kill |
| 🏯 Tiến Trình (4) | Chinh Phục: 1→5→15→30 ải |
| 💰 Tài Sản (4) | Thương Nhân: 100→500→2000→5000 coin |
| 🔮 Vũ Khí (5) | Kho Vũ Khí: 3→5→7→8 loại đồng thời |
| 📅 Thử Thách (3) | Thử Thách Viên: 1→5→15→30 daily |
| 🛡 Sinh Tồn (6) | Cạn Máu Vẫn Chiến: phase HP≤1 |

**Phần thưởng mỗi tier:** +30 coin + 1 skill point  
**Classes:** `AchievementTracker`, `AchievementPopup`, `AchievementScreen`

### `daily_challenge.py`
**Thử thách hàng ngày — seed theo ngày.**

10 Modifier đặc biệt:

| Modifier | Hiệu ứng |
|----------|----------|
| ⚡ Cơn Lốc | Quái nhanh ×1.5 |
| 🛡 Đội Quân Thép | Chỉ quái Tank |
| 💨 Bầy Tốc Chiến | Chỉ quái Fast |
| 💸 Không Xu Dính Túi | Không coin, XP ×2 |
| 💎 Hủy Diệt Hoặc Chết | Sát thương ×2, HP ÷2 |
| 🌟 Cơn Lốc Kinh Nghiệm | XP ×3, spawn ×2 |
| 🌊 Đại Hồng Thủy | Kill target ×2 |
| 🌫 Sương Mù | Minimap bị tắt |
| ⚔ Độc Cô Cầu Bại | 1 vũ khí ngẫu nhiên |
| 👑 Song Vương | 2 boss phase 15 |

**Phần thưởng:** +150 coin + 5 SP. **Classes:** `DailyScreen`, `DailyLeaderboard`

### `inventory.py`
**Túi đồ 6 ô + shop giữa ải.**

10 item: 4 consumable (hp_potion, speed_boost, xp_magnet, bomb) + 6 passive.  
`MidStageShop` mở mỗi 50 kill hoặc nhấn **B**.

### `skill_tree.py`
**Cây kỹ năng 4 nhánh / 28 node.**

| Nhánh | Hướng |
|-------|-------|
| ⚔ Warrior (w1-w7) | HP, giảm sát thương, phản đòn, thoát chết |
| 🗡 Assassin (a1-a7) | Tốc độ, né đòn, CRIT, dash, bất tử HP thấp |
| ✦ Mage (m1-m7) | Sát thương vũ khí, bán kính, tốc độ xoay |
| 🏹 Hunter (h1-h7) | XP nhân, coin, hồi máu theo kill, frenzy |

Mỗi ải vượt = **+2 skill points**. Node phải unlock cha trước.

### `upgrades.py`
**21 loại nâng cấp khi lên cấp XP trong game.**

5 category: weapon (thêm vũ khí mới), count (+1 số lượng), stat (+dmg/radius/speed), player (HP/speed/XP), defense (bất tử).

---

## 📂 src/effects/ — Hiệu Ứng Hình Ảnh

### `particles.py`
**Particle system screen-space.**

> ⚠️ Emit sau khi convert: `sx, sy = cam.world_to_screen(wx, wy)`

8 loại: hit, sparks, death, weapon_trail, level_up, gem_pickup, player_hit, dust.

### `postfx.py`
**ModernGL post-processing (4 shader pass).**

Bright extract → Blur H → Blur V → Composite (bloom + vignette + chromatic + scanlines).  
Tự động fallback nếu ModernGL không có.

---

## 🎮 Luồng Chơi

```
main()
  └─ MainMenuScreen
       ├─ "start"        → StageSelectScreen → run_full_stage()
       │                      Phase 1..14 → PhaseManager → UpgradeScreen → next
       │                      Phase 15    → Boss → chết → lưu → StageSelect
       ├─ "daily"        → DailyScreen → run_daily_challenge() → DailyResultScreen
       ├─ "achievements" → AchievementScreen
       ├─ "shop"         → ShopScreen (mua skin bằng coin)
       ├─ "skill"        → SkillTree (dùng skill points)
       └─ "settings"     → SettingsScreen
```

---

## 🕹️ Điều Khiển

| Phím | Tác dụng |
|------|----------|
| `WASD` / Arrow | Di chuyển |
| `Shift` | Dash (cần skill a7) |
| `P` / nút ⏸ | Tạm dừng |
| `1-6` | Chọn slot inventory |
| `F` | Dùng item đã chọn |
| `B` | Mở/đóng shop giữa ải |
| `ESC` | Về menu |

---

## 📊 Thống Kê Dự Án

| Hạng mục | Số liệu |
|----------|---------|
| Tổng dòng code | **11,221** |
| File Python | **24** (sau khi gộp và xoá) |
| src/core/ | 6 files — game logic |
| src/screens/ | 9 files — UI & màn hình |
| src/systems/ | 7 files — hệ thống |
| src/effects/ | 2 files — hiệu ứng |
| Vũ khí | 8 loại |
| Trang phục | 5 skin |
| Skill nodes | 28 / 4 nhánh |
| Thành tựu | 28 / 112 tier |
| Daily modifier | 10 loại |
| Item | 10 loại |
| Phase/ải | 15 giai đoạn |
| Map | 2400 × 2400 px |
| SFX | 10 WAV |
| Sprites | 19 PNG |

---

## 🚀 Cài đặt & Chạy

```bash
pip install pygame-ce moderngl moderngl-window PyGLM numpy
cd py_game
python main.py
```

---

## 📈 Roadmap

| Giai đoạn | Nội dung | Trạng thái |
|-----------|----------|-----------|
| **G1** | Vũ khí, ải 15 phase, skin, UI, audio, particles, shader | ✅ 100% |
| **G2** | World 2400×2400, Camera, Skill Tree, Inventory | ✅ 100% |
| **G3** | Daily Challenge (10 modifier), Achievements (28) | ✅ 100% |
| **G3 còn lại** | A\* Pathfinding, Animation, Dynamic Lighting | 🔲 |
