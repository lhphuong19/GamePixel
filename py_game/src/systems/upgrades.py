"""Upgrade definitions — bao gồm 5 vũ khí mới."""
import random
from settings import *

ALL_UPGRADES = [
    # New weapons
    ("new_spear",     "Thêm Giáo",       "Trang bị 1 cây giáo quỹ đạo",          "weapon"),
    ("new_wand",      "Thêm Gậy Phép",   "Trang bị 1 gậy phép thuật",             "weapon"),
    ("new_sword",     "Thêm Kiếm",       "Thêm 1 kiếm vào quỹ đạo",              "weapon"),
    ("new_hammer",    "Thêm Búa",        "Búa sát thương cao, diện rộng",          "weapon"),
    ("new_boomerang", "Thêm Boomerang",  "Boomerang xoay nhanh, hồi nhiều lần",   "weapon"),
    ("new_shield",    "Thêm Khiên",      "Khiên đẩy lùi quái xung quanh",         "weapon"),
    ("new_dual_sword","Kiếm Kép",        "Hai lưỡi kiếm cùng lúc",               "weapon"),
    ("new_lightning", "Cầu Sét",         "Sét dây chuyền tới quái gần nhất",      "weapon"),
    # Count boosts
    ("more_sword",    "+1 Kiếm",         "Thêm 1 kiếm nữa vào quỹ đạo",          "count"),
    ("more_spear",    "+1 Giáo",         "Thêm 1 giáo nữa vào quỹ đạo",          "count"),
    ("more_wand",     "+1 Gậy",          "Thêm 1 gậy phép nữa",                   "count"),
    ("more_hammer",   "+1 Búa",          "Thêm 1 búa nữa vào quỹ đạo",           "count"),
    ("more_boomerang","+1 Boomerang",    "Thêm 1 boomerang nữa",                   "count"),
    # Stat boosts
    ("dmg_up",        "Tăng Sát Thương", "Tất cả vũ khí +1 sát thương",           "stat"),
    ("radius_up",     "Tăng Quỹ Đạo",   "Tất cả vũ khí quay xa hơn +15px",      "stat"),
    ("speed_up",      "Tăng Tốc Vũ Khí","Tất cả vũ khí quay nhanh hơn x1.25",  "stat"),
    # Player
    ("heal",          "Hồi Máu",         "Hồi phục +2 HP ngay lập tức",           "player"),
    ("max_hp",        "Tăng Máu Tối Đa", "HP tối đa +1 và hồi +1 HP",            "player"),
    ("move_up",       "Tăng Tốc Độ",    "Nhân vật di chuyển nhanh hơn +1",       "player"),
    ("xp_boost",      "Hút XP Xa Hơn",  "Phạm vi hút đá quý tăng +30px",        "player"),
    ("invincible",    "Tăng BĐ",         "Thời gian bất tử sau bị đánh tăng",    "defense"),
]

UPGRADE_COLORS = {
    "weapon":  (100,180,255),
    "count":   (100,230,140),
    "stat":    (255,180,80),
    "player":  (255,100,150),
    "defense": (180,140,255),
}
UPGRADE_ICONS = {
    "weapon":"⚔","count":"+","stat":"↑","player":"♥","defense":"🛡",
}

def pick_upgrades(weapon_manager, count=3):
    pool=list(ALL_UPGRADES)
    existing=set(weapon_manager.slots.keys())
    filtered=[]
    for up in pool:
        uid=up[0]
        if uid.startswith("new_"):
            kind=uid[4:]
            if kind in existing: continue
        if uid.startswith("more_"):
            kind=uid[5:]
            if kind not in existing: continue
        filtered.append(up)
    random.shuffle(filtered)
    return filtered[:count]

def apply_upgrade(uid, player, weapon_manager):
    from src.core.pickups import Gem
    new_weapons={"new_sword":"sword","new_spear":"spear","new_wand":"wand",
                 "new_hammer":"hammer","new_boomerang":"boomerang",
                 "new_shield":"shield","new_dual_sword":"dual_sword",
                 "new_lightning":"lightning"}
    more_weapons={"more_sword":"sword","more_spear":"spear","more_wand":"wand",
                  "more_hammer":"hammer","more_boomerang":"boomerang",
                  "more_shield":"shield"}
    if uid in new_weapons:   weapon_manager.add_weapon(new_weapons[uid])
    elif uid in more_weapons: weapon_manager.add_count(more_weapons[uid])
    elif uid=="dmg_up":    weapon_manager.upgrade_all("damage")
    elif uid=="radius_up": weapon_manager.upgrade_all("radius")
    elif uid=="speed_up":  weapon_manager.upgrade_all("speed")
    elif uid=="heal":      player.heal(2)
    elif uid=="max_hp":    player.max_hp+=1; player.heal(1)
    elif uid=="move_up":   player.speed+=1
    elif uid=="xp_boost":  Gem.ATTRACT_DIST+=30
    elif uid=="invincible":
        import settings
        settings.PLAYER_INVINCIBLE_TIME=getattr(settings,"PLAYER_INVINCIBLE_TIME",1500)+300
