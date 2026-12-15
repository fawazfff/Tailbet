"""Cut The Jar: shot frames (+ end card) -> grade, rain / snow, vignette, BiFu logo -> subtitles -> soundtrack -> mp4.
Usage: python3 assemble.py FRAMES_ROOT OUT.mp4 [--scale 1920] [--audio WAV]
FRAMES_ROOT holds j1/ j2a/ ... (from jarfilm.py). Missing frames hold the previous one (drafts rendered with STEP)."""
import sys, os, glob, json, math, random, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); JAR = os.path.join(HERE, "..")
LC_BB3D = os.path.join(JAR, "..", "lucky-coin", "bb3d"); sys.path.insert(0, LC_BB3D)
from post import corner_logo, Rain, vignette
sys.path.insert(0, os.path.join(JAR, "audio"))
from mix import SHOTS as SHOT_LIST, V as LINES, START, FILM

SHOTS = dict(SHOT_LIST); ORDER = [n for n, _ in SHOT_LIST]; FPS = 24
RAIN = {"j1": 0.9, "j2a": 0.5, "j2b": 0.4, "j2c": 0.4, "j2d": 0.5, "j2e": 1.0, "m1": 0.9, "j7": 0.5, "j9": 1.0, "j10": 0.5, "j11": 0.9}
SNOW = {"m3"}
WARM = {"m2"}                                                  # summer evening
COOL = {"j5a", "j5b", "j6a", "j6b", "j6c", "j6d", "j6e", "j6f", "j8"}   # the Sky Lounge colour script
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SUBS = {"pip_noodles1": "Pip: Noodles?", "bb_saving1": "BB Boy: Saving!", "pip_noodles2": "Pip: Noodles?", "bb_saving2": "BB Boy: Saving!",
        "bb_hello": "BB Boy: Hello?", "bb_hi": "BB Boy: Hi…?", "bb_pip": "BB Boy: Pip!", "pip_back": "Pip: You're back!"}


def subs():
    L = json.load(open(os.path.join(JAR, "voice", "lines.json")))
    return sorted((LINES[k][0], LINES[k][0] + L[k]["dur"] + 0.35, txt) for k, txt in SUBS.items())


class Snow:
    def __init__(self, W, H, n=260, seed=8):
        r = random.Random(seed)
        self.f = [(r.uniform(0, W), r.uniform(0, H), r.uniform(40, 110), r.uniform(1.5, 4.5), r.uniform(0, 6.28)) for _ in range(n)]
        self.W, self.H = W, H

    def draw(self, img, t):
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); s = self.W / 1280
        for x, y, sp, rad, ph in self.f:
            yy = (y + sp * s * t) % self.H; xx = (x + 14 * s * math.sin(t * 0.9 + ph)) % self.W; rr = rad * s
            d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), fill=(240, 245, 255, 190))
        img.alpha_composite(lay); return img


def grade(img, sh):
    if sh in WARM:
        r, g, b, a = img.split()
        img = Image.merge("RGBA", (r.point(lambda v: min(255, int(v * 1.08))), g, b.point(lambda v: int(v * 0.86)), a))
    elif sh in COOL:
        img = ImageEnhance.Color(img).enhance(0.82)
        r, g, b, a = img.split()
        img = Image.merge("RGBA", (r.point(lambda v: int(v * 0.93)), g.point(lambda v: int(v * 0.98)), b.point(lambda v: min(255, int(v * 1.07))), a))
    return img


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]


def end_card(W, H, t):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(img)
    for y in range(H):                                          # night blue above, lantern warm below
        k = y / H; c = (int(14 + 150 * k ** 1.4), int(16 + 70 * k ** 1.4), int(46 + 10 * k))
        d.line((0, y, W, y), fill=c + (255,))
    a1 = max(0.0, min(1.0, (t - 0.2) / 0.8)); a2 = max(0.0, min(1.0, (t - 1.2) / 0.8)); a3 = max(0.0, min(1.0, (t - 2.0) / 0.8))
    out = max(0.0, min(1.0, (5.0 - t) / 0.6))
    f1 = ImageFont.truetype(FONT, int(H * 0.068))
    for msg, y, a, col in (("Luxury fills a room.", 0.30, a1, (200, 215, 240)), ("Friends fill a life.", 0.41, a2, (255, 226, 170))):
        tw = d.textlength(msg, font=f1); al = int(255 * a * out)
        d.text(((W - tw) / 2, H * y), msg, font=f1, fill=col + (al,), stroke_width=3, stroke_fill=(20, 10, 10, int(180 * a * out)))
    lg = Image.open(os.path.join(JAR, "..", "assets", "logo_white.png")).convert("RGBA")
    lw = int(W * 0.18); lg = lg.resize((lw, int(lg.height * lw / lg.width)))
    lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a3 * out)))
    img.alpha_composite(lg, ((W - lw) // 2, int(H * 0.58)))
    return img


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("out")
    ap.add_argument("--scale", type=int, default=1920)
    ap.add_argument("--audio", default=os.path.join(JAR, "audio", "soundtrack_v1.wav"))
    a = ap.parse_args()
    W = a.scale; H = W * 9 // 16
    logo = corner_logo(); s = W / 1280; logo = logo.resize((int(logo.width * s), int(logo.height * s)))
    vig = vignette(W, H, 0.4); rain = Rain(W, H); snow = Snow(W, H)
    S = subs(); fsub = ImageFont.truetype(FONT, int(H * 0.042))
    tmp = os.path.join(a.root, "_final"); os.makedirs(tmp, exist_ok=True)
    n = 0

    def frame_out(img, t, fade=1.0, with_logo=True):
        nonlocal n
        img = img.convert("RGBA")
        if img.size != (W, H): img = img.resize((W, H), Image.LANCZOS)
        if fade < 1.0: img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, max(0.0, fade))
        img.alpha_composite(vig)
        if with_logo: img.alpha_composite(logo, (int(18 * s), int(14 * s)))
        for st, en, txt in S:
            if st <= t < en:
                d = ImageDraw.Draw(img); lines = wrap(d, txt, fsub, W * 0.8); y = H * 0.86 - (len(lines) - 1) * H * 0.05
                for ln in lines:
                    tw = d.textlength(ln, font=fsub)
                    d.text(((W - tw) / 2, y), ln, font=fsub, fill=(255, 255, 255), stroke_width=max(2, int(H * 0.004)), stroke_fill=(0, 0, 0))
                    y += H * 0.05
        n += 1; img.convert("RGB").save(os.path.join(tmp, f"o{n:05d}.jpg"), quality=93)

    for sh in ORDER:
        files = sorted(glob.glob(os.path.join(a.root, sh, "f*.png")))
        if not files: print("missing", sh); continue
        idx = {int(os.path.basename(p)[1:5]): p for p in files}; last = None
        for f in range(1, SHOTS[sh] + 1):
            p = idx.get(f) or last or files[0]; last = p
            t = START[sh] + (f - 1) / FPS
            img = grade(Image.open(p).convert("RGBA"), sh)
            if img.size != (W, H): img = img.resize((W, H), Image.LANCZOS)
            if sh in RAIN: img = rain.draw(img, t, RAIN[sh])
            if sh in SNOW: img = snow.draw(img, t)
            fade = min(1.0, t / 0.8, (FILM - t) / 1.2)               # fade up from black, fade out at the mirror shot
            frame_out(img, t, fade)
        print(sh, "done", round(START[sh] + SHOTS[sh] / FPS, 2), flush=True)
    for f in range(5 * FPS):                                        # end card
        frame_out(end_card(W, H, f / FPS), FILM + f / FPS)
    dur = n / FPS
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "o%05d.jpg"), "-i", a.audio,
                    "-map", "0:v", "-map", "1:a", "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", a.out], check=True)
    print("wrote", a.out, round(dur, 2), "s")


if __name__ == "__main__":
    main()
