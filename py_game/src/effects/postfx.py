"""
Post-processing effects via ModernGL.
Renders the game to a texture then applies:
  - Bloom (bright areas glow)
  - Vignette (dark edges)
  - Chromatic aberration (RGB split on edges)
  - Optional scanlines (retro CRT look)
Falls back gracefully to plain blit if ModernGL unavailable.
"""
import pygame
import numpy as np

try:
    import moderngl
    _MGL_AVAILABLE = True
except ImportError:
    _MGL_AVAILABLE = False


# ── GLSL Shaders ─────────────────────────────────────────────────────────────
_VERT = """
#version 330 core
in vec2 in_vert;
in vec2 in_uv;
out vec2 uv;
void main() {
    gl_Position = vec4(in_vert, 0.0, 1.0);
    uv = in_uv;
}
"""

_FRAG_BLOOM_PASS1 = """
#version 330 core
uniform sampler2D tex;
uniform float threshold;
in vec2 uv;
out vec4 fragColor;
void main() {
    vec4 c = texture(tex, uv);
    float brightness = dot(c.rgb, vec3(0.2126, 0.7152, 0.0722));
    fragColor = brightness > threshold ? c : vec4(0.0);
}
"""

_FRAG_BLUR = """
#version 330 core
uniform sampler2D tex;
uniform vec2 direction;
uniform vec2 resolution;
in vec2 uv;
out vec4 fragColor;
void main() {
    vec2 off = direction / resolution;
    vec4 c = vec4(0.0);
    float weights[5] = float[](0.227027, 0.194595, 0.121622, 0.054054, 0.016216);
    c += texture(tex, uv) * weights[0];
    for (int i=1;i<5;i++) {
        c += texture(tex, uv + off*float(i)) * weights[i];
        c += texture(tex, uv - off*float(i)) * weights[i];
    }
    fragColor = c;
}
"""

_FRAG_COMPOSITE = """
#version 330 core
uniform sampler2D scene;
uniform sampler2D bloom;
uniform float bloom_strength;
uniform float vignette_strength;
uniform float chroma_strength;
uniform float time;
uniform bool scanlines;
in vec2 uv;
out vec4 fragColor;

vec3 chromatic(sampler2D t, vec2 p, float str) {
    vec2 d = (p - 0.5) * str;
    float r = texture(t, p - d).r;
    float g = texture(t, p     ).g;
    float b = texture(t, p + d).b;
    return vec3(r, g, b);
}

void main() {
    // Chromatic aberration
    vec3 col = chromatic(scene, uv, chroma_strength);
    // Add bloom
    col += texture(bloom, uv).rgb * bloom_strength;
    // Vignette
    vec2 vig = uv - 0.5;
    float v = 1.0 - dot(vig, vig) * vignette_strength;
    col *= clamp(v, 0.0, 1.0);
    // Scanlines
    if (scanlines) {
        float line = sin(uv.y * 600.0 * 3.14159) * 0.5 + 0.5;
        col *= 0.88 + 0.12 * line;
    }
    // Subtle color grade — slightly warm shadows, cool highlights
    col.r = pow(col.r, 0.95);
    col.b = pow(col.b, 1.05);
    fragColor = vec4(col, 1.0);
}
"""


class PostFX:
    """
    Usage:
        fx = PostFX(screen_w, screen_h)
        # in game loop:
        game_surf = fx.get_surface()        # draw your game here
        fx.render(screen, settings)         # applies shaders & blits to screen
    """
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.enabled = _MGL_AVAILABLE
        self._game_surf = pygame.Surface((width, height))

        if not self.enabled:
            print("[PostFX] ModernGL not available — running without shaders.")
            return

        try:
            self._init_gl(width, height)
        except Exception as e:
            print(f"[PostFX] GL init failed ({e}) — falling back.")
            self.enabled = False

    def _init_gl(self, w, h):
        import moderngl
        # Standalone context (offscreen)
        self.ctx = moderngl.create_standalone_context()
        ctx = self.ctx

        # Full-screen quad
        verts = np.array([
            -1,-1, 0,1,
             1,-1, 1,1,
            -1, 1, 0,0,
             1, 1, 1,0,
        ], dtype='f4')
        self.vbo = ctx.buffer(verts.tobytes())

        def _prog(vert, frag):
            return ctx.program(vertex_shader=vert, fragment_shader=frag)

        self.prog_bright    = _prog(_VERT, _FRAG_BLOOM_PASS1)
        self.prog_blur      = _prog(_VERT, _FRAG_BLUR)
        self.prog_composite = _prog(_VERT, _FRAG_COMPOSITE)

        def _vao(prog):
            return ctx.vertex_array(prog, [(self.vbo,'2f 2f','in_vert','in_uv')])

        self.vao_bright    = _vao(self.prog_bright)
        self.vao_blur      = _vao(self.prog_blur)
        self.vao_composite = _vao(self.prog_composite)

        def _fbo(w2=None, h2=None):
            w2=w2 or w; h2=h2 or h
            tex = ctx.texture((w2,h2), 4)
            tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
            return ctx.framebuffer(color_attachments=[tex]), tex

        self.fbo_scene,  self.tex_scene  = _fbo()
        self.fbo_bright, self.tex_bright = _fbo(w//2, h//2)
        self.fbo_blurH,  self.tex_blurH  = _fbo(w//2, h//2)
        self.fbo_blurV,  self.tex_blurV  = _fbo(w//2, h//2)
        self.fbo_out,    self.tex_out    = _fbo()

        self._tick = 0
        print("[PostFX] ModernGL shaders ready ✓")

    # ── Public API ────────────────────────────────────────────────────────
    def get_surface(self):
        """Return the pygame Surface to draw the game onto."""
        return self._game_surf

    def render(self, screen, settings=None):
        """Process _game_surf through shaders and blit result to screen."""
        if not self.enabled:
            screen.blit(self._game_surf, (0, 0))
            return

        s = settings or {}
        bloom_str  = s.get("bloom",    0.55)
        vignette   = s.get("vignette", 2.20)
        chroma     = s.get("chroma",   0.006)
        use_scan   = s.get("scanlines",False)

        try:
            self._tick += 1
            ctx = self.ctx

            # 1. Upload pygame surface → GL texture
            raw = pygame.image.tobytes(self._game_surf, "RGBA", False)
            self.tex_scene.write(raw)

            # 2. Extract bright areas (half-res)
            self.fbo_bright.use()
            ctx.viewport = (0, 0, self.w//2, self.h//2)
            self.tex_scene.use(0)
            self.prog_bright['tex'] = 0
            self.prog_bright['threshold'] = 0.45
            self.vao_bright.render(moderngl.TRIANGLE_STRIP)

            # 3. Blur H
            self.fbo_blurH.use()
            self.tex_bright.use(0)
            self.prog_blur['tex'] = 0
            self.prog_blur['direction'] = (1.5, 0.0)
            self.prog_blur['resolution'] = (self.w//2, self.h//2)
            self.vao_blur.render(moderngl.TRIANGLE_STRIP)

            # 4. Blur V
            self.fbo_blurV.use()
            self.tex_blurH.use(0)
            self.prog_blur['tex'] = 0
            self.prog_blur['direction'] = (0.0, 1.5)
            self.prog_blur['resolution'] = (self.w//2, self.h//2)
            self.vao_blur.render(moderngl.TRIANGLE_STRIP)

            # 5. Composite: scene + bloom + vignette + chroma
            self.fbo_out.use()
            ctx.viewport = (0, 0, self.w, self.h)
            self.tex_scene.use(0)
            self.tex_blurV.use(1)
            self.prog_composite['scene']          = 0
            self.prog_composite['bloom']          = 1
            self.prog_composite['bloom_strength'] = bloom_str
            self.prog_composite['vignette_strength'] = vignette
            self.prog_composite['chroma_strength']   = chroma
            self.prog_composite['time']           = self._tick * 0.016
            self.prog_composite['scanlines']      = use_scan
            self.vao_composite.render(moderngl.TRIANGLE_STRIP)

            # 6. Read back to pygame surface
            data = self.fbo_out.read(components=4)
            out  = pygame.image.frombytes(data, (self.w, self.h), "RGBA", True)
            screen.blit(out, (0, 0))

        except Exception as e:
            # Any GL error → fallback silently
            screen.blit(self._game_surf, (0, 0))

    def destroy(self):
        if self.enabled:
            try: self.ctx.release()
            except: pass
