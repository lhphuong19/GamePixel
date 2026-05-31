"""Generate simple sound effects as WAV files using numpy + wave."""
import wave, struct, math, random, os, array

OUT = "assets/sounds"
os.makedirs(OUT, exist_ok=True)

RATE = 22050

def save_wav(name, samples):
    path = f"{OUT}/{name}"
    with wave.open(path, 'w') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        data = array.array('h', [max(-32767,min(32767,int(s))) for s in samples])
        w.writeframes(data.tobytes())
    print(f"  saved {name}")

def sine(freq, dur, vol=0.5, fade_out=True):
    n = int(RATE * dur)
    s = []
    for i in range(n):
        t = i / RATE
        v = math.sin(2*math.pi*freq*t) * vol * 32767
        if fade_out:
            v *= max(0, 1 - i/n)
        s.append(v)
    return s

def noise(dur, vol=0.3):
    n = int(RATE * dur)
    return [random.uniform(-1,1)*vol*32767 for _ in range(n)]

def mix(*tracks):
    length = max(len(t) for t in tracks)
    out = []
    for i in range(length):
        v = sum(t[i] if i < len(t) else 0 for t in tracks)
        out.append(v / len(tracks) * 1.8)
    return out

def sweep(f1, f2, dur, vol=0.5):
    n = int(RATE * dur)
    s = []
    phase = 0.0
    for i in range(n):
        t = i/n
        freq = f1 + (f2-f1)*t
        phase += 2*math.pi*freq/RATE
        v = math.sin(phase) * vol * 32767 * max(0,1-t)
        s.append(v)
    return s

print("Generating sounds...")

# Sword hit — metallic clang
sword = mix(
    sine(800, 0.08, 0.6),
    sine(1200,0.06, 0.4),
    [random.uniform(-1,1)*0.3*32767*max(0,1-i/int(RATE*0.08))
     for i in range(int(RATE*0.08))]
)
save_wav("sword_hit.wav", sword)

# Spear hit — lower thud
spear = mix(sine(400,0.12,0.7), sine(600,0.08,0.4), noise(0.06,0.2))
save_wav("spear_hit.wav", spear)

# Wand hit — magic zap
wand = mix(sweep(1800,400,0.18,0.5), sine(900,0.1,0.3))
save_wav("wand_hit.wav", wand)

# Enemy death — crunch
death = mix(
    sweep(600,100,0.25,0.6),
    noise(0.15,0.5),
    sine(300,0.15,0.4)
)
save_wav("enemy_death.wav", death)

# Player hurt — low impact
hurt = mix(sine(200,0.2,0.8), noise(0.12,0.4), sweep(400,150,0.2,0.5))
save_wav("player_hurt.wav", hurt)

# Gem pickup — bright chime
gem_s = mix(sine(1200,0.15,0.5), sine(1500,0.12,0.4), sine(1800,0.08,0.3))
save_wav("gem_pickup.wav", gem_s)

# Level up — ascending arpeggio
lvl = []
for freq in [523,659,784,1047]:
    lvl += sine(freq, 0.12, 0.5, fade_out=False)
    lvl += sine(freq, 0.03, 0.0)
save_wav("level_up.wav", lvl)

# Stage clear — fanfare
clear = []
for freq,dur in [(523,0.1),(659,0.1),(784,0.1),(1047,0.3)]:
    clear += sine(freq, dur, 0.6, fade_out=False)
save_wav("stage_clear.wav", clear)

# Boss appear — dramatic low boom
boss = mix(
    sweep(150,60,0.6,0.8),
    sine(80,0.5,0.7),
    noise(0.4,0.3)
)
save_wav("boss_appear.wav", boss)

# Menu click — soft tick
click = sine(800, 0.05, 0.3)
save_wav("menu_click.wav", click)

# BGM is too complex to generate here — we'll use pygame tone generation at runtime
print("Done!")
