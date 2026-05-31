"""
main.py — Pixel Survivors (Hệ thống Phase mới)

Luồng chơi:
  main() → MainMenuScreen → StageSelectScreen → run_full_stage()
    run_full_stage() chạy 15 phase liên tiếp trong 1 ải:
      Phase 1-14: PhaseManager → phase clear → UpgradeScreen → phase tiếp
      Phase 15  : Boss PhaseManager → boss chết → lưu ải → quay StageSelect
    Nếu player chết ở bất kỳ phase nào → ResultScreen → quay StageSelect

Hệ thống toạ độ:
  Tất cả objects lưu WORLD coords (0..WORLD_W, 0..WORLD_H).
  Camera chuyển world→screen khi vẽ: cam.world_to_screen(wx, wy).
  Particles và DamageNumbers dùng SCREEN coords (convert trước khi emit).
"""
import pygame, random, sys, os, math
from settings import *
from src.core.player         import Player
from src.core.weapon         import WeaponManager
from src.core.pickups            import Gem
from src.core.pickups           import Coin
from src.screens.ui             import UI, UpgradeMenu
from src.screens.screens        import MainMenuScreen, SettingsScreen
from src.systems.upgrades       import apply_upgrade
from src.effects.particles      import ParticleSystem
from src.core.camera         import Camera
from src.core.world          import World
from src.effects.postfx         import PostFX
from src.core.stage          import PhaseManager
from src.screens.stage_ui       import StageUI
from src.screens.stage_ui   import StageSelectScreen
from src.screens.shop           import ShopScreen
from src.systems.save_manager   import SaveManager
from src.systems.audio          import get_audio
from src.screens.damage_numbers import DamageNumberSystem
from src.screens.minimap        import Minimap
from src.screens.pause          import PauseMenu, PauseButton
from src.screens.result  import ResultScreen
from src.systems.skill_tree     import SkillTree
from src.systems.inventory      import Inventory, MidStageShop, InventoryHUD
from src.screens.upgrade_screen  import UpgradeScreen
from src.systems.daily_challenge import DailyScreen, DailyLeaderboard, get_daily_config
from src.screens.result    import DailyResultScreen
from src.systems.achievements    import AchievementTracker, AchievementPopup, AchievementScreen

os.chdir(os.path.dirname(os.path.abspath(__file__)))


# ── Skill tree screen ─────────────────────────────────────────────────────────
def run_skill_tree_screen(screen, clock, save_mgr, skill_tree):
    from src.screens.screens import Button
    btn_back = Button(WIDTH//2, HEIGHT-30, 180, 36, "◀ QUAY LẠI")
    sp = save_mgr.skill_points
    while True:
        clock.tick(FPS)
        mouse = pygame.mouse.get_pos()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                _save_skill(save_mgr, skill_tree, sp); return
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_q):
                _save_skill(save_mgr, skill_tree, sp); return
            sp = skill_tree.handle(ev, sp)
            btn_back.update(mouse)
            if btn_back.clicked(ev):
                _save_skill(save_mgr, skill_tree, sp); return
        btn_back.update(mouse)
        skill_tree.draw(screen, sp)
        btn_back.draw(screen)
        pygame.display.update()

def _save_skill(save_mgr, skill_tree, sp):
    save_mgr.data["unlocked_skills"] = skill_tree.to_save()
    save_mgr.data["skill_points"]    = sp
    save_mgr.save()
    # Track skill unlock achievement
    unlocked_count = len(skill_tree.to_save())
    if unlocked_count > 0:
        ach = AchievementTracker(save_mgr)
        ach.on_skill_unlock(unlocked_count)


# ── Khởi tạo run mới (reset về phase 1 của ải) ───────────────────────────────
def new_run(skin, stage, save_mgr, skill_tree, daily_params=None):
    """Tạo trạng thái nhân vật / vũ khí cho 1 lần chạy ải (normal hoặc daily)."""
    se  = skill_tree.get_unlocked_effects()
    dp  = daily_params or {}
    inv = Inventory()

    # Áp dụng daily modifier lên player HP/damage
    hp_mult  = dp.get("player_hp_mult", 1.0)
    se_copy  = dict(se)
    if hp_mult != 1.0:
        base_hp = int(round(PLAYER_HP * hp_mult))
        se_copy["max_hp"] = max(1, base_hp - PLAYER_HP)

    p = Player(WORLD_W//2, WORLD_H//2, skin, skill_effects=se_copy, passive_effects={})
    p._daily_dmg_mult = dp.get("player_dmg_mult", 1.0)  # lưu để apply khi đánh

    w = WeaponManager(p)
    if se.get("weapon_dmg"): w.upgrade_all_val("damage", int(se["weapon_dmg"]))
    if se.get("radius"):      w.upgrade_all_val("radius", int(se["radius"]))
    if se.get("w_speed"):
        for ws in w.slots.values():
            for ww in ws: ww.speed = min(0.30, ww.speed * se["w_speed"])
    if se.get("add_weapon"):
        import src.core.weapon as wmod
        kinds = [k for k in wmod.WEAPON_CLASSES if k not in w.slots]
        if kinds: w.add_weapon(random.choice(kinds))

    # Daily: one_weapon — xóa vũ khí mặc định, thêm vũ khí bắt buộc
    if dp.get("one_weapon") and dp.get("forced_weapon"):
        w.slots = {}
        w.add_weapon(dp["forced_weapon"])

    return dict(
        player=p, weapons=w, inventory=inv,
        gems=[], coins=[],
        score=0, xp=0, level=1, xp_needed=XP_TO_LEVEL,
        stage=stage, phase=1,
        kills=0, elapsed_sec=0,
        upgrades_applied=[], shop_threshold=50,
        daily_params=dp,
    )


# ── Chạy 1 ải đầy đủ (15 phases) ────────────────────────────────────────────
def run_full_stage(screen, clock, skin, stage_num, save_mgr, cfg, skill_tree, daily_params=None):
    """
    Chạy toàn bộ ải gồm PHASES_PER_STAGE giai đoạn.
    Returns: "cleared" | "menu" | "quit" | ("death", run_data)
    """
    # Khởi tạo các hệ thống dùng xuyên suốt cả ải
    world       = World(seed=stage_num)
    ui          = UI()
    ps          = ParticleSystem()
    cam         = Camera()
    fx          = PostFX(WIDTH, HEIGHT)
    stg_ui      = StageUI()
    minimap     = Minimap(WIDTH, HEIGHT)
    dmg         = DamageNumberSystem()
    audio       = get_audio()
    mid_shop    = MidStageShop()
    inv_hud     = InventoryHUD()
    upg_menu    = UpgradeMenu()        # popup khi lên cấp XP trong game
    upg_scr     = UpgradeScreen()      # màn hình chọn giữa phase
    ach_tracker = AchievementTracker(save_mgr)
    ach_popup   = AchievementPopup()

    use_ps  = cfg.get("particles", True)
    use_fx  = cfg.get("bloom", True)
    fps_cap = cfg.get("fps_cap", FPS)
    fx_cfg  = {"bloom":    0.55 if cfg.get("bloom", True)       else 0.0,
               "vignette": 2.20 if cfg.get("vignette_on", True) else 0.0,
               "chroma":   0.006,
               "scanlines": cfg.get("scanlines", False)}

    audio.set_volume(cfg.get("volume", 5))
    if cfg.get("music", True): audio.start_bgm("normal")

    run = new_run(skin, stage_num, save_mgr, skill_tree, daily_params)

    # ── Vòng lặp qua 15 phases ───────────────────────────────────────────────
    for phase_num in range(1, PHASES_PER_STAGE + 1):
        run["phase"] = phase_num
        is_boss = (phase_num == BOSS_PHASE)

        # BGM đổi mood khi vào phase boss
        if cfg.get("music", True):
            audio.set_bgm_mood("boss" if is_boss else "normal")

        # Tạo phase manager mới, reset gem/coin
        pm = PhaseManager(stage_num, phase_num, ps if use_ps else None, daily_params=daily_params)
        run["gems"].clear()
        run["coins"].clear()
        dmg.clear()

        stg_ui.show_intro(stage_num, phase_num, is_boss)

        # Chạy 1 phase
        result = _run_one_phase(
            screen, clock, run, pm, world, ui, ps, cam, fx, stg_ui,
            minimap, dmg, audio, mid_shop, inv_hud, upg_menu,
            save_mgr, skill_tree, cfg, fx_cfg, fps_cap, use_ps, use_fx,
            ach_tracker=ach_tracker, ach_popup=ach_popup,
        )

        if result == "quit":  return "quit"
        if result == "menu":  return "menu"
        if result == "death":
            save_mgr.update_score(run["score"])
            earned = max(0, run["score"] // SCORE_TO_COIN)
            if earned > 0: save_mgr.add_coins(earned)
            audio.stop_all()
            return "death", {
                "stage": stage_num, "phase": phase_num,
                "score": run["score"], "level": run["level"],
                "kills": run["kills"], "elapsed_sec": run["elapsed_sec"],
                "weapon_summary": run["weapons"].summary(),
            }

        # Phase cleared!
        stg_ui.show_clear(phase_num, is_boss)

        if is_boss:
            # Ải hoàn thành → lưu, thoát
            earned = max(1, run["score"] // SCORE_TO_COIN)
            save_mgr.add_coins(earned)
            save_mgr.add_skill_points(SKILL_POINTS_PER_STAGE)
            save_mgr.save_run(stage_num, run["score"], skin,
                               run["weapons"], run["upgrades_applied"])
            _save_skill(save_mgr, skill_tree, save_mgr.skill_points)
            if ach_tracker:
                ach_tracker.on_stage_clear(stage_num, run["score"], earned)
                ach_tracker.on_coins_earned(earned)
            # Hiện banner xong rồi thoát
            _show_clear_banner(screen, clock, run, world, ps, dmg, stg_ui,
                                pm, ui, minimap, fx, cam, inv_hud,
                                use_fx, fx_cfg, fps_cap)
            audio.stop_all()
            return "cleared"

        # Phases 1-14: hiện màn chọn nâng cấp trước khi vào phase tiếp
        if phase_num < BOSS_PHASE:
            _show_clear_banner(screen, clock, run, world, ps, dmg, stg_ui,
                                pm, ui, minimap, fx, cam, inv_hud,
                                use_fx, fx_cfg, fps_cap)
            # Màn hình chọn nâng cấp (blocking)
            upg_scr.run(screen, clock, run["player"], run["weapons"],
                        stage_num, phase_num, audio)
            run["upgrades_applied"].append("__phase_upgrade__")

    fx.destroy()
    return "cleared"


# ── Chạy 1 phase đơn lẻ ──────────────────────────────────────────────────────
def _run_one_phase(screen, clock, run, pm, world, ui, ps, cam, fx, stg_ui,
                   minimap, dmg, audio, mid_shop, inv_hud, upg_menu,
                   save_mgr, skill_tree, cfg, fx_cfg, fps_cap, use_ps, use_fx,
                   ach_tracker=None, ach_popup=None):
    """
    Vòng lặp game của 1 giai đoạn.
    Returns: "cleared" | "death" | "menu" | "quit"
    """
    pause_btn  = PauseButton()
    pause_menu = PauseMenu(cfg, audio)
    paused       = False
    show_upgrade = False   # popup lên cấp XP
    prev_hp      = run["player"].hp
    move_t       = 0
    sel_slot     = -1
    t0           = pygame.time.get_ticks()
    last_tick    = t0
    font_stg     = pygame.font.SysFont("monospace", 13)
    font_sm      = pygame.font.SysFont("monospace", 11)

    while True:
        now = pygame.time.get_ticks()
        dt  = now - last_tick; last_tick = now
        clock.tick(fps_cap)

        player  = run["player"]
        weapons = run["weapons"]
        inv     = run["inventory"]
        run["elapsed_sec"] = (now - t0) // 1000

        fx_cfg["bloom"]    = 0.55 if cfg.get("bloom", True)       else 0.0
        fx_cfg["vignette"] = 2.20 if cfg.get("vignette_on", True) else 0.0
        use_ps_now = cfg.get("particles", True)

        mouse = pygame.mouse.get_pos()
        pause_btn.update(mouse)

        # ── Events ───────────────────────────────────────────────────────
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                audio.stop_all(); return "quit"

            if ev.type == pygame.KEYDOWN:
                if pygame.K_1 <= ev.key <= pygame.K_6:
                    sel_slot = ev.key - pygame.K_1
                if ev.key == pygame.K_f and 0 <= sel_slot < MAX_INVENTORY_SLOTS:
                    result = inv.use_slot(sel_slot, player, weapons)
                    if result == "BOOM!":
                        for e in pm.enemies: e.hp = 0; e.alive = False
                        pm.enemies.clear()
                    if result:
                        sx, sy = cam.world_to_screen(player.wx, player.wy)
                        dmg.add_text(sx, sy-40, result, (255,220,80), big=True)
                        if ach_tracker: ach_tracker.on_item_used()
                if ev.key == pygame.K_b and not show_upgrade and not paused:
                    mid_shop.open = not mid_shop.open
                    if mid_shop.open: mid_shop.populate(run["stage"])

            # Pause
            toggle = (ev.type == pygame.KEYDOWN and ev.key == pygame.K_p)
            toggle = toggle or pause_btn.clicked(ev)
            if toggle and not show_upgrade and not mid_shop.open:
                paused = not paused
                if paused: audio.stop_bgm()
                elif cfg.get("music", True):
                    audio.set_bgm_mood("boss" if pm.is_boss else "normal")

            if paused:
                r = pause_menu.handle(ev)
                if r == "resume":
                    paused = False
                    if cfg.get("music", True):
                        audio.set_bgm_mood("boss" if pm.is_boss else "normal")
                elif r == "menu":  audio.stop_all(); return "menu"
                elif r == "quit":  audio.stop_all(); return "quit"
                continue

            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                audio.stop_all(); return "menu"

            if mid_shop.open:
                mid_shop.handle(ev, player, inv, save_mgr); continue

            if show_upgrade:
                uid = upg_menu.handle_event(ev)
                if uid:
                    apply_upgrade(uid, player, weapons)
                    run["upgrades_applied"].append(uid)
                    if use_ps_now:
                        sx, sy = cam.world_to_screen(player.wx, player.wy)
                        ps.emit_level_up(sx, sy, 50)
                    audio.play("level_up")
                    show_upgrade = False
                    if ach_tracker:
                        ach_tracker.on_upgrade()
                        ach_tracker.on_weapon_types(len(weapons.slots))
                continue

        # ── Pause draw-only ───────────────────────────────────────────────
        if paused:
            _draw_phase(screen, world, run, ps, dmg, stg_ui, pm, ui, minimap,
                    fx, use_fx, fx_cfg, cam, font_stg, font_sm,
                    pause_btn, inv_hud, sel_slot, ach_popup=ach_popup)
            pause_menu.draw(screen)
            pygame.display.update(); continue

        # ── Update ────────────────────────────────────────────────────────
        if not show_upgrade and not mid_shop.open:
            keys = pygame.key.get_pressed()
            player.move(keys, world)
            cam.update(player.wx, player.wy)

            # Dust
            if use_ps_now:
                move_t += 1
                if move_t % 8 == 0:
                    sx, sy = cam.world_to_screen(player.wx, player.wy)
                    ps.emit_dust(sx, sy, 3)

            # Phase update (enemy AI + weapon hits)
            pm.update(player, weapons, dt, None, dmg, audio)

            # Weapon trail particles
            if use_ps_now:
                for ws in weapons.slots.values():
                    for w in ws:
                        wx_w, wy_w = w.pos
                        sx, sy = cam.world_to_screen(wx_w, wy_w)
                        ps.emit_weapon_trail(sx, sy, w.KIND)

            # Drops từ enemies vừa chết (với phase reward multiplier + daily modifier)
            dp          = run.get("daily_params", {})
            se_efx      = skill_tree.get_unlocked_effects()
            coin_chance = (dp.get("coin_chance", COIN_DROP_CHANCE)
                           + se_efx.get("coin_drop", 0)
                           + inv.get_passive_effects().get("coin_drop", 0))
            coin_mult   = se_efx.get("coin_val", 1.0) * pm.coin_mult
            xp_phase    = pm.xp_mult   # XP bonus theo phase (đã nhân daily xp_bonus)

            for e in pm.just_killed:
                ex, ey = e.x, e.y
                # Gem với XP nhân phase
                g = Gem(ex, ey)
                g._phase_xp_mult = xp_phase  # lưu để nhân khi nhặt
                run["gems"].append(g)
                base_score = 10 + run["stage"] + run["phase"] * 2
                run["score"] += base_score
                run["kills"] += 1
                player.on_kill()
                # Achievement tracking
                if ach_tracker:
                    etype = getattr(e, 'etype', 'normal')
                    # Detect which weapon last hit (approximate: check weapon types)
                    wkind = None
                    for wk in run["weapons"].slots:
                        if wk in ("lightning","hammer"): wkind=wk; break
                    ach_tracker.on_kill(etype, wkind)
                if use_ps_now:
                    sx, sy = cam.world_to_screen(ex, ey)
                    ps.emit_death(sx, sy, count=14)
                if random.random() < coin_chance:
                    val = int((COIN_VALUE_BASE + run["stage"]//5) * coin_mult)
                    run["coins"].append(Coin(ex, ey, val))
                audio.play("enemy_death", 0.6)

            # Boss heal skill
            if se_efx.get("boss_heal") and any(
                    getattr(e,'etype','')=='boss' for e in pm.just_killed):
                player.heal(player.max_hp)

            # Gem pickup (dùng _phase_xp_mult nếu có)
            xm_magnet = player._xp_magnet_left > 0
            for g in run["gems"]:
                old_ad = g.ATTRACT_DIST
                if xm_magnet: g.ATTRACT_DIST = 220
                gained = g.update(player)
                g.ATTRACT_DIST = old_ad
                if gained:
                    phase_mult = getattr(g, '_phase_xp_mult', 1.0)
                    actual_xp  = int(gained * phase_mult)
                    run["xp"]    += actual_xp
                    run["score"] += actual_xp // 2
                    if use_ps_now:
                        sx, sy = cam.world_to_screen(g.x, g.y)
                        ps.emit_gem_pickup(sx, sy)
                    audio.play("gem_pickup", 0.5)
                    psx, psy = cam.world_to_screen(player.wx, player.wy)
                    dmg.add(psx, psy-26, actual_xp, "xp")
            run["gems"] = [g for g in run["gems"] if g.alive]

            # Coin pickup
            for c in run["coins"]:
                val = c.update(player)
                if val:
                    run["score"] += val * 2
                    audio.play("gem_pickup", 0.35)
                    psx, psy = cam.world_to_screen(player.wx, player.wy)
                    dmg.add_text(psx, psy-38, f"+{val}💰", (255,220,50))
            run["coins"] = [c for c in run["coins"] if c.alive]

            # XP magnet timer
            if player._xp_magnet_left > 0:
                player._xp_magnet_left -= dt / 1000

            # Player hit feedback
            if player.hp < prev_hp:
                if use_ps_now:
                    sx, sy = cam.world_to_screen(player.wx, player.wy)
                    ps.emit_player_hit(sx, sy); cam.shake(0.5)
                audio.play("player_hurt")
                psx, psy = cam.world_to_screen(player.wx, player.wy)
                dmg.add(psx, psy-32, prev_hp - player.hp, "damage")
            prev_hp = player.hp

            # Mid-shop trigger (mỗi 50 kill)
            if run["kills"] >= run["shop_threshold"] and not show_upgrade:
                run["shop_threshold"] += 50
                mid_shop.populate(run["stage"])

            # Level up (XP)
            if run["xp"] >= run["xp_needed"]:
                run["xp"]       -= run["xp_needed"]
                run["level"]    += 1
                run["xp_needed"] = int(XP_TO_LEVEL * (1.4**(run["level"]-1)))
                show_upgrade = True
                upg_menu.open(weapons)

            # Phase clear?
            if pm.cleared:
                if ach_tracker:
                    ach_tracker.on_phase_clear(run["phase"], player.hp, player.max_hp)
                    ach_tracker.on_weapon_types(len(weapons.slots))
                    ach_tracker.on_frame(player.speed, run["level"], dt)
                if use_ps_now:
                    sx, sy = cam.world_to_screen(player.wx, player.wy)
                    ps.emit_level_up(sx, sy, 50)
                    cam.shake(0.25)
                audio.play("stage_clear")
                ps.update(); dmg.update()
                return "cleared"

            # Player dead?
            if not player.alive:
                return "death"
            # Track death_save usage
            if ach_tracker and getattr(player,'_death_save_used',False):
                ach_tracker.on_death_save()

            ps.update(); dmg.update()
            if ach_tracker:
                ach_tracker.on_frame(player.speed, run["level"], dt)
                if ach_tracker.notify_queue and ach_popup:
                    ach_popup.push(ach_tracker.notify_queue[:])
                    ach_tracker.notify_queue.clear()
            if ach_popup: ach_popup.update()

        # ── Draw ─────────────────────────────────────────────────────────
        _draw_phase(screen, world, run, ps, dmg, stg_ui, pm, ui, minimap,
                    fx, use_fx, fx_cfg, cam, font_stg, font_sm,
                    pause_btn, inv_hud, sel_slot, ach_popup=ach_popup)
        if show_upgrade: upg_menu.draw(screen)
        if mid_shop.open: mid_shop.draw(screen, save_mgr)
        pygame.display.update()


# ── Hiện banner clear và đợi chút ────────────────────────────────────────────
def _show_clear_banner(screen, clock, run, world, ps, dmg, stg_ui,
                        pm, ui, minimap, fx, cam, inv_hud,
                        use_fx, fx_cfg, fps_cap, duration_ms=2000):
    """Hiện màn hình world + clear banner trong duration_ms ms."""
    start = pygame.time.get_ticks()
    font_stg = pygame.font.SysFont("monospace", 13)
    font_sm  = pygame.font.SysFont("monospace", 11)
    from src.screens.pause import PauseButton
    pb = PauseButton(); pb.update((0,0))
    from src.systems.inventory import InventoryHUD
    inv_hud2 = InventoryHUD()

    while pygame.time.get_ticks() - start < duration_ms:
        clock.tick(fps_cap)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: return
            if ev.type == pygame.KEYDOWN: return   # skip on any key
            if ev.type == pygame.MOUSEBUTTONDOWN: return
        ps.update(); dmg.update()
        _draw_phase(screen, world, run, ps, dmg, stg_ui, pm, ui, minimap,
                    fx, use_fx, fx_cfg, cam, font_stg, font_sm,
                    pb, inv_hud2, -1, ach_popup=None)
        pygame.display.update()


# ── Draw helper ───────────────────────────────────────────────────────────────
def _draw_phase(screen, world, run, ps, dmg, stg_ui, pm, ui, minimap,
                fx, use_fx, fx_cfg, cam, font_stg, font_sm,
                pause_btn, inv_hud, sel_slot, ach_popup=None):
    player  = run["player"]
    weapons = run["weapons"]
    inv     = run["inventory"]
    stage   = run["stage"]
    phase   = run["phase"]

    ds = fx.get_surface() if (use_fx and fx.enabled) else screen

    world.draw(ds, cam)
    ps.draw(ds)

    for g in run["gems"]:
        if cam.is_visible(g.x, g.y, 20): g.draw(ds, cam)
    for c in run["coins"]:
        if cam.is_visible(c.x, c.y, 20): c.draw(ds, cam)

    pm.draw(ds, cam)
    weapons.draw(ds, cam)
    player.draw(ds, cam)
    dmg.draw(ds)

    # HUD
    ui.draw(ds, player, run["score"], run["level"],
            run["xp"], run["xp_needed"], run["elapsed_sec"], weapons)

    # Ải + phase label
    dp2 = run.get("daily_params", {})
    lbl = f"Ải {stage}  {'👑 BOSS' if pm.is_boss else f'Giai đoạn {phase}/{PHASES_PER_STAGE}'}"
    col = (255,200,80) if pm.is_boss else (180,180,255)
    lt  = font_stg.render(lbl, True, col)
    ds.blit(lt, (10, 42))
    # Daily badge nếu đang chơi daily challenge
    if dp2:
        dl = font_sm.render("📅 DAILY", True, (255,220,80))
        _rr2 = pygame.Rect(WIDTH-dl.get_width()-18, 58, dl.get_width()+12, 18)
        pygame.draw.rect(ds, (50,40,10), _rr2, border_radius=4)
        ds.blit(dl, (WIDTH-dl.get_width()-12, 60))

    # Phase dots + reward info
    stg_ui.draw_phase_dots(ds, stage, phase)

    # Reward multiplier hiển thị dưới phase label
    if not pm.is_boss:
        xm   = round(pm.xp_mult, 1)
        cm   = round(pm.coin_mult, 1)
        rw   = font_sm.render(f"XP ×{xm}  Vàng ×{cm}", True, (255,220,100))
        ds.blit(rw, (10, 84))

    stg_ui.draw_progress(ds, pm.progress())
    stg_ui.draw_intro(ds)
    stg_ui.draw_clear(ds)

    # Daily fog_of_war: ẩn minimap
    dp2 = run.get("daily_params", {})
    if not dp2.get("no_minimap", False):
        minimap.draw(ds, player, pm.enemies, run["gems"])
    inv_hud.draw(ds, inv, sel_slot)

    hint = font_sm.render("P=Dừng  B=Shop  1-6=Chọn  F=Dùng  Shift=Dash",
                           True, (70,62,100))
    ds.blit(hint, (WIDTH-hint.get_width()-6, HEIGHT-16))

    if use_fx and fx.enabled: fx.render(screen, fx_cfg)
    pause_btn.draw(screen)
    if ach_popup: ach_popup.draw(screen)


# ── App entry ─────────────────────────────────────────────────────────────────

# ── Daily Challenge runner ─────────────────────────────────────────────────────
def run_daily_challenge(screen, clock, skin, save_mgr, cfg, skill_tree):
    """
    Chạy Daily Challenge: 3 ải với modifier đặc biệt.
    Modifier ảnh hưởng đến: tốc độ quái, loại quái, coin, XP, HP player, v.v.
    Chỉ có thể chơi 1 lần/ngày (kiểm tra qua DailyLeaderboard).
    Phần thưởng: DAILY_REWARD_COINS coin + DAILY_REWARD_SP skill points.
    """
    daily_cfg = get_daily_config()
    lb        = DailyLeaderboard(save_mgr)
    mod       = daily_cfg["modifier"]
    params    = daily_cfg["params"]
    stages    = daily_cfg["stages"]

    total_score    = 0
    total_kills    = 0
    total_elapsed  = 0
    stages_cleared = 0
    failed         = False

    for stage_num in stages:
        outcome = run_full_stage(
            screen, clock, skin, stage_num,
            save_mgr, cfg, skill_tree,
            daily_params=params,
        )
        if outcome == "quit":  return "quit"
        if outcome == "menu":  return "menu"

        if outcome == "cleared":
            stages_cleared += 1
            # Accumulate stats from save (best available after clear)
            total_score   += save_mgr.best_score // max(1, stages_cleared)
        elif isinstance(outcome, tuple) and outcome[0] == "death":
            rd = outcome[1]
            total_score   += rd.get("score", 0)
            total_kills   += rd.get("kills", 0)
            total_elapsed += rd.get("elapsed_sec", 0)
            failed = True
            break

    # Save to leaderboard
    lb.add_result(daily_cfg["date_str"], total_score,
                  total_elapsed, mod["name"])

    # Give rewards if completed all stages
    coins_earned = 0; sp_earned = 0
    if not failed and stages_cleared == DAILY_STAGES:
        coins_earned = DAILY_REWARD_COINS
        sp_earned    = DAILY_REWARD_SP
        save_mgr.add_coins(coins_earned)
        save_mgr.add_skill_points(sp_earned)
        save_mgr.data["daily_completed"] = daily_cfg["date_str"]
        save_mgr.save()
        # Track daily achievement
        ach_daily = AchievementTracker(save_mgr)
        ach_daily.on_daily_complete(total_score, mod["name"])

    # Show result screen
    result_data = {
        "score":          total_score,
        "elapsed_sec":    total_elapsed,
        "kills":          total_kills,
        "stages_cleared": stages_cleared,
        "mod_name":       mod["name"],
        "mod_color":      mod["color"],
        "coins_earned":   coins_earned,
        "sp_earned":      sp_earned,
        "failed":         failed,
    }
    DailyResultScreen().run(screen, clock, result_data, save_mgr)
    return "menu"

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock  = pygame.time.Clock()

    save_mgr   = SaveManager()
    skill_tree = SkillTree()
    skill_tree.from_save(save_mgr.unlocked_skills)

    cfg = {
        "volume": 5, "graphics": "Normal", "fps_cap": 60,
        "bloom": True, "vignette_on": True,
        "scanlines": False, "particles": True, "music": True,
    }

    while True:
        r = MainMenuScreen().run(screen, clock)
        if r == "quit": break
        if r == "daily":
            ds = DailyScreen(save_mgr)
            dr = ds.run(screen, clock)
            if dr == "start":
                out = run_daily_challenge(screen, clock, save_mgr.skin,
                                          save_mgr, cfg, skill_tree)
                if out == "quit": break
            continue
        if r == "achievements":
            ach_view = AchievementTracker(save_mgr)
            AchievementScreen(ach_view).run(screen, clock); continue
        if r == "shop":
            ach_shop = AchievementTracker(save_mgr)
            ShopScreen(save_mgr).run(screen, clock)
            # Check skin buy achievement after shop
            owned = len(save_mgr.owned_skins) - 1  # exclude base
            if owned > 0: ach_shop.on_skin_bought()  # rough approximation
            continue
        if r == "skill":
            run_skill_tree_screen(screen, clock, save_mgr, skill_tree); continue
        if r == "settings":
            cfg = SettingsScreen(cfg).run(screen, clock)
            get_audio().set_volume(cfg.get("volume", 5)); continue
        if r != "start": continue

        # Stage select → play loop
        while True:
            skin = save_mgr.skin
            sel  = StageSelectScreen(save_mgr).run(screen, clock)
            if sel is None: break   # back to main menu

            outcome = run_full_stage(screen, clock, skin, sel,
                                     save_mgr, cfg, skill_tree)

            if outcome == "quit":    return
            if outcome == "menu":    break
            if outcome == "cleared": continue   # back to stage select
            if isinstance(outcome, tuple) and outcome[0] == "death":
                rd = outcome[1]
                r2 = ResultScreen().run(screen, clock, rd, save_mgr, "death")
                if r2 == "quit": return
                continue   # back to stage select

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
