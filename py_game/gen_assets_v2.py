"""Generate new assets: 5 new weapons + coin + 4 costumes"""
import pygame, math, os
pygame.init()
OUT = "/home/claude/py_game/assets/images"
os.makedirs(OUT, exist_ok=True)

def save(surf, name):
    pygame.image.save(surf, f"{OUT}/{name}")
    print(f"  saved {name}")

def blank(w,h): return pygame.Surface((w,h), pygame.SRCALPHA)

# ── COIN (16x16) ─────────────────────────────────────────────────────────────
def make_coin():
    s = blank(16,16)
    pygame.draw.circle(s,(220,180,0),(8,8),7)
    pygame.draw.circle(s,(255,220,50),(8,8),7,2)
    pygame.draw.circle(s,(255,240,120),(6,6),3)
    f = pygame.font.SysFont("monospace",9,bold=True)
    t = f.render("$",True,(180,140,0))
    s.blit(t,(8-t.get_width()//2,8-t.get_height()//2))
    return s

# ── HAMMER / BÚA (44x16) ─────────────────────────────────────────────────────
def make_hammer():
    s = blank(44,16)
    # Handle
    pygame.draw.rect(s,(120,75,30),(0,6,28,4))
    pygame.draw.rect(s,(160,105,50),(0,6,28,2))
    # Head
    pygame.draw.rect(s,(160,160,170),(26,1,18,14))
    pygame.draw.rect(s,(200,200,210),(26,1,18,5))   # top shine
    pygame.draw.rect(s,(100,100,110),(26,10,18,5))  # bottom shadow
    pygame.draw.rect(s,(80,80,90),(26,1,2,14))      # left edge
    return s

# ── BOOMERANG (32x10) ─────────────────────────────────────────────────────────
def make_boomerang():
    s = blank(32,14)
    # Wing 1
    pygame.draw.polygon(s,(200,140,60),[(0,7),(14,0),(16,7)])
    pygame.draw.polygon(s,(240,180,80),[(0,7),(14,1),(14,4)])
    # Wing 2
    pygame.draw.polygon(s,(200,140,60),[(32,7),(18,14),(16,7)])
    pygame.draw.polygon(s,(240,180,80),[(32,7),(18,13),(18,10)])
    # Center
    pygame.draw.circle(s,(180,120,40),(16,7),3)
    pygame.draw.circle(s,(240,200,100),(16,7),2)
    return s

# ── SHIELD / KHIÊN (20x24) ───────────────────────────────────────────────────
def make_shield():
    s = blank(20,24)
    # Shield body
    pts = [(2,0),(18,0),(19,14),(10,23),(1,14)]
    pygame.draw.polygon(s,(60,100,180),pts)
    pygame.draw.polygon(s,(80,130,220),pts,2)
    # Shine
    pygame.draw.polygon(s,(120,170,255),[(3,1),(10,1),(11,10),(3,8)])
    # Cross emblem
    pygame.draw.rect(s,(200,220,255),(8,6,4,10))
    pygame.draw.rect(s,(200,220,255),(4,9,12,4))
    return s

# ── DUAL SWORDS / KIẾM KÉP (36x14) ──────────────────────────────────────────
def make_dual_sword():
    s = blank(40,14)
    # Sword 1 (top)
    pygame.draw.rect(s,(120,75,30),(0,1,8,4))
    pygame.draw.rect(s,(200,170,80),(7,0,3,6))  # guard
    pygame.draw.rect(s,(200,210,230),(10,1,24,4))
    pygame.draw.rect(s,(230,240,255),(10,1,24,2))
    pygame.draw.rect(s,(34,2,2,0),(0,0,40,14))  # spacer transparent
    # Sword 2 (bottom)
    pygame.draw.rect(s,(120,75,30),(0,9,8,4))
    pygame.draw.rect(s,(200,170,80),(7,8,3,6))
    pygame.draw.rect(s,(180,200,220),(10,9,24,4))
    pygame.draw.rect(s,(220,230,255),(10,9,24,2))
    return s

# ── LIGHTNING ORB / CẦU SÉT (20x20) ─────────────────────────────────────────
def make_lightning():
    s = blank(20,20)
    # Outer glow
    pygame.draw.circle(s,(100,80,255,120),(10,10),9)
    pygame.draw.circle(s,(160,140,255),(10,10),7)
    pygame.draw.circle(s,(220,200,255),(10,10),5)
    pygame.draw.circle(s,(255,255,255),(10,10),3)
    # Lightning bolt
    pts=[(11,2),(8,9),(11,9),(9,18),(13,10),(10,10),(13,2)]
    pygame.draw.polygon(s,(255,240,100),pts)
    return s

# ── COSTUMES (32x32 pixel art) ────────────────────────────────────────────────
def make_skin_base():
    """Base character — simple fighter"""
    s = blank(32,32)
    # Legs
    pygame.draw.rect(s,(60,60,80),(10,24,5,8))
    pygame.draw.rect(s,(60,60,80),(17,24,5,8))
    # Body
    pygame.draw.rect(s,(80,80,100),(8,13,16,12))
    # Arms
    pygame.draw.rect(s,(80,80,100),(4,13,5,10))
    pygame.draw.rect(s,(80,80,100),(23,13,5,10))
    # Head
    pygame.draw.rect(s,(255,200,150),(11,5,10,9))
    # Hair
    pygame.draw.rect(s,(60,40,20),(10,3,12,4))
    # Eyes
    pygame.draw.rect(s,(30,30,50),(13,8,3,2))
    pygame.draw.rect(s,(30,30,50),(18,8,3,2))
    return s

def make_skin_knight():
    """Knight — gold armor"""
    s = blank(32,32)
    pygame.draw.rect(s,(80,70,20),(10,24,5,8))
    pygame.draw.rect(s,(80,70,20),(17,24,5,8))
    pygame.draw.rect(s,(180,150,40),(8,13,16,12))
    pygame.draw.rect(s,(200,170,60),(8,13,16,3))
    pygame.draw.rect(s,(180,150,40),(4,13,5,9))
    pygame.draw.rect(s,(180,150,40),(23,13,5,9))
    pygame.draw.rect(s,(255,200,150),(11,6,10,9))
    pygame.draw.rect(s,(200,170,50),(10,3,12,6))
    pygame.draw.rect(s,(220,190,70),(10,3,12,2))
    pygame.draw.rect(s,(30,30,50),(13,8,3,2))
    pygame.draw.rect(s,(30,30,50),(18,8,3,2))
    # Cape
    pygame.draw.rect(s,(180,30,30),(6,14,3,12))
    pygame.draw.rect(s,(200,40,40),(23,14,3,12))
    return s

def make_skin_mage():
    """Mage — purple robe"""
    s = blank(32,32)
    pygame.draw.rect(s,(100,50,150),(8,13,16,15))
    pygame.draw.rect(s,(130,70,190),(9,14,14,1))
    pygame.draw.rect(s,(80,40,120),(4,13,5,10))
    pygame.draw.rect(s,(80,40,120),(23,13,5,10))
    pygame.draw.rect(s,(180,230,255),(4,22,5,4))
    pygame.draw.rect(s,(180,230,255),(23,22,5,4))
    pygame.draw.rect(s,(255,210,165),(11,6,10,9))
    pts=[(16,0),(9,8),(23,8)]
    pygame.draw.polygon(s,(70,20,100),pts)
    pygame.draw.rect(s,(90,30,130),(8,7,16,3))
    pygame.draw.rect(s,(200,100,255),(12,9,3,2))
    pygame.draw.rect(s,(200,100,255),(17,9,3,2))
    return s

def make_skin_ninja():
    """Ninja — dark outfit"""
    s = blank(32,32)
    pygame.draw.rect(s,(20,20,30),(9,22,6,10))
    pygame.draw.rect(s,(20,20,30),(17,22,6,10))
    pygame.draw.rect(s,(30,30,40),(7,13,18,10))
    pygame.draw.rect(s,(40,40,55),(8,13,16,2))
    pygame.draw.rect(s,(25,25,35),(4,13,4,10))
    pygame.draw.rect(s,(25,25,35),(24,13,4,10))
    pygame.draw.rect(s,(255,200,150),(11,7,10,7))
    pygame.draw.rect(s,(20,20,30),(10,5,12,5))  # hood
    pygame.draw.rect(s,(20,20,30),(10,10,12,3)) # mask
    pygame.draw.rect(s,(255,200,150),(11,8,10,4)) # eyes area only
    pygame.draw.rect(s,(50,200,200),(13,9,3,2))
    pygame.draw.rect(s,(50,200,200),(18,9,3,2))
    return s

def make_skin_ranger():
    """Ranger — green scout"""
    s = blank(32,32)
    pygame.draw.rect(s,(50,80,30),(10,22,5,10))
    pygame.draw.rect(s,(50,80,30),(17,22,5,10))
    pygame.draw.rect(s,(70,110,45),(8,13,16,10))
    pygame.draw.rect(s,(90,140,55),(9,13,14,2))
    pygame.draw.rect(s,(60,100,40),(4,13,5,10))
    pygame.draw.rect(s,(60,100,40),(23,13,5,10))
    pygame.draw.rect(s,(230,185,130),(11,5,10,9))
    pygame.draw.rect(s,(50,80,30),(9,3,14,5))
    pygame.draw.rect(s,(70,110,45),(9,3,14,1))
    pygame.draw.rect(s,(40,25,10),(13,8,3,2))
    pygame.draw.rect(s,(40,25,10),(18,8,3,2))
    pygame.draw.rect(s,(255,200,50),(14,7,1,1))
    pygame.draw.rect(s,(255,200,50),(19,7,1,1))
    return s

print("Generating v2 assets...")
save(make_coin(),         "coin.png")
save(make_hammer(),       "weapon_hammer.png")
save(make_boomerang(),    "weapon_boomerang.png")
save(make_shield(),       "weapon_shield.png")
save(make_dual_sword(),   "weapon_dual_sword.png")
save(make_lightning(),    "weapon_lightning.png")
save(make_skin_base(),    "skin_base.png")
save(make_skin_knight(),  "skin_knight.png")
save(make_skin_mage(),    "skin_mage.png")
save(make_skin_ninja(),   "skin_ninja.png")
save(make_skin_ranger(),  "skin_ranger.png")
print("Done!")
pygame.quit()
