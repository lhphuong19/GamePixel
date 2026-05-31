"""Audio Manager — SFX + procedural BGM drone."""
import pygame, os, math, random

SND_DIR = os.path.join(os.path.dirname(__file__),'..','..','assets','sounds','sfx')

_SFX = {
    "sword_hit":   "sword_hit.wav",
    "spear_hit":   "spear_hit.wav",
    "wand_hit":    "wand_hit.wav",
    "enemy_death": "enemy_death.wav",
    "player_hurt": "player_hurt.wav",
    "gem_pickup":  "gem_pickup.wav",
    "level_up":    "level_up.wav",
    "stage_clear": "stage_clear.wav",
    "boss_appear": "boss_appear.wav",
    "menu_click":  "menu_click.wav",
}

class AudioManager:
    def __init__(self):
        self._ok      = False
        self._volume  = 0.5
        self._sounds  = {}
        self._bgm_ch  = None
        self._bgm_mood= None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050,size=-16,channels=2,buffer=512)
            self._load(); self._ok=True
        except Exception as e:
            print(f"[Audio] init failed: {e}")

    def _load(self):
        for k,f in _SFX.items():
            p=os.path.join(SND_DIR,f)
            try: self._sounds[k]=pygame.mixer.Sound(p)
            except: pass

    def set_volume(self, v010: int):
        self._volume=max(0,min(10,v010))/10
        for s in self._sounds.values():
            s.set_volume(self._volume*0.85)
        if self._bgm_ch:
            self._bgm_ch.set_volume(self._volume*0.3)

    def play(self, key: str, scale=1.0):
        if not self._ok: return
        s=self._sounds.get(key)
        if s:
            ch=s.play()
            if ch: ch.set_volume(self._volume*0.85*scale)

    # ── Procedural BGM ────────────────────────────────────────────────────
    def start_bgm(self, mood="normal"):
        if not self._ok: return
        try:
            import numpy as np
            self._gen_bgm(mood, np)
        except ImportError:
            pass

    def _gen_bgm(self, mood, np):
        rate=22050; dur=4.0; n=int(rate*dur)
        t=np.linspace(0,dur,n,False)
        presets={
            "normal": ([110,138.6,165,220], 0.12),
            "boss":   ([55,82.5,110],        0.18),
            "clear":  ([261,329,392,523],    0.14),
        }
        freqs,amp=presets.get(mood,presets["normal"])
        wave=np.zeros(n)
        for f in freqs:
            wave+=np.sin(2*np.pi*f*t)*amp
            wave+=np.sin(2*np.pi*f*1.003*t)*amp*0.25
        wave*=(0.85+0.15*np.sin(2*np.pi*0.5*t))
        fd=int(rate*0.05)
        wave[:fd]*=np.linspace(0,1,fd)
        wave[-fd:]*=np.linspace(1,0,fd)
        arr = (wave*32767).astype(np.int16)
        # pygame mixer thường là stereo → cần array 2D (samples, 2)
        if pygame.mixer.get_init()[2] == 2:   # stereo
            arr = np.column_stack([arr, arr])
        snd = pygame.sndarray.make_sound(arr)
        snd.set_volume(self._volume*0.3)
        if self._bgm_ch: self._bgm_ch.stop()
        self._bgm_ch=snd.play(loops=-1)
        self._bgm_mood=mood

    def set_bgm_mood(self, mood):
        if mood!=self._bgm_mood: self.start_bgm(mood)

    def stop_bgm(self):
        if self._bgm_ch: self._bgm_ch.stop()
        self._bgm_mood=None

    def stop_all(self):
        self.stop_bgm()
        if self._ok: pygame.mixer.stop()

_audio=None
def get_audio()->AudioManager:
    global _audio
    if _audio is None: _audio=AudioManager()
    return _audio
