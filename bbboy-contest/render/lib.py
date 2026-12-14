"""Drawing toolkit for the BB Boy animation: canvas, character, props, backgrounds, effects.
Everything is drawn with PIL on a 1280x720 'world'; a camera crop/zoom is applied afterwards."""
import math, random, functools
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import numpy as np

W, H, FPS = 1280, 720, 24
ROOT = __import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/.."
GROUND = 640

# ---------------------------------------------------------------- utils
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def smooth(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in(t): t = clamp(t); return t ** 3
def back_out(t, s=1.70158):
    t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def ramp(t, a, b): return smooth((t - a) / (b - a)) if b > a else float(t >= a)
def kf(t, keys, f=smooth):
    """keys: [(time, value), ...] -> eased interpolation (value may be a number or tuple)."""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = f((t - t0) / (t1 - t0))
            if isinstance(v0, tuple): return tuple(lerp(a, b, u) for a, b in zip(v0, v1))
            return lerp(v0, v1, u)
    return keys[-1][1]

@functools.lru_cache(None)
def font(size, display=True):
    p = "/usr/share/fonts/opentype/inter/" + ("InterDisplay-Bold.otf" if display else "Inter-Bold.otf")
    return ImageFont.truetype(p, size)

def vgrad(w, h, top, bottom):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top, float)[None, None, :] * (1 - t) + np.array(bottom, float)[None, None, :] * t
    return Image.fromarray(np.repeat(a, w, axis=1).astype(np.uint8), "RGB")

def radial(w, h, cx, cy, r, inner, outer):
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.clip(np.hypot(xx - cx, yy - cy) / r, 0, 1)[..., None]
    a = np.array(inner, float) * (1 - d) + np.array(outer, float) * d
    return Image.fromarray(a.astype(np.uint8), "RGB")

def glow(size, color, alpha=160):
    """Soft round glow sprite."""
    s = size
    yy, xx = np.mgrid[0:s, 0:s]
    d = np.clip(1 - np.hypot(xx - s / 2, yy - s / 2) / (s / 2), 0, 1) ** 2
    a = np.zeros((s, s, 4), np.uint8); a[..., :3] = color; a[..., 3] = (d * alpha).astype(np.uint8)
    return Image.fromarray(a, "RGBA")

# ---------------------------------------------------------------- assets
@functools.lru_cache(None)
def pose(k):
    return Image.open(f"{ROOT}/assets/cut/pose{k}.png").convert("RGBA")

@functools.lru_cache(None)
def happy_pose():
    """Pose 1 with closed happy eyes and a big gold smile (the twist ending)."""
    im = pose(1).copy(); d = ImageDraw.Draw(im)
    body = (22, 22, 24, 255)
    for x0 in (86, 168):
        d.ellipse((x0, 152, x0 + 86, 218), fill=body)
    for x0 in (96, 178):
        d.arc((x0, 176, x0 + 64, 222), 195, 345, fill=(250, 250, 250, 255), width=10)
    d.ellipse((140, 212, 200, 240), fill=body)
    d.arc((136, 196, 206, 244), 25, 155, fill=(226, 180, 84, 255), width=9)
    return im

@functools.lru_cache(None)
def shadow_sprite():
    s = Image.new("RGBA", (300, 60), (0, 0, 0, 0))
    ImageDraw.Draw(s).ellipse((20, 12, 280, 48), fill=(0, 0, 0, 120))
    return s.filter(ImageFilter.GaussianBlur(9))

@functools.lru_cache(None)
def prop(name):
    return Image.open(f"{ROOT}/assets/cut/{name}.png").convert("RGBA")

@functools.lru_cache(None)
def logo(color="white"):
    return Image.open(f"{ROOT}/assets/logo_{color}.png").convert("RGBA")

@functools.lru_cache(None)
def b_glyph():
    lg = logo("black"); return lg.crop((0, 0, 280, lg.height))

@functools.lru_cache(None)
def coin_sprite(size=200, silver=False):
    s = size; im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    base = (196, 199, 204) if silver else (214, 168, 58)
    dark = (120, 124, 130) if silver else (150, 104, 24)
    light = (245, 246, 248) if silver else (255, 226, 130)
    disc = radial(s, s, s * 0.35, s * 0.3, s * 0.85, light, dark).convert("RGBA")
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse((2, 2, s - 3, s - 3), fill=255)
    im.paste(disc, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.ellipse((s * .1, s * .1, s * .9, s * .9), outline=dark + (255,), width=max(2, s // 40))
    g = b_glyph(); gw = int(s * 0.46); g = g.resize((gw, int(g.height * gw / g.width)), Image.LANCZOS)
    col = Image.new("RGBA", g.size, dark + (255,)); col.putalpha(g.getchannel("A"))
    hi = Image.new("RGBA", g.size, light + (200,)); hi.putalpha(g.getchannel("A").point(lambda v: v * 0.7))
    gx, gy = (s - g.width) // 2, (s - g.height) // 2
    im.alpha_composite(hi, (gx - 2, gy - 2)); im.alpha_composite(col, (gx, gy))
    return im

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, bg):
        self.img = bg.convert("RGBA").copy()
        self.d = ImageDraw.Draw(self.img)
        self.flash = 0.0; self.fade = 0.0; self.post = []   # post-camera overlays

    def paste(self, sprite, cx, cy, w=None, h=None, rot=0.0, alpha=1.0, flip=False, anchor="center"):
        if w is None and h is None: w, h = sprite.size
        elif w is None: w = sprite.width * h / sprite.height
        elif h is None: h = sprite.height * w / sprite.width
        w, h = max(1, int(w)), max(1, int(h))
        s = sprite.resize((w, h), Image.BILINEAR)
        if flip: s = s.transpose(Image.FLIP_LEFT_RIGHT)
        if rot: s = s.rotate(rot, Image.BICUBIC, expand=True)
        if alpha < 1: s.putalpha(s.getchannel("A").point(lambda v: int(v * clamp(alpha))))
        x = cx - s.width / 2
        y = cy - s.height / 2 if anchor == "center" else cy - s.height
        self._comp(s, int(x), int(y))

    def _comp(self, s, x, y):
        # alpha_composite needs the sprite fully inside -> crop to canvas
        x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + s.width, W), min(y + s.height, H)
        if x1 <= x0 or y1 <= y0: return
        self.img.alpha_composite(s.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

    def char(self, k, x, y=GROUND, h=330, rot=0.0, flip=False, sq=1.0, alpha=1.0, shadow=True, img=None):
        """BB Boy with feet at (x, y). sq>1 stretches tall, <1 squashes."""
        src = img or (happy_pose() if k == "happy" else pose(k))
        hh = h * sq; ww = src.width * h / src.height / math.sqrt(sq)
        if shadow:
            self.paste(shadow_sprite(), x, y - 4, w=ww * 0.95, alpha=alpha)
        # rotate around the feet: offset centre
        cx = x + math.sin(math.radians(rot)) * hh / 2
        cy = y - math.cos(math.radians(rot)) * hh / 2
        self.paste(src, cx, cy, ww, hh, rot=rot, alpha=alpha, flip=flip)

    def coin(self, x, y, r, spin=0.0, alpha=1.0, silver=False, rot=0.0):
        sx = max(0.08, abs(math.cos(spin)))
        self.paste(coin_sprite(200, silver), x, y, w=2 * r * sx, h=2 * r, alpha=alpha, rot=rot)

    def text(self, s, x, y, size, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0), alpha=1.0, display=True, post=False):
        def draw(img):
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(layer).text((x, y), s, font=font(size, display), fill=fill + (int(255 * alpha),),
                                       anchor="mm", stroke_width=stroke, stroke_fill=stroke_fill + (int(255 * alpha),))
            img.alpha_composite(layer)
        if alpha <= 0: return
        if post: self.post.append(draw)
        else: draw(self.img)

    def overlay(self, color, a):
        if a <= 0: return
        self.img.alpha_composite(Image.new("RGBA", (W, H), color + (int(255 * clamp(a)),)))

# ---------------------------------------------------------------- effects
def sparkles(c, t, seed, n=14, box=(0, 0, W, H), color=(255, 236, 170), size=14):
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(box[0], box[2]); y = rnd.uniform(box[1], box[3])
        ph = rnd.random(); sp = rnd.uniform(0.8, 1.6)
        a = max(0.0, math.sin((t * sp + ph) * math.pi * 2))
        if a < 0.05: continue
        r = size * a * rnd.uniform(0.6, 1.2)
        col = color + (int(230 * a),)
        c.d.polygon([(x, y - r), (x + r * .22, y - r * .22), (x + r, y), (x + r * .22, y + r * .22),
                     (x, y + r), (x - r * .22, y + r * .22), (x - r, y), (x - r * .22, y - r * .22)], fill=col)

def confetti(c, t, seed, n=90, t0=0.0):
    rnd = random.Random(seed)
    cols = [(212, 175, 55), (230, 230, 235), (255, 214, 102), (160, 164, 170), (250, 250, 250)]
    for i in range(n):
        x0 = rnd.uniform(-50, W + 50); v = rnd.uniform(150, 320); st = rnd.uniform(-1.2, 0.5)
        tt = t - t0 - st
        if tt < 0: continue
        y = -30 + v * tt
        if y > H + 30: continue
        x = x0 + math.sin(tt * rnd.uniform(1, 3) + i) * 40
        a = tt * rnd.uniform(3, 8) + i; s = rnd.uniform(6, 13)
        dx, dy = math.cos(a) * s, abs(math.sin(a * 1.3)) * s * 0.6 + 2
        c.d.polygon([(x - dx, y - dy), (x + dx, y - dy), (x + dx, y + dy), (x - dx, y + dy)], fill=rnd.choice(cols) + (255,))

def speedlines(c, t, seed, n=26, color=(255, 255, 255), alpha=110, speed=2400):
    rnd = random.Random(seed)
    for i in range(n):
        y = rnd.uniform(40, H - 40); L = rnd.uniform(80, 300); off = rnd.uniform(0, W + L)
        x = W + L - ((t * speed + off) % (W + 2 * L))
        c.d.line((x, y, x + L, y), fill=color + (alpha,), width=rnd.choice((2, 3, 4)))

def coin_burst(c, t, x, y, seed, n=26, power=520, r=16, t0=0.0, gravity=1300):
    rnd = random.Random(seed); tt = t - t0
    if tt < 0: return
    for i in range(n):
        ang = rnd.uniform(math.pi * 1.1, math.pi * 1.9); v = rnd.uniform(0.4, 1.0) * power
        px = x + math.cos(ang) * v * tt; py = y + math.sin(ang) * v * tt + 0.5 * gravity * tt * tt
        if py > H + 40: continue
        c.coin(px, py, r * rnd.uniform(0.7, 1.2), spin=tt * rnd.uniform(6, 14) + i, silver=(i % 4 == 0))

def steam(c, t, x, y, n=3, h=120, alpha=120):
    for i in range(n):
        pts = []
        for k in range(16):
            u = k / 15; yy = y - u * h
            xx = x + (i - (n - 1) / 2) * 22 + math.sin(u * 6 + t * 3 + i * 2) * 10 * u
            pts.append((xx, yy))
        a = int(alpha * (0.6 + 0.4 * math.sin(t * 2 + i)))
        c.d.line(pts, fill=(255, 255, 255, a), width=6, joint="curve")

def stars_sky(c, seed, n=70, ymax=380):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(0, W), rnd.uniform(0, ymax); r = rnd.choice((1, 1, 1.5, 2))
        c.d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randint(90, 220)))

# ---------------------------------------------------------------- props drawn in code
def skyline(d, seed, base, color, lit=(255, 214, 120), n=26, hmin=80, hmax=300, x0=0, x1=W, win=0.35):
    rnd = random.Random(seed); x = x0
    while x < x1:
        w = rnd.uniform(40, 110); h = rnd.uniform(hmin, hmax)
        d.rectangle((x, base - h, x + w, base), fill=color)
        for wy in range(int(base - h + 12), int(base - 8), 16):
            for wx in range(int(x + 8), int(x + w - 8), 14):
                if rnd.random() < win:
                    d.rectangle((wx, wy, wx + 5, wy + 7), fill=lit)
        x += w + rnd.uniform(-10, 8)

def robot(c, x, y, arm_up=0.0, holding=None):
    """Silver butler robot standing at (x, y) feet. arm_up 0..1 lifts the right arm."""
    d = c.d
    d.rounded_rectangle((x - 55, y - 230, x + 55, y - 60), 30, fill=(196, 199, 205), outline=(120, 124, 130), width=4)
    d.rounded_rectangle((x - 45, y - 330, x + 45, y - 245), 22, fill=(210, 212, 216), outline=(120, 124, 130), width=4)
    d.rounded_rectangle((x - 32, y - 315, x + 32, y - 262), 14, fill=(20, 22, 26))
    d.ellipse((x - 20, y - 300, x - 6, y - 286), fill=(120, 220, 255)); d.ellipse((x + 6, y - 300, x + 20, y - 286), fill=(120, 220, 255))
    d.rectangle((x - 6, y - 248, x + 6, y - 228), fill=(150, 153, 158))
    d.rounded_rectangle((x - 40, y - 62, x - 12, y), 10, fill=(150, 153, 158))
    d.rounded_rectangle((x + 12, y - 62, x + 40, y), 10, fill=(150, 153, 158))
    d.line((x + 52, y - 200, x + 90, y - 150), fill=(150, 153, 158), width=16)
    ay = lerp(-140, -300, arm_up)
    d.line((x - 52, y - 200, x - 100, y + ay + 60), fill=(150, 153, 158), width=16)
    d.ellipse((x - 112, y + ay + 48, x - 88, y + ay + 72), fill=(212, 175, 55))
    # bow tie
    d.polygon([(x - 18, y - 230), (x, y - 220), (x - 18, y - 210)], fill=(20, 20, 22))
    d.polygon([(x + 18, y - 230), (x, y - 220), (x + 18, y - 210)], fill=(20, 20, 22))

def sneaker_icon(c, x, y, w):
    p = pose(1); shoe = p.crop((int(p.width * 0.08), int(p.height * 0.8), int(p.width * 0.5), p.height))
    c.paste(shoe, x, y, w=w)

def shoebox(d, x, y, w, h, lid=(200, 202, 208)):
    d.rectangle((x, y, x + w, y + h), fill=(22, 22, 24), outline=(70, 70, 74), width=2)
    d.rectangle((x - 3, y - 6, x + w + 3, y + h * 0.22), fill=lid)
    d.rectangle((x + w * 0.4, y - 6, x + w * 0.6, y + h), fill=(212, 175, 55))

def noodle_cup(c, x, y, s=1.0):
    d = c.d
    top, bot = 70 * s, 52 * s; h = 110 * s
    d.polygon([(x - top, y - h), (x + top, y - h), (x + bot, y), (x - bot, y)], fill=(245, 243, 238))
    d.polygon([(x - top * 0.96, y - h * 0.72), (x + top * 0.96, y - h * 0.72), (x + top * 0.88, y - h * 0.45), (x - top * 0.88, y - h * 0.45)], fill=(200, 40, 40))
    d.text((x, y - h * 0.585), "NOODLES", font=font(int(18 * s)), fill=(255, 255, 255), anchor="mm")
    d.ellipse((x - top, y - h - 12 * s, x + top, y - h + 12 * s), fill=(235, 190, 110))
    for i in range(5):
        d.arc((x - 50 * s + i * 18 * s, y - h - 10 * s, x - 20 * s + i * 18 * s, y - h + 8 * s), 180, 360, fill=(250, 220, 150), width=3)
    d.line((x + 20 * s, y - h - 5 * s, x + 75 * s, y - h - 95 * s), fill=(150, 110, 60), width=int(6 * s))
    d.line((x + 34 * s, y - h - 2 * s, x + 90 * s, y - h - 88 * s), fill=(150, 110, 60), width=int(6 * s))

def seagull(c, x, y, t, s=1.0):
    f = math.sin(t * 18) * 18 * s
    c.d.line([(x - 50 * s, y - f), (x - 18 * s, y - 6 * s), (x, y), (x + 18 * s, y - 6 * s), (x + 50 * s, y - f)], fill=(250, 250, 250), width=int(8 * s), joint="curve")
    c.d.ellipse((x - 10 * s, y - 6 * s, x + 14 * s, y + 8 * s), fill=(250, 250, 250))
    c.d.polygon([(x + 14 * s, y), (x + 26 * s, y + 3 * s), (x + 14 * s, y + 5 * s)], fill=(240, 170, 50))

def clock(c, x, y, r, minutes):
    d = c.d
    d.ellipse((x - r - 14, y - r - 14, x + r + 14, y + r + 14), fill=(212, 175, 55))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 236, 225))
    for i in range(12):
        a = i / 12 * 2 * math.pi
        d.line((x + math.sin(a) * r * .82, y - math.cos(a) * r * .82, x + math.sin(a) * r * .94, y - math.cos(a) * r * .94), fill=(30, 30, 30), width=8 if i % 3 == 0 else 4)
    ah = (minutes / 720) * 2 * math.pi; am = (minutes / 60) * 2 * math.pi
    d.line((x, y, x + math.sin(ah) * r * .5, y - math.cos(ah) * r * .5), fill=(20, 20, 20), width=14)
    d.line((x, y, x + math.sin(am) * r * .78, y - math.cos(am) * r * .78), fill=(20, 20, 20), width=9)
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(212, 175, 55))

def supercar(c, x, y, t, head_pose=1):
    """Black supercar with BB Boy's head poking out. (x, y) = ground under the car centre."""
    d = c.d; bob = math.sin(t * 30) * 2
    y = y + bob
    # convertible: BB Boy sits in it, the low body covers him from the chest down
    p = pose(head_pose); head = p.crop((0, 0, p.width, int(p.height * 0.62)))
    c.paste(head, x - 40, y - 215, h=230, anchor="center")
    d.polygon([(x - 330, y - 40), (x - 300, y - 100), (x - 140, y - 118), (x + 150, y - 118), (x + 260, y - 104),
               (x + 340, y - 88), (x + 350, y - 40)], fill=(14, 14, 16))
    d.polygon([(x + 90, y - 118), (x + 130, y - 190), (x + 142, y - 190), (x + 112, y - 118)], fill=(170, 190, 210, 150))
    d.line((x - 300, y - 98, x + 330, y - 90), fill=(200, 202, 208), width=4)
    d.polygon([(x + 300, y - 80), (x + 345, y - 78), (x + 345, y - 64), (x + 300, y - 66)], fill=(255, 236, 170))
    for wx in (x - 210, x + 210):
        d.ellipse((wx - 62, y - 100, wx + 62, y + 24), fill=(8, 8, 8))
        d.ellipse((wx - 38, y - 76, wx + 38, y), fill=(180, 182, 188))
        a = t * 25
        for k in range(5):
            aa = a + k * 2 * math.pi / 5
            d.line((wx, y - 38, wx + math.cos(aa) * 34, y - 38 + math.sin(aa) * 34), fill=(90, 92, 98), width=6)
        d.ellipse((wx - 10, y - 48, wx + 10, y - 28), fill=(212, 175, 55))

# ---------------------------------------------------------------- backgrounds
@functools.lru_cache(None)
def bg(name):
    f = BG[name]; im = f(); return im.convert("RGB")

def _apartment(warm=False, night=False):
    wall = ((92, 86, 80), (70, 66, 62)) if warm else ((128, 134, 142), (98, 104, 112))
    im = vgrad(W, H, *wall).convert("RGBA"); d = ImageDraw.Draw(im)
    d.rectangle((0, 560, W, H), fill=(74, 66, 60) if warm else (84, 86, 92))
    d.line((0, 560, W, 560), fill=(60, 60, 64), width=4)
    # window
    sky = vgrad(300, 220, (20, 24, 48), (60, 50, 90)) if night else (vgrad(300, 220, (255, 196, 120), (255, 150, 90)) if warm else vgrad(300, 220, (150, 180, 210), (210, 220, 230)))
    im.paste(sky, (820, 120))
    sd = ImageDraw.Draw(im)
    skyline(sd, 3, 340, (40, 40, 52) if not warm else (90, 60, 50), n=6, hmin=40, hmax=150, x0=820, x1=1110, win=0.3 if night or warm else 0.0)
    d.rectangle((808, 108, 1132, 352), outline=(230, 230, 228), width=12)
    d.line((970, 108, 970, 352), fill=(230, 230, 228), width=8)
    # bed (left)
    d.rounded_rectangle((60, 470, 520, 600), 18, fill=(70, 72, 78))
    d.rounded_rectangle((70, 430, 510, 520), 22, fill=(180, 184, 190))
    d.rounded_rectangle((80, 405, 200, 460), 20, fill=(235, 235, 232))
    d.rectangle((60, 380, 80, 600), fill=(60, 62, 68))
    # door (right)
    d.rectangle((1150, 200, 1280, 560), fill=(150, 120, 90) if warm else (170, 172, 176))
    d.ellipse((1165, 380, 1180, 395), fill=(212, 175, 55))
    # crack on wall + poster
    d.line((640, 90, 660, 140, 648, 170), fill=(90, 92, 98), width=3)
    d.rectangle((560, 180, 700, 330), fill=(40, 40, 44)); d.text((630, 255), "$", font=font(90), fill=(212, 175, 55), anchor="mm")
    if warm:
        im.alpha_composite(glow(700, (255, 200, 120), 90), (300, 60))
    return im

def _penthouse(table=False):
    im = vgrad(W, H, (18, 18, 22), (36, 36, 42)).convert("RGBA"); d = ImageDraw.Draw(im)
    sky = vgrad(1080, 400, (40, 60, 110), (250, 170, 110)); im.paste(sky, (100, 60))
    d2 = ImageDraw.Draw(im)
    skyline(d2, 11, 460, (26, 28, 40), lit=(255, 220, 150), hmin=90, hmax=330, x0=100, x1=1180, win=0.25)
    for x in range(100, 1181, 270):
        d.rectangle((x - 5, 60, x + 5, 460), fill=(212, 175, 55))
    d.rectangle((95, 55, 1185, 65), fill=(212, 175, 55)); d.rectangle((95, 455, 1185, 465), fill=(212, 175, 55))
    floor = vgrad(W, H - 465, (52, 52, 58), (14, 14, 16)); im.paste(floor, (0, 465))
    rnd = random.Random(5)
    for _ in range(14):
        x = rnd.uniform(0, W); d.line((x, 470, x + rnd.uniform(-200, 200), H), fill=(80, 80, 88), width=1)
    if table:
        d.rounded_rectangle((260, 560, 1020, 600), 8, fill=(12, 12, 14), outline=(212, 175, 55), width=3)
        d.rectangle((290, 600, 990, H), fill=(20, 20, 22))
    return im

def _closet():
    im = vgrad(W, H, (28, 28, 32), (10, 10, 12)).convert("RGBA"); c = Canvas(im)
    for row, y in enumerate(range(130, 600, 115)):
        c.d.rectangle((60, y + 40, W - 60, y + 50), fill=(212, 175, 55))
        for x in range(110, W - 80, 110):
            sneaker_icon(c, x, y + 10, 90)
    c.img.alpha_composite(glow(900, (255, 220, 150), 70), (190, -100))
    return c.img

def _boutique():
    im = vgrad(W, H, (214, 216, 222), (160, 164, 172)).convert("RGBA"); c = Canvas(im)
    c.d.rectangle((0, 560, W, H), fill=(120, 124, 132)); c.d.line((0, 560, W, 560), fill=(240, 240, 244), width=4)
    for y in (180, 300, 420):
        c.d.rectangle((40, y + 45, W - 40, y + 55), fill=(240, 242, 246), outline=(150, 152, 160))
        for x in range(90, W - 60, 120):
            sneaker_icon(c, x, y + 18, 90)
    c.d.rectangle((520, 40, 760, 110), fill=(18, 18, 20)); c.d.text((640, 75), "SNEAKER PALACE", font=font(26), fill=(212, 175, 55), anchor="mm")
    for x in (220, 640, 1060):
        c.img.alpha_composite(glow(360, (255, 255, 255), 90), (x - 180, -120))
    return c.img

def _street():
    im = vgrad(W, H, (70, 50, 110), (255, 150, 90)).convert("RGBA"); d = ImageDraw.Draw(im)
    im.alpha_composite(glow(420, (255, 230, 150), 200), (430, 230))
    d.ellipse((560, 360, 720, 520), fill=(255, 210, 120))
    skyline(d, 21, 560, (40, 30, 50), lit=(255, 200, 120), hmin=120, hmax=380, win=0.2)
    d.rectangle((0, 560, W, H), fill=(44, 40, 48)); d.line((0, 562, W, 562), fill=(212, 175, 55), width=3)
    for x in range(0, W, 140): d.rectangle((x, 640, x + 70, 648), fill=(220, 220, 220))
    # noodle cart far right
    d.rectangle((960, 420, 1180, 560), fill=(150, 40, 36)); d.rectangle((940, 380, 1200, 420), fill=(250, 240, 230))
    for i in range(7): d.rectangle((940 + i * 37, 380, 958 + i * 37, 420), fill=(200, 40, 40))
    d.text((1070, 490), "NOODLES", font=font(30), fill=(255, 230, 160), anchor="mm")
    for wx in (990, 1150): d.ellipse((wx - 22, 540, wx + 22, 584), fill=(20, 20, 20))
    im.alpha_composite(glow(160, (255, 190, 90), 220), (1050, 330))
    return im

def _coast():
    im = vgrad(W, H, (110, 160, 220), (250, 210, 160)).convert("RGBA"); d = ImageDraw.Draw(im)
    d.rectangle((0, 380, W, 470), fill=(40, 110, 170))
    for i in range(30):
        x = (i * 97) % W; d.line((x, 400 + (i * 13) % 60, x + 40, 400 + (i * 13) % 60), fill=(150, 200, 240), width=2)
    d.polygon([(0, 380), (180, 250), (330, 380)], fill=(90, 80, 70)); d.polygon([(900, 380), (1100, 230), (1280, 300), (1280, 380)], fill=(100, 88, 76))
    d.rectangle((0, 470, W, H), fill=(52, 52, 58)); d.rectangle((0, 470, W, 480), fill=(200, 200, 205))
    return im

def _yacht():
    im = vgrad(W, H, (250, 180, 110), (255, 220, 160)).convert("RGBA"); d = ImageDraw.Draw(im)
    im.alpha_composite(glow(500, (255, 240, 190), 230), (900, 80)); d.ellipse((1060, 240, 1180, 360), fill=(255, 236, 180))
    d.rectangle((0, 420, W, H), fill=(40, 90, 140))
    for i in range(40):
        x = (i * 131) % W; y = 430 + (i * 29) % 100; d.line((x, y, x + 60, y), fill=(255, 200, 140), width=3)
    d.polygon([(0, 560), (W, 520), (W, H), (0, H)], fill=(230, 232, 236))
    d.polygon([(0, 560), (W, 520), (W, 540), (0, 580)], fill=(212, 175, 55))
    d.line((80, 470, 1200, 440), fill=(200, 202, 208), width=6)
    for x in range(120, 1200, 120): d.line((x, 470 - x * 0.027, x, 548 - x * 0.03), fill=(200, 202, 208), width=4)
    return im

def _jet():
    im = vgrad(W, H, (236, 230, 218), (200, 192, 180)).convert("RGBA"); d = ImageDraw.Draw(im)
    for x in (180, 520, 860, 1200):
        d.rounded_rectangle((x - 70, 140, x + 70, 330), 70, fill=(150, 190, 235), outline=(180, 170, 155), width=12)
    d.rectangle((0, 520, W, H), fill=(120, 96, 70))
    d.line((0, 110, W, 110), fill=(212, 175, 55), width=4)
    return im

def _party():
    im = vgrad(W, H, (8, 8, 20), (40, 20, 60)).convert("RGBA"); c = Canvas(im)
    stars_sky(c, 4, n=40, ymax=300)
    skyline(c.d, 8, 500, (20, 18, 34), lit=(255, 210, 120), hmin=100, hmax=340, win=0.3)
    c.d.rectangle((0, 500, W, H), fill=(26, 26, 30)); c.d.line((0, 500, W, 500), fill=(212, 175, 55), width=4)
    return c.img

def _roof():
    im = vgrad(W, H, (6, 8, 24), (30, 26, 60)).convert("RGBA"); c = Canvas(im)
    stars_sky(c, 9, n=90, ymax=420)
    skyline(c.d, 13, 720, (14, 14, 26), lit=(255, 214, 140), hmin=120, hmax=420, win=0.35)
    c.d.rectangle((0, 600, W, H), fill=(18, 18, 22)); c.d.line((0, 600, W, 600), fill=(90, 90, 96), width=4)
    return c.img

def _vault():
    im = radial(W, H, W / 2, H / 2, 900, (90, 70, 30), (10, 8, 6)).convert("RGBA"); d = ImageDraw.Draw(im)
    for y in (150, 260, 370):
        for x in range(60, W - 40, 150):
            if 380 < x < 880: continue
            d.polygon([(x, y), (x + 110, y), (x + 95, y - 34), (x + 15, y - 34)], fill=(212, 170, 60), outline=(150, 110, 30))
    d.rectangle((0, 560, W, H), fill=(40, 32, 18))
    return im

def _vault_door():
    im = _vault(); d = ImageDraw.Draw(im)
    d.ellipse((380, 40, 900, 560), fill=(150, 152, 158), outline=(90, 92, 98), width=14)
    d.ellipse((460, 120, 820, 480), outline=(110, 112, 118), width=10)
    for k in range(8):
        a = k * math.pi / 4
        d.line((640, 300, 640 + math.cos(a) * 140, 300 + math.sin(a) * 140), fill=(212, 175, 55), width=12)
    d.ellipse((610, 270, 670, 330), fill=(212, 175, 55))
    return im

def _clocktower():
    im = vgrad(W, H, (8, 8, 30), (40, 30, 70)).convert("RGBA"); c = Canvas(im)
    stars_sky(c, 2, n=80, ymax=H)
    c.d.rectangle((460, 0, 820, H), fill=(30, 28, 40))
    return c.img

def _black(): return Image.new("RGBA", (W, H), (0, 0, 0, 255))
def _white(): return Image.new("RGBA", (W, H), (255, 255, 255, 255))

BG = {
    "apt": _apartment, "apt_night": lambda: _apartment(night=True), "apt_warm": lambda: _apartment(warm=True, night=True),
    "penthouse": _penthouse, "dining": lambda: _penthouse(table=True), "closet": _closet, "boutique": _boutique,
    "street": _street, "coast": _coast, "yacht": _yacht, "jet": _jet, "party": _party, "roof": _roof,
    "vault": _vault, "vault_door": _vault_door, "clock": _clocktower, "black": _black, "white": _white,
}

# ---------------------------------------------------------------- finishing
def camera(img, z, cx, cy):
    if abs(z - 1) < 1e-3: return img
    w, h = W / z, H / z
    x0 = clamp(cx - w / 2, 0, W - w); y0 = clamp(cy - h / 2, 0, H - h)
    return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))

@functools.lru_cache(None)
def corner_logo():
    lg = logo("white"); w = 170; lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    pad = 12
    plate = Image.new("RGBA", (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(plate).rounded_rectangle((0, 0, plate.width - 1, plate.height - 1), 14, fill=(0, 0, 0, 120))
    plate.alpha_composite(lg, (pad, pad))
    return plate

def subtitle(img, s, a=1.0):
    if not s or a <= 0: return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.text((W / 2, H - 62), s, font=font(44), fill=(255, 255, 255, int(255 * a)), anchor="mm",
           stroke_width=5, stroke_fill=(0, 0, 0, int(230 * a)))
    img.alpha_composite(layer)
