"""Generate all pixel-art assets for Pixel Survivors"""
import pygame, os, math
pygame.init()

OUT = "/home/claude/py_game/assets/images"
os.makedirs(OUT, exist_ok=True)

def save(surf, name):
    pygame.image.save(surf, f"{OUT}/{name}")
    print(f"  saved {name}")

# ── helpers ─────────────────────────────────────────────────
def blank(w, h): return pygame.Surface((w,h), pygame.SRCALPHA)

# ── BACKGROUNDS ─────────────────────────────────────────────
def make_grass():
    import random; random.seed(7)
    s = pygame.Surface((64,64)); s.fill((34,80,34))
    for _ in range(50):
        x,y = random.randint(0,63), random.randint(0,63)
        c = random.choice([(40,100,40),(28,65,28),(55,115,55),(20,55,20)])
        pygame.draw.rect(s, c, (x,y, random.randint(2,6), random.randint(2,6)))
    return s

def make_menu_bg():
    s = pygame.Surface((800,600)); s.fill((15,12,25))
    import random; random.seed(42)
    for _ in range(120):
        x,y = random.randint(0,799), random.randint(0,599)
        r   = random.randint(0,255)
        pygame.draw.circle(s,(r,r,min(255,r+80)),(x,y),random.randint(1,2))
    # gradient overlay
    for y in range(0,600,4):
        alpha = int(60*(y/600))
        pygame.draw.rect(s,(10,5,30,0),(0,y,800,4))
    return s

# ── PLAYERS ─────────────────────────────────────────────────
def make_warrior():
    s = blank(32,32)
    # legs
    pygame.draw.rect(s,(60,90,160),(10,24,5,8))
    pygame.draw.rect(s,(60,90,160),(17,24,5,8))
    # body armor
    pygame.draw.rect(s,(80,130,210),(8,13,16,12))
    pygame.draw.rect(s,(50,80,150),(8,13,16,2))   # collar
    # shoulder pads
    pygame.draw.rect(s,(100,150,230),(5,13,4,6))
    pygame.draw.rect(s,(100,150,230),(23,13,4,6))
    # arms
    pygame.draw.rect(s,(255,195,145),(5,19,4,5))
    pygame.draw.rect(s,(255,195,145),(23,19,4,5))
    # head
    pygame.draw.rect(s,(255,195,145),(11,5,10,9))
    # helmet
    pygame.draw.rect(s,(70,100,180),(10,3,12,5))
    pygame.draw.rect(s,(50,75,150),(9,5,14,2))
    pygame.draw.rect(s,(120,160,220),(11,4,10,2))  # shine
    # visor
    pygame.draw.rect(s,(40,40,70),(12,7,3,3))
    pygame.draw.rect(s,(40,40,70),(17,7,3,3))
    pygame.draw.rect(s,(80,100,200),(12,7,3,1))    # eye glow
    pygame.draw.rect(s,(80,100,200),(17,7,3,1))
    return s

def make_mage():
    s = blank(32,32)
    # robe body
    pygame.draw.rect(s,(100,50,150),(8,13,16,15))
    pygame.draw.rect(s,(130,70,190),(9,14,14,1))   # robe trim
    # star pattern on robe
    pygame.draw.rect(s,(200,180,255),(13,17,2,2))
    pygame.draw.rect(s,(200,180,255),(17,20,2,2))
    # sleeves
    pygame.draw.rect(s,(80,40,120),(5,13,5,10))
    pygame.draw.rect(s,(80,40,120),(22,13,5,10))
    # hands glowing
    pygame.draw.rect(s,(180,230,255),(5,22,5,4))
    pygame.draw.rect(s,(180,230,255),(22,22,5,4))
    # head
    pygame.draw.rect(s,(255,210,165),(11,6,10,9))
    # hat
    pts = [(16,0),(9,8),(23,8)]
    pygame.draw.polygon(s,(70,20,100),pts)
    pygame.draw.rect(s,(90,30,130),(8,7,16,3))
    pygame.draw.rect(s,(160,80,220),(8,7,16,1))  # hat band
    # eyes (arcane glow)
    pygame.draw.rect(s,(200,100,255),(12,9,3,2))
    pygame.draw.rect(s,(200,100,255),(17,9,3,2))
    return s

def make_archer():
    s = blank(32,32)
    # pants
    pygame.draw.rect(s,(80,55,30),(10,22,5,10))
    pygame.draw.rect(s,(80,55,30),(17,22,5,10))
    # leather vest
    pygame.draw.rect(s,(140,95,50),(9,13,14,10))
    pygame.draw.rect(s,(110,75,35),(9,13,14,1))
    pygame.draw.rect(s,(170,120,65),(10,14,12,2))  # buckle
    # arms
    pygame.draw.rect(s,(200,155,100),(5,13,5,10))
    pygame.draw.rect(s,(200,155,100),(22,13,5,10))
    # hands
    pygame.draw.rect(s,(230,185,130),(5,22,5,4))
    pygame.draw.rect(s,(230,185,130),(22,22,5,4))
    # head
    pygame.draw.rect(s,(230,185,130),(11,5,10,9))
    # hood
    pygame.draw.rect(s,(100,70,30),(9,3,14,6))
    pygame.draw.rect(s,(130,90,45),(9,3,14,1))    # hood trim
    # eyes
    pygame.draw.rect(s,(50,30,10),(12,7,3,2))
    pygame.draw.rect(s,(50,30,10),(17,7,3,2))
    pygame.draw.rect(s,(255,200,100),(13,7,1,1))  # hawk-eye gleam
    pygame.draw.rect(s,(255,200,100),(18,7,1,1))
    return s

# ── ENEMIES ─────────────────────────────────────────────────
def make_slime():
    s = blank(28,28)
    pygame.draw.ellipse(s,(200,40,40),(2,8,24,18))
    pygame.draw.ellipse(s,(240,80,80),(4,6,20,14))
    pygame.draw.rect(s,(255,255,255),(7,10,5,5))
    pygame.draw.rect(s,(255,255,255),(16,10,5,5))
    pygame.draw.rect(s,(20,20,20),(8,11,3,3))
    pygame.draw.rect(s,(20,20,20),(17,11,3,3))
    pygame.draw.rect(s,(100,10,10),(9,18,10,3))
    pygame.draw.rect(s,(255,255,255),(10,19,2,2))
    pygame.draw.rect(s,(255,255,255),(16,19,2,2))
    pygame.draw.ellipse(s,(240,80,80),(4,3,8,8))
    pygame.draw.ellipse(s,(240,80,80),(16,3,8,8))
    return s

# ── WEAPONS ─────────────────────────────────────────────────
def make_sword():
    """32x10 sword sprite — blade + guard + grip"""
    s = blank(36,10)
    # grip
    pygame.draw.rect(s,(120,75,30),(0,3,10,4))
    pygame.draw.rect(s,(160,105,50),(1,4,8,2))
    # guard
    pygame.draw.rect(s,(200,170,80),(9,1,4,8))
    pygame.draw.rect(s,(240,210,100),(10,2,2,6))
    # blade
    pygame.draw.rect(s,(200,210,230),(13,3,18,4))
    pygame.draw.rect(s,(230,240,255),(13,3,18,2))  # shine
    pygame.draw.rect(s,(160,170,190),(13,5,18,2))  # shadow
    # tip
    pygame.draw.rect(s,(220,230,250),(31,4,4,2))
    pygame.draw.rect(s,(255,255,255),(33,4,2,1))
    return s

def make_spear():
    """48x8 spear — long shaft + tip"""
    s = blank(52,8)
    # shaft
    pygame.draw.rect(s,(120,80,40),(0,2,38,4))
    pygame.draw.rect(s,(160,110,60),(1,2,36,1))  # wood shine
    pygame.draw.rect(s,(80,50,20),(1,5,36,1))    # shadow
    # binding
    pygame.draw.rect(s,(180,140,80),(34,1,4,6))
    pygame.draw.rect(s,(220,180,100),(35,2,2,4))
    # spearhead
    pygame.draw.polygon(s,(210,220,240),[(38,0),(52,4),(38,8)])
    pygame.draw.polygon(s,(240,250,255),[(38,0),(52,4),(38,3)])  # shine half
    pygame.draw.polygon(s,(160,170,190),[(38,5),(52,4),(38,8)])  # shadow half
    return s

def make_wand():
    """24x8 magic wand — staff + orb"""
    s = blank(28,8)
    # staff
    pygame.draw.rect(s,(100,65,30),(0,3,18,3))
    pygame.draw.rect(s,(140,95,50),(0,3,18,1))
    # orb glow outer
    pygame.draw.circle(s,(80,0,140),(22,4),5)
    pygame.draw.circle(s,(160,50,220),(22,4),4)
    pygame.draw.circle(s,(200,120,255),(22,4),2)
    pygame.draw.circle(s,(240,200,255),(22,4),1)
    return s

# ── PICKUPS ─────────────────────────────────────────────────
def make_gem():
    s = blank(14,14)
    pts = [(7,1),(13,5),(11,13),(3,13),(1,5)]
    pygame.draw.polygon(s,(0,220,120),pts)
    pygame.draw.polygon(s,(0,255,160),pts,1)
    pygame.draw.polygon(s,(180,255,220),[(7,2),(11,5),(7,4)],0)
    return s

def make_heart():
    s = blank(16,16)
    pygame.draw.circle(s,(230,50,50),(5,6),4)
    pygame.draw.circle(s,(230,50,50),(11,6),4)
    pygame.draw.polygon(s,(230,50,50),[(1,8),(8,15),(15,8),(11,4),(8,7),(5,4)])
    pygame.draw.circle(s,(255,120,120),(4,5),2)
    return s

# ── UI ICONS (upgrade cards) ─────────────────────────────────
def make_icon(color, symbol):
    """32x32 icon for upgrade card"""
    s = blank(32,32)
    pygame.draw.rect(s,(40,35,60),(0,0,32,32),border_radius=6)
    pygame.draw.rect(s,color,(2,2,28,28),2,border_radius=5)
    font = pygame.font.SysFont("monospace",18,bold=True)
    txt  = font.render(symbol,True,color)
    s.blit(txt,(16-txt.get_width()//2, 16-txt.get_height()//2))
    return s

# ── GENERATE ALL ────────────────────────────────────────────
print("Generating assets...")
save(make_grass(),    "grass.png")
save(make_menu_bg(),  "menu_bg.png")
save(make_warrior(),  "player_warrior.png")
save(make_mage(),     "player_mage.png")
save(make_archer(),   "player_archer.png")
save(make_slime(),    "enemy.png")
save(make_sword(),    "weapon_sword.png")
save(make_spear(),    "weapon_spear.png")
save(make_wand(),     "weapon_wand.png")
save(make_gem(),      "gem.png")
save(make_heart(),    "heart.png")
save(make_icon((100,200,255),"⚔"), "icon_sword.png")
save(make_icon((255,180,80), "↑"), "icon_upgrade.png")
print("Done!")
pygame.quit()
