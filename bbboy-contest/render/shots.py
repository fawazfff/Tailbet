"""The film: 'BB Boy: Rich for a Day'. Each shot = background + draw function + camera + subtitle + sound cues.
draw(c, t, T): c is a lib.Canvas, t seconds into the shot, T the shot length."""
import math
from lib import *

SHOTS = []
def shot(dur, bgname, mood, cam=None, sub=None, sfx=()):
    """sub = (text, t0, t1). cam(t, T) -> (zoom, cx, cy). sfx = [(t, name), ...]"""
    def deco(fn):
        SHOTS.append(dict(dur=dur, bg=bgname, fn=fn, mood=mood, cam=cam, sub=sub, sfx=list(sfx), name=fn.__name__))
        return fn
    return deco

def push(z0, z1, cx=W / 2, cy=H / 2, cx1=None, cy1=None):
    return lambda t, T: (lerp(z0, z1, smooth(t / T)), lerp(cx, cx1 if cx1 is not None else cx, smooth(t / T)),
                         lerp(cy, cy1 if cy1 is not None else cy, smooth(t / T)))

def idle(t, k=1.3): return 1 + 0.012 * math.sin(t * k * 2 * math.pi)

# ============================== 1. WAKE UP (sleepy, grey) ==============================
@shot(4, "apt_night", "sleepy", cam=push(1.0, 1.12, 420, 470), sfx=[(0.3, "alarm"), (1.3, "alarm"), (2.3, "alarm")])
def s01_alarm(c, t, T):
    c.char(1, 175, 445, h=250, rot=90, shadow=False)            # lying on the bed
    d = c.d; shake = math.sin(t * 60) * 4 if t < 3.2 else 0
    d.rounded_rectangle((560 + shake, 470, 660 + shake, 540), 14, fill=(30, 30, 34))
    d.text((610 + shake, 505), "07:00", font=font(30), fill=(255, 80, 70) if int(t * 4) % 2 else (120, 40, 40), anchor="mm")
    d.rectangle((540, 540, 690, 600), fill=(60, 62, 68))
    if t < 3.2:
        for i in range(3):
            a = (t * 3 + i / 3) % 1
            d.arc((610 - 40 - a * 60, 505 - 40 - a * 60, 610 + 40 + a * 60, 505 + 40 + a * 60), 300, 360, fill=(255, 255, 255, int(200 * (1 - a))), width=4)

@shot(4, "apt", "sleepy", sfx=[(0.8, "swish"), (2.1, "tick")])
def s02_envelope(c, t, T):
    k = 1 if t < 2.0 else 4
    c.char(k, 640, sq=idle(t))
    x = kf(t, [(0.6, 1300), (1.5, 900)], ease_out)
    c.d.polygon([(x - 70, 620), (x + 70, 620), (x + 70, 666), (x - 70, 666)], fill=(240, 238, 230))
    c.d.polygon([(x - 70, 620), (x, 648), (x + 70, 620)], fill=(212, 175, 55))

@shot(5, "apt", "sleepy", cam=push(1.25, 1.4, 640, 430), sub=("Rich for a day. Sure.", 2.0, 4.6), sfx=[(0.4, "sparkle")])
def s03_card(c, t, T):
    c.char(2, 640, sq=idle(t))
    lift = kf(t, [(0, 80), (0.6, 0)], ease_out)
    c.d.rounded_rectangle((520, 470 + lift, 760, 600 + lift), 16, fill=(205, 208, 214), outline=(212, 175, 55), width=5)
    c.d.text((640, 515 + lift), "RICH", font=font(34), fill=(20, 20, 22), anchor="mm")
    c.d.text((640, 558 + lift), "FOR A DAY", font=font(26), fill=(150, 110, 30), anchor="mm")
    sparkles(c, t, 3, n=6, box=(520, 460, 760, 610))

@shot(4, "apt", "sleepy", cam=push(1.15, 1.2, 640, 420), sfx=[(0.9, "pop"), (1.0, "gasp"), (1.4, "ding"), (1.6, "sparkle")])
def s04_wallet(c, t, T):
    shocked = t > 1.0
    jump = -math.sin(clamp((t - 1.0) / 0.35) * math.pi) * 40 if 1.0 < t < 1.35 else 0
    c.char(5 if shocked else 2, 640, GROUND + jump, sq=(1.08 if 1.0 < t < 1.2 else idle(t)))
    s = back_out((t - 0.9) / 0.5) if t > 0.9 else 0
    if s > 0:
        c.paste(prop("wallet"), 900, 420, w=260 * s, rot=math.sin(t * 3) * 4)
        sparkles(c, t, 7, n=10, box=(780, 300, 1020, 540), size=18)

@shot(4, "apt", "sleepy", sfx=[(0.5, "flip"), (2.6, "whoosh"), (3.2, "boom")])
def s05_flip(c, t, T):
    c.char(1 if t < 1.6 else 3, 640, sq=idle(t))
    tt = t - 0.5
    if tt > 0:
        y = 470 - (560 * tt - 0.5 * 700 * tt * tt) if tt < 1.6 else 470 - (560 * 1.6 - 0.5 * 700 * 2.56)
        c.coin(760, max(80, y), 34, spin=tt * 14)
    c.flash = clamp((t - 2.6) / 0.6)

# ============================== 2. PENTHOUSE (luxe) ==============================
@shot(5, "penthouse", "luxe", cam=push(1.25, 1.0, 640, 500), sfx=[(0.0, "shimmer")])
def s06_penthouse(c, t, T):
    c.flash = 1 - clamp(t / 0.7)
    c.char(3 if t < 2.5 else 2, 640, 640, h=230, sq=idle(t))
    sparkles(c, t, 11, n=12, box=(100, 60, 1180, 460))

@shot(5, "dining", "luxe", sub=("I wanted noodles.", 3.0, 4.8), sfx=[(1.4, "lift"), (1.6, "choir"), (1.7, "sparkle")])
def s07_breakfast(c, t, T):
    c.char(1 if t < 2.0 else 6, 470, 640, h=300, sq=idle(t))
    c.d.rounded_rectangle((260, 560, 1020, 600), 8, fill=(12, 12, 14), outline=(212, 175, 55), width=3)
    c.d.rectangle((290, 600, 990, H), fill=(20, 20, 22))
    c.d.ellipse((640, 538, 860, 572), fill=(235, 236, 240))
    for i, (dx, dy) in enumerate([(-50, 0), (0, -6), (50, 0), (-25, -16), (25, -16), (0, -28)]):
        c.coin(750 + dx, 540 + dy, 22, spin=0.2 + i)
    lift = kf(t, [(1.2, 0), (1.8, 160)], back_out)
    c.d.chord((650, 440 - lift, 850, 580 - lift), 180, 360, fill=(205, 208, 214), outline=(140, 142, 148), width=3)
    c.d.ellipse((738, 430 - lift, 762, 450 - lift), fill=(212, 175, 55))
    robot(c, 1060, 640, arm_up=clamp((t - 1.1) / 0.6))
    if t > 1.6: sparkles(c, t, 2, n=10, box=(640, 470, 860, 560))

@shot(4, "dining", "luxe", cam=push(1.5, 1.6, 600, 470), sfx=[(1.0, "tap"), (1.6, "tap"), (2.6, "sigh")])
def s08_poke(c, t, T):
    c.char(6 if t < 2.4 else 1, 520, 640, h=300, sq=idle(t))
    c.d.rounded_rectangle((260, 560, 1020, 600), 8, fill=(12, 12, 14), outline=(212, 175, 55), width=3)
    c.d.rectangle((290, 600, 990, H), fill=(20, 20, 22))
    wob = math.sin(t * 20) * 8 * max(0, 1 - abs(t - 1.4)) if t > 1.0 else 0
    c.coin(660, 540, 26, spin=0.3, rot=wob)
    c.paste(pose(1).crop((290, 280, 352, 340)), 620 - 12 * math.sin(clamp((t - 0.8) / 0.4) * math.pi), 535, w=56)

@shot(4, "penthouse", "luxe", cam=push(1.0, 1.18, 640, 420))
def s09_window(c, t, T):
    c.overlay((0, 0, 0), 0.25)
    c.char(1, 640, 600, h=320, sq=idle(t))
    sparkles(c, t, 21, n=10, box=(100, 60, 1180, 460))

@shot(4, "penthouse", "luxe", sfx=[(1.4, "click"), (1.7, "rumble")])
def s10_remote(c, t, T):
    open_ = clamp((t - 1.6) / 1.6)
    c.d.rectangle((900, 60, 1180, 465), fill=(14, 14, 16))
    if open_ > 0:
        c.img.alpha_composite(glow(420, (255, 220, 150), int(180 * open_)), (830, 60))
        for y in (150, 260, 370):
            for x in (960, 1060, 1150):
                if open_ > 0.3: sneaker_icon(c, x, y, 70)
    c.d.rectangle((900 + 280 * open_, 60, 1180, 465), fill=(40, 40, 46), outline=(212, 175, 55), width=4)
    c.char(4 if t > 1.2 else 1, 560, 640, h=300, sq=idle(t))
    robot(c, 300, 640, arm_up=0.5)
    c.d.rounded_rectangle((180, 380, 230, 410), 8, fill=(212, 175, 55))

@shot(4, "closet", "luxe", cam=push(1.0, 1.1), sfx=[(0.1, "choir"), (0.2, "gasp")])
def s11_closet(c, t, T):
    sparkles(c, t, 5, n=18)
    c.char(5 if t < 1.6 else 1, 640, 690, h=360, sq=(1.06 if t < 0.3 else idle(t)))

# ============================== 3. SHOPPING ==============================
@shot(4, "boutique", "luxe", sfx=[(0.2, "shopbell"), (0.6, "step"), (1.0, "step"), (1.4, "step"), (1.8, "step"), (2.2, "step")])
def s12_boutique(c, t, T):
    x = kf(t, [(0, -150), (2.6, 640)], lambda u: u)
    walking = t < 2.6
    hop = -abs(math.sin(t * math.pi * 2.5)) * 14 if walking else 0
    c.char(3 if walking else 2, x, 650 + hop, h=300, rot=math.sin(t * math.pi * 2.5) * 4 if walking else 0)

@shot(4, "boutique", "luxe", sub=("All of them.", 0.5, 2.0), sfx=[(1.8, "stamp"), (2.2, "stamp"), (2.6, "stamp"), (3.0, "kaching")])
def s13_buyall(c, t, T):
    c.char(4, 400, 650, h=320, sq=idle(t))
    c.d.rounded_rectangle((700, 470, 1100, 600), 10, fill=(18, 18, 20), outline=(212, 175, 55), width=4)
    c.d.text((900, 535), "$ 9,999,999", font=font(44), fill=(212, 175, 55), anchor="mm")
    for i, (sx, sy) in enumerate([(220, 230), (640, 350), (1060, 230)]):
        a = clamp((t - 1.8 - i * 0.4) / 0.12)
        if a > 0:
            sc = lerp(1.8, 1.0, a)
            c.text("SOLD OUT", sx, sy, int(52 * sc), fill=(212, 175, 55), stroke=4, stroke_fill=(20, 20, 20))

@shot(4, "boutique", "luxe", cam=push(1.5, 1.0, 640, 260), sub=("Same ones.", 2.2, 3.8), sfx=[(2.0, "sigh")])
def s14_boxes(c, t, T):
    rows = [(9, 600), (8, 540), (7, 480), (6, 420), (5, 360), (4, 300)]
    for n, y in rows:
        w = 86; x0 = 640 - n * w / 2
        for i in range(n): shoebox(c.d, x0 + i * w + 3, y, w - 6, 56)
    c.char(1 if t < 2 else 6, 640, 305, h=230, sq=idle(t))
    sneaker_icon(c, 520, 280, 80)

@shot(4, "street", "luxe", sfx=[(0.3, "boing"), (0.8, "boing"), (1.3, "boing"), (1.8, "boing"), (2.3, "boing")])
def s15_exit(c, t, T):
    x = kf(t, [(0, 200), (4, 760)], lambda u: u)
    for i in range(7):
        bx = x - 160 - i * 100; hop = -abs(math.sin((t * 2.5 - i * 0.3) * math.pi)) * 40
        shoebox(c.d, bx - 40, 590 + hop, 80, 50)
        c.d.line((bx - 20, 640 + hop, bx - 25, 660), fill=(20, 20, 20), width=5)
        c.d.line((bx + 20, 640 + hop, bx + 25, 660), fill=(20, 20, 20), width=5)
    hop = -abs(math.sin(t * math.pi * 2.5)) * 12
    c.char(6, x, 662 + hop, h=280, rot=math.sin(t * math.pi * 2.5) * 4)

@shot(5, "street", "quiet", cam=push(1.0, 1.08, 760, 450), sfx=[(1.0, "sizzle")])
def s16_noodlecart(c, t, T):
    steam(c, t, 1070, 380, n=3, h=140, alpha=150)
    c.char(3 if t < 3.0 else 2, 520, 662, h=300, sq=idle(t))
    if t > 3.0:
        c.paste(prop("wallet"), 640, 520, w=110)

@shot(4, "street", "quiet", cam=push(1.45, 1.55, 760, 420), sfx=[(0.3, "buzz"), (1.3, "buzz"), (2.6, "sigh")])
def s17_timer(c, t, T):
    c.char(6, 580, 662, h=300, sq=idle(t))
    sh = math.sin(t * 70) * 4 if (0.3 < t < 0.8 or 1.3 < t < 1.8) else 0
    c.paste(prop("wallet"), 860 + sh, 470, w=200)
    secs = int(5 * 3600 + 59 * 60 + 59 - t * 1800)
    c.d.rounded_rectangle((740, 300, 980, 360), 14, fill=(10, 10, 12), outline=(212, 175, 55), width=3)
    c.d.text((860, 330), f"{secs // 3600:02d}:{secs % 3600 // 60:02d}:{secs % 60:02d}", font=font(40), fill=(255, 220, 120), anchor="mm")

# ============================== 4. CARS, YACHT, JET ==============================
@shot(4, "coast", "drive", sfx=[(0.0, "engine")])
def s18_car(c, t, T):
    for i in range(6):
        x = W - ((t * 900 + i * 260) % (W + 200))
        c.d.rectangle((x, 560, x + 90, 570), fill=(230, 230, 230))
    supercar(c, 620, 660, t, head_pose=1)
    speedlines(c, t, 4, n=18, alpha=90)

@shot(4, "coast", "drive", cam=push(1.7, 1.75, 600, 470), sfx=[(0.0, "engine")])
def s19_car_eyes(c, t, T):
    k = 2 if t < 1.3 else (3 if t < 2.6 else 4)
    supercar(c, 620, 660, t, head_pose=k)
    speedlines(c, t, 9, n=14, alpha=90)

@shot(4, "yacht", "drive", sfx=[(0.8, "gull"), (1.6, "ding"), (1.7, "gasp")])
def s20_yacht(c, t, T):
    grabbed = t > 1.6
    c.char(5 if grabbed else 1, 560, 600, h=300, sq=idle(t))
    if not grabbed: c.coin(670, 480, 24, spin=t * 2)
    gx = kf(t, [(0.6, 1400), (1.6, 680), (4, -100)], lambda u: u); gy = kf(t, [(0.6, 140), (1.6, 470), (4, 120)], smooth)
    seagull(c, gx, gy, t, s=1.4)
    if grabbed: c.coin(gx, gy + 30, 18, spin=t * 8)

@shot(4, "yacht", "drive", cam=push(1.0, 1.15, 820, 330), sub=("Take it.", 2.0, 3.6), sfx=[(1.8, "shrug")])
def s21_shrug(c, t, T):
    shrug = math.sin(clamp((t - 1.8) / 0.5) * math.pi) * 0.06
    c.char(3, 560, 600, h=300, sq=1 + shrug)
    gx = kf(t, [(0, 900), (4, 1120)], lambda u: u); gy = kf(t, [(0, 260), (4, 300)], lambda u: u)
    seagull(c, gx, gy, t, s=0.7); c.coin(gx, gy + 16, 9, spin=t * 8)

@shot(4, "jet", "quiet", sfx=[(0.0, "cabin"), (1.0, "fizz")])
def s22_jet(c, t, T):
    for x in (180, 520, 860, 1200):
        for k in range(3):
            cx = x - 60 + ((t * 80 + k * 50) % 140)
            c.d.ellipse((cx - 30, 230 + k * 20, cx + 30, 260 + k * 20), fill=(255, 255, 255, 200))
    c.char(1, 520, 640, h=280, sq=idle(t))
    c.d.rounded_rectangle((330, 545, 710, H), 40, fill=(240, 232, 218), outline=(212, 175, 55), width=4)
    c.d.polygon([(790, 470), (830, 470), (815, 520)], fill=(255, 240, 200, 200)); c.d.line((812, 520, 812, 560), fill=(230, 230, 230), width=4)
    for k in range(4):
        by = 510 - ((t * 60 + k * 15) % 40); c.d.ellipse((806 + k % 2 * 6, by, 812 + k % 2 * 6, by + 6), fill=(255, 255, 255))

@shot(4, "jet", "quiet", cam=push(1.3, 1.3, 520, 470, 900, 470))
def s23_empty_seat(c, t, T):
    c.char(2, 520, 640, h=280, sq=idle(t))
    c.d.rounded_rectangle((330, 545, 710, H), 40, fill=(240, 232, 218), outline=(212, 175, 55), width=4)
    c.d.rounded_rectangle((760, 470, 1140, H), 40, fill=(240, 232, 218), outline=(212, 175, 55), width=4)

# ============================== 5. PARTY ==============================
def _crowd(c, t, base=720, n=16, seed=3):
    import random
    rnd = random.Random(seed)
    for i in range(n):
        x = i * W / (n - 1) + rnd.uniform(-20, 20); s = rnd.uniform(0.8, 1.2)
        hop = -abs(math.sin(t * 5 + i)) * 20
        c.d.ellipse((x - 40 * s, base - 170 * s + hop, x + 40 * s, base - 90 * s + hop), fill=(8, 8, 14))
        c.d.rounded_rectangle((x - 60 * s, base - 100 * s + hop, x + 60 * s, base + 40), 30, fill=(8, 8, 14))
        arm = math.sin(t * 6 + i) * 30
        c.d.line((x - 50 * s, base - 80 * s + hop, x - 80 * s, base - 190 * s + hop + arm), fill=(8, 8, 14), width=14)

def _beams(c, t):
    for i, x in enumerate((150, 640, 1130)):
        a = math.sin(t * 1.3 + i * 2) * 0.5
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        tx = x + math.sin(a) * 900
        d.polygon([(x, H), (tx - 120, -50), (tx + 120, -50)], fill=(255, 230, 170, 50))
        c.img.alpha_composite(layer)

@shot(4, "party", "party", sfx=[(0.0, "cheer"), (0.1, "airhorn")])
def s24_party(c, t, T):
    _beams(c, t)
    c.char(1, 640, 640, h=380, sq=idle(t))
    _crowd(c, t)
    if int(t * 4) % 2 == 0: c.text("BB BOY!", 640, 120, 96, fill=(212, 175, 55), stroke=6, stroke_fill=(20, 20, 20))
    confetti(c, t, 1)

@shot(4, "party", "party", sfx=[(0.2, "cheer")])
def s25_crowdsurf(c, t, T):
    _beams(c, t)
    y = 520 - abs(math.sin(t * math.pi * 1.5)) * 120
    c.char(6, lerp(380, 900, t / T), y, h=240, rot=math.sin(t * 4) * 10, shadow=False)
    _crowd(c, t, seed=7)
    confetti(c, t, 2)

@shot(5, "roof", "quiet", cam=push(1.0, 1.1, 640, 520))
def s26_roof_alone(c, t, T):
    c.img.alpha_composite(glow(500, (255, 220, 160), 60), (-150, 300))
    c.char(1, 640, 602, h=200, sq=idle(t))
    sparkles(c, t, 6, n=10, box=(0, 0, W, 400), color=(255, 255, 255), size=8)

@shot(4, "roof", "quiet", cam=push(1.4, 1.7, 640, 480))
def s27_city(c, t, T):
    c.char(2, 640, 602, h=200, sq=idle(t))
    sparkles(c, t, 8, n=14, box=(0, 300, W, 720), color=(255, 220, 150), size=7)

# ============================== 6. VAULT ==============================
@shot(4, "vault_door", "vault", sub=("Okay. That's a lot.", 2.2, 3.9), sfx=[(0.3, "rumble"), (1.0, "choir"), (1.2, "gasp")])
def s28_vault(c, t, T):
    o = clamp((t - 0.3) / 1.0)
    if o > 0:
        c.img.alpha_composite(glow(700, (255, 210, 110), int(230 * o)), (290, -50))
        for i in range(30):
            c.coin(470 + (i * 47) % 340, 470 - (i * 31) % 180, 26, spin=i)
    c.d.ellipse((380 + 520 * smooth(o), 40, 900 + 520 * smooth(o), 560), fill=(150, 152, 158), outline=(90, 92, 98), width=14)
    c.char(5 if t > 1.1 else 1, 640, 680, h=260, sq=(1.07 if 1.1 < t < 1.3 else idle(t)))
    if o > 0.5: sparkles(c, t, 9, n=16, box=(400, 60, 880, 520), size=18)

def _coin_pile(c, top, seed=1):
    import random
    rnd = random.Random(seed)
    for i in range(150):
        x = rnd.uniform(-40, W + 40); y = rnd.uniform(top, H + 40) + abs(x - W / 2) * 0.12
        c.coin(x, y, rnd.uniform(22, 34), spin=rnd.uniform(0, 3), silver=(i % 5 == 0))

@shot(4, "vault", "vault", sfx=[(0.6, "whoosh"), (1.4, "coins"), (1.5, "splash")])
def s29_dive(c, t, T):
    jt = clamp((t - 0.4) / 1.0)
    if t < 1.4:
        x = lerp(300, 640, jt); y = 560 - math.sin(jt * math.pi) * 300 + jt * 120
        c.char(5 if t > 0.5 else 1, x, y, h=240, rot=jt * 160, shadow=False)
    _coin_pile(c, 520)
    coin_burst(c, t, 640, 600, seed=4, n=40, t0=1.4)

@shot(4, "vault", "vault", cam=push(1.0, 1.15, 640, 420), sfx=[(0.5, "sparkle"), (2.0, "sparkle")])
def s30_float(c, t, T):
    c.char(6, 640, 640 + math.sin(t * 2) * 8, h=280, shadow=False)
    _coin_pile(c, 480, seed=2)
    sparkles(c, t, 4, n=20, size=18)

@shot(4, "vault", "vault", cam=push(1.2, 1.4, 640, 470), sfx=[(1.0, "coins")])
def s31_sink(c, t, T):
    sink = smooth(t / T) * 250
    c.char(1, 640, 640 + sink, h=280, shadow=False)
    _coin_pile(c, 480, seed=2)

# ============================== 7. MIDNIGHT ==============================
@shot(4, "clock", "silence", cam=push(1.0, 1.15, 640, 330), sfx=[(0.2, "tick"), (0.7, "tick"), (1.2, "tick"), (1.7, "tick"), (2.2, "bell"), (3.0, "bell")])
def s32_midnight(c, t, T):
    m = kf(t, [(0, 715), (2.2, 720)], lambda u: u)
    clock(c, 640, 300, 200, m)
    c.d.rounded_rectangle((500, 560, 780, 640), 16, fill=(10, 10, 12), outline=(212, 175, 55), width=3)
    secs = max(0, int(5 - t * 2.3))
    col = (255, 80, 70) if secs == 0 and int(t * 4) % 2 else (255, 220, 120)
    c.d.text((640, 600), f"00:00:{secs:02d}", font=font(46), fill=col, anchor="mm")

@shot(4, "vault", "silence", sfx=[(0.8, "poof"), (1.0, "gasp"), (2.2, "powerdown")])
def s33_dust(c, t, T):
    import random
    c.overlay((0, 0, 0), clamp((t - 1.6) / 1.5) * 0.75)
    c.char(5 if t > 0.9 else 6, 520, 640, h=300, sq=idle(t))
    if t < 0.8: c.coin(760, 420, 40, spin=t * 3)
    else:
        rnd = random.Random(3); tt = t - 0.8
        for i in range(70):
            px = 760 + rnd.uniform(-40, 40) + rnd.uniform(-1, 1) * 160 * tt; py = 420 + rnd.uniform(-40, 40) + 120 * tt * tt * rnd.uniform(0.5, 1.5)
            a = int(255 * max(0, 1 - tt / 2)); r = rnd.uniform(2, 5)
            c.d.ellipse((px - r, py - r, px + r, py + r), fill=(230, 190, 90, a))

@shot(3, "apt_night", "silence", sfx=[(0.0, "whoosh"), (0.9, "thud")])
def s34_back(c, t, T):
    c.flash = 1 - clamp(t / 0.5)
    y = kf(t, [(0, -200), (0.9, 445)], ease_in)
    sq = 0.8 if 0.9 < t < 1.1 else (1.1 if 1.1 < t < 1.3 else 1)
    c.char(5 if t < 1.6 else 1, 175, y, h=250, rot=90, shadow=False, sq=sq)

# ============================== 8. TWIST (warm) ==============================
def _table(c):
    c.d.rounded_rectangle((420, 560, 980, 600), 10, fill=(120, 90, 60))
    c.d.rectangle((450, 600, 470, H), fill=(90, 66, 44)); c.d.rectangle((930, 600, 950, H), fill=(90, 66, 44))

@shot(5, "apt_warm", "warm", cam=push(1.0, 1.08, 640, 480), sfx=[(0.5, "steam")])
def s35_noodles(c, t, T):
    c.char(1, 600, 640, h=300, sq=idle(t))
    _table(c)
    noodle_cup(c, 780, 562); steam(c, t, 780, 440)

@shot(5, "apt_warm", "warm", cam=push(1.2, 1.3, 680, 470), sfx=[(0.6, "ding"), (0.7, "sparkle"), (2.8, "clink")])
def s36_coaster(c, t, T):
    c.char(3 if t < 2.0 else 2, 600, 640, h=300, sq=idle(t))
    _table(c)
    # the last coin pops out of his glove, then slides under the cup
    if t < 2.2:
        y = kf(t, [(0.5, 520), (1.0, 380), (2.2, 400)], ease_out)
        c.coin(700, y, 26, spin=t * 4); sparkles(c, t, 1, n=5, box=(650, y - 60, 750, y + 60), size=14)
    else:
        x = kf(t, [(2.2, 700), (2.8, 780)]); y = kf(t, [(2.2, 400), (2.8, 566)])
        c.d.ellipse((x - 70, y - 8, x + 70, y + 12), fill=(214, 168, 58)) if t > 2.8 else c.coin(x, y, 26, spin=t)
    up = kf(t, [(2.3, 0), (2.6, 26), (2.9, 0)]) if 2.3 < t < 2.9 else 0
    noodle_cup(c, 780, 562 - up); steam(c, t, 780, 440 - up)

@shot(5, "apt_warm", "warm", cam=push(1.35, 1.45, 640, 440), sub=("Best day ever.", 2.4, 4.6), sfx=[(0.5, "slurp"), (1.3, "slurp"), (2.0, "aww")])
def s37_smile(c, t, T):
    c.char("happy" if t > 1.9 else 6, 600, 640, h=300, sq=idle(t))
    _table(c)
    c.d.ellipse((710, 556, 850, 576), fill=(214, 168, 58))
    noodle_cup(c, 780, 562); steam(c, t, 780, 440)
    if t > 1.9: sparkles(c, t, 12, n=8, box=(430, 250, 780, 480), size=16)

@shot(5, "apt_warm", "warm", cam=push(1.5, 1.95, 600, 420), sfx=[(0.5, "sparkle")])
def s38_pushin(c, t, T):
    c.char("happy", 600, 640, h=300, sq=idle(t, 0.8))
    _table(c)
    c.d.ellipse((710, 556, 850, 576), fill=(214, 168, 58))
    noodle_cup(c, 780, 562); steam(c, t, 780, 440)
    c.img.alpha_composite(glow(900, (255, 200, 120), int(60 * smooth(t / T))), (150, -100))

# ============================== 9. END CARD ==============================
@shot(7, "black", "end", sfx=[(0.4, "sparkle"), (3.6, "ding")])
def s39_end(c, t, T):
    a = clamp(t / 0.8)
    wave = math.sin(t * 6) * 8 if t < 3 else 0
    c.char("happy", 640, 470, h=260, rot=wave, alpha=a, shadow=False)
    c.text("Rich is whatever makes you smile.", 640, 540, 46, alpha=clamp((t - 0.8) / 0.8))
    lg = logo("white")
    la = clamp((t - 2.4) / 0.8)
    if la > 0: c.paste(lg, 640, 620, w=230, alpha=la)
    c.text("#BiFu  #BiFuAICreativeVideoContest  #BBBoyLuxeLife", 640, 690, 22, fill=(200, 200, 200), alpha=clamp((t - 3.2) / 0.8), display=False)
    sparkles(c, t, 31, n=12, box=(300, 100, 980, 420), size=16)
    c.fade = clamp((t - 6.3) / 0.7)
