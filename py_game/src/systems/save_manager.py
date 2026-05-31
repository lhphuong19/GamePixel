"""SaveManager v3 — thêm skill_points, unlocked_skills, inventory."""
import json, os, copy
from settings import SAVE_FILE

_DEFAULT = {
    "version": 3,
    "last_stage": 0,
    "best_score": 0,
    "skin": "base",
    "coins": 0,
    "owned_skins": ["base"],
    "weapons": {},
    "upgrades_applied": [],
    "skill_points": 0,
    "unlocked_skills": [],
}

class SaveManager:
    def __init__(self, path=None):
        self.path = path or os.path.join(
            os.path.dirname(os.path.dirname(__file__)), SAVE_FILE)
        self.data = copy.deepcopy(_DEFAULT)
        self.load()

    def load(self):
        if not os.path.exists(self.path): return
        try:
            with open(self.path,"r",encoding="utf-8") as f:
                saved = json.load(f)
            for k,v in saved.items():
                if k in self.data: self.data[k] = v
        except Exception as e:
            print(f"[Save] load failed: {e}")

    def save(self):
        try:
            with open(self.path,"w",encoding="utf-8") as f:
                json.dump(self.data,f,indent=2,ensure_ascii=False)
        except Exception as e:
            print(f"[Save] write: {e}")

    # Properties
    @property
    def last_stage(self):     return self.data["last_stage"]
    @property
    def next_stage(self):     return self.data["last_stage"]+1
    @property
    def best_score(self):     return self.data["best_score"]
    @property
    def skin(self):           return self.data.get("skin","base")
    @property
    def coins(self):          return self.data.get("coins",0)
    @property
    def owned_skins(self):    return self.data.get("owned_skins",["base"])
    @property
    def skill_points(self):   return self.data.get("skill_points",0)
    @property
    def unlocked_skills(self):return self.data.get("unlocked_skills",[])

    # Coin ops
    def add_coins(self, n):
        self.data["coins"] = self.data.get("coins",0)+n; self.save()
    def spend_coins(self, n):
        if self.data.get("coins",0)<n: return False
        self.data["coins"]-=n; self.save(); return True
    def buy_skin(self, sid, price):
        if sid in self.owned_skins: return True
        if not self.spend_coins(price): return False
        self.data["owned_skins"].append(sid); self.save(); return True
    def set_skin(self, sid):
        self.data["skin"]=sid; self.save()

    # Skill points
    def add_skill_points(self, n):
        self.data["skill_points"]=self.data.get("skill_points",0)+n; self.save()
    def spend_skill_points(self, n):
        if self.data.get("skill_points",0)<n: return False
        self.data["skill_points"]-=n; self.save(); return True
    def save_skills(self, skill_tree):
        self.data["skill_points"]   = skill_tree._points_remaining if hasattr(skill_tree,'_points_remaining') else self.skill_points
        self.data["unlocked_skills"]= skill_tree.to_save(); self.save()

    # Stage / score
    def update_score(self, score):
        if score>self.data["best_score"]:
            self.data["best_score"]=score; self.save()
    def save_run(self, stage, score, skin, weapon_manager, upgrades):
        self.data["last_stage"]       = max(self.data["last_stage"],stage)
        self.data["best_score"]       = max(self.data["best_score"],score)
        self.data["skin"]             = skin
        self.data["upgrades_applied"] = list(upgrades)
        weapons={}
        for kind,ws in weapon_manager.slots.items():
            if ws:
                w=ws[0]
                weapons[kind]={"count":len(ws),"damage":w.damage,
                               "radius":w.radius,"speed":round(w.speed,5)}
        self.data["weapons"]=weapons; self.save()

    def restore_weapons(self, weapon_manager, player):
        from src.core.weapon import WEAPON_CLASSES
        snap=self.data.get("weapons",{})
        if not snap: return
        weapon_manager.slots={}
        for kind,info in snap.items():
            if kind not in WEAPON_CLASSES: continue
            cls=WEAPON_CLASSES[kind]; count=info.get("count",1)
            weapon_manager.slots[kind]=[]
            for i in range(count):
                w=cls(player,i,count)
                w.damage=info.get("damage",w.damage)
                w.radius=info.get("radius",w.radius)
                w.speed =info.get("speed", w.speed)
                weapon_manager.slots[kind].append(w)
            weapon_manager._rebuild_angles(kind)

    def has_save(self):
        return os.path.exists(self.path) and self.data["last_stage"]>0
    def delete(self):
        self.data=copy.deepcopy(_DEFAULT)
        if os.path.exists(self.path): os.remove(self.path)
