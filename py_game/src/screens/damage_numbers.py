"""
Floating damage numbers — pop up at hit location, float up, fade out.
Also handles "+XP", "CRIT!", "MISS" style popups.
"""
import pygame, math, random

class DamageNumber:
    __slots__ = ['x','y','vy','text','color','font','alpha','life','max_life',
                 'scale','alive','bold']
    def __init__(self, x, y, text, color=(255,80,80), big=False):
        self.x = float(x) + random.uniform(-12,12)
        self.y = float(y)
        self.vy = -2.2 - random.uniform(0, 0.8)
        self.text   = str(text)
        self.color  = color
        self.life   = 55 if not big else 70
        self.max_life = self.life
        self.scale  = 1.3 if big else 1.0
        self.alive  = True
        self.bold   = big
        try:
            size = int(16 * self.scale)
            self.font = pygame.font.SysFont("monospace", size, bold=self.bold)
        except:
            self.font = None

    def update(self):
        self.y  += self.vy
        self.vy *= 0.91          # decelerate
        self.life -= 1
        if self.life <= 0: self.alive = False

    def draw(self, screen):
        if not self.alive or not self.font: return
        ratio = self.life / self.max_life
        alpha = int(255 * min(1.0, ratio * 2.5))  # fade out last 40%
        r,g,b = self.color
        surf  = self.font.render(self.text, True, (r,g,b))
        surf.set_alpha(alpha)
        screen.blit(surf, (int(self.x) - surf.get_width()//2, int(self.y)))


class DamageNumberSystem:
    def __init__(self):
        self.numbers = []

    def add(self, x, y, amount, kind="damage"):
        """
        kind: "damage" | "crit" | "heal" | "xp" | "boss"
        """
        if kind == "damage":
            text  = f"-{amount}"
            color = (255, 80, 80)
            big   = False
        elif kind == "crit":
            text  = f"CRIT! -{amount}"
            color = (255, 220, 50)
            big   = True
        elif kind == "heal":
            text  = f"+{amount} HP"
            color = (80, 255, 130)
            big   = False
        elif kind == "xp":
            text  = f"+{amount} XP"
            color = (80, 200, 255)
            big   = False
        elif kind == "boss":
            text  = f"-{amount}"
            color = (255, 50, 50)
            big   = True
        else:
            text  = str(amount)
            color = (220, 220, 220)
            big   = False

        self.numbers.append(DamageNumber(x, y, text, color, big))

    def add_text(self, x, y, text, color=(255,255,255), big=False):
        self.numbers.append(DamageNumber(x, y, text, color, big))

    def update(self):
        for n in self.numbers: n.update()
        self.numbers = [n for n in self.numbers if n.alive]

    def draw(self, screen):
        for n in self.numbers: n.draw(screen)

    def clear(self):
        self.numbers.clear()
