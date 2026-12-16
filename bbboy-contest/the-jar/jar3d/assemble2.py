"""The Jar v2: frames -> the finished film.
Usage: python3 assemble2.py FRAMES_ROOT OUT.mp4 [--audio out/audio/soundtrack.wav] [--preview]
FRAMES_ROOT holds s01/ .. s20/ (anim.py renders, 2.39:1). Each frame is scaled to 1920x804 and set in a 1920x1080
frame with black bars (the cinema letterbox). The BiFu logo sits top-left on every frame, the end card included;
subtitles (English over Simplified Chinese) sit in the lower bar, timed from out/timeline.json. Missing frames hold
the previous one (so a part-rendered film can be previewed). The soundtrack is already mastered (-14 LUFS)."""
import sys, os, glob, json, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); JAR = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(JAR, "..", "lucky-coin", "bb3d"))
from post import corner_logo

FPS, W, H = 24, 1920, 1080
PH = 804; TOP = (H - PH) // 2                       # 2.39:1 picture area
EN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ZH = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
TL = json.load(open(os.path.join(JAR, "out", "timeline.json")))
SEGS = [s for s in TL["segments"] if s["seg"] != "end"]
STORY = TL["story"] if "story" in TL else SEGS[-1]["start"] + SEGS[-1]["dur"]
END = 6.0
COOL = {11, 12, 13, 14, 15, 16}; WARM = {8}


def grade(img, n):
    if n in WARM:
        r, g, b = img.split()
        img = Image.merge("RGB", (r.point(lambda v: min(255, int(v * 1.05))), g, b.point(lambda v: int(v * 0.92))))
    elif n in COOL:
        img = ImageEnhance.Color(img).enhance(0.9)
        r, g, b = img.split()
        img = Image.merge("RGB", (r.point(lambda v: int(v * 0.96)), g, b.point(lambda v: min(255, int(v * 1.04)))))
    return img


def subs():
    out = []
    for l in TL["lines"]:
        if l["role"] == "N" or "laugh" in l["text"].lower() or l["id"] == "s14_bb": en = l["text"]
        else: en = l["text"]
        if l["id"] == "s14_bb": continue                       # the laugh needs no subtitle
        out.append((l["start"], l["end"] + 0.45, en, l["zh"]))
    return out


def end_card(t):
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
    for y in range(TOP, TOP + PH):
        k = (y - TOP) / PH; d.line((0, y, W, y), fill=(int(12 + 120 * k ** 1.5), int(14 + 60 * k ** 1.5), int(40 + 12 * k)))
    def a(t0): return max(0.0, min(1.0, (t - t0) / 0.8)) * max(0.0, min(1.0, (END - t) / 0.7))
    f1 = ImageFont.truetype(EN, 70); f2 = ImageFont.truetype(ZH, 52)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    for msg, font, y, t0, col in (("Luxury fills a room.", f1, 330, 0.3, (205, 218, 242)), ("Friends fill a life.", f1, 430, 1.2, (255, 226, 170)),
                                  ("奢华填满房间，朋友填满人生。", f2, 545, 2.0, (240, 230, 215))):
        tw = dl.textlength(msg, font=font); al = int(255 * a(t0))
        dl.text(((W - tw) / 2, y), msg, font=font, fill=col + (al,), stroke_width=3, stroke_fill=(15, 8, 8, int(170 * a(t0))))
    img = img.convert("RGBA"); img.alpha_composite(lay)
    lg = Image.open(os.path.join(JAR, "..", "assets", "logo_white.png")).convert("RGBA")
    lw = 300; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a(2.8))))
    img.alpha_composite(lg, ((W - lw) // 2, 660))
    return img.convert("RGB")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("out")
    ap.add_argument("--audio", default=os.path.join(JAR, "out", "audio", "soundtrack.wav"))
    ap.add_argument("--preview", action="store_true", help="draft encode (faster, smaller)")
    a = ap.parse_args()
    logo = corner_logo(); s = 1.3; logo = logo.resize((int(logo.width * s), int(logo.height * s)), Image.LANCZOS)
    S = subs(); fen = ImageFont.truetype(EN, 38); fzh = ImageFont.truetype(ZH, 36)
    tmp = os.path.join(a.root, "_final"); os.makedirs(tmp, exist_ok=True)
    for p in glob.glob(os.path.join(tmp, "o*.jpg")): os.remove(p)
    n = 0; missing = 0

    def out(pic, t, fade=1.0):
        nonlocal n
        img = Image.new("RGB", (W, H), (0, 0, 0))
        if pic is not None:
            if fade < 1.0: pic = Image.blend(Image.new("RGB", pic.size, (0, 0, 0)), pic, max(0.0, fade))
            img.paste(pic, (0, TOP))
        img = img.convert("RGBA"); img.alpha_composite(logo, (22, 16))
        d = ImageDraw.Draw(img)
        for st, en, ten, tzh in S:
            if st <= t < en:
                for txt, font, y in ((ten, fen, TOP + PH + 18), (tzh, fzh, TOP + PH + 72)):
                    tw = d.textlength(txt, font=font)
                    d.text(((W - tw) / 2, y), txt, font=font, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        n += 1; img.convert("RGB").save(os.path.join(tmp, f"o{n:05d}.jpg"), quality=94)

    for sg in SEGS:
        N = sg["seg"]; nf = int(round(sg["dur"] * FPS)); d = os.path.join(a.root, f"s{N:02d}")
        files = sorted(glob.glob(os.path.join(d, "f*.png")))
        idx = {int(os.path.basename(p)[1:5]): p for p in files}; last = None
        for f in range(1, nf + 1):
            p = idx.get(f) or last; last = p
            t = sg["start"] + (f - 1) / FPS
            if p is None: missing += 1; out(None, t); continue
            pic = grade(Image.open(p).convert("RGB"), N)
            if pic.size != (W, PH): pic = pic.resize((W, PH), Image.LANCZOS)
            fade = min(1.0, t / 0.8, (STORY - t) / 0.6)
            out(pic, t, fade)
        print(f"s{N:02d}", len(files), "frames", flush=True)
    for f in range(int(END * FPS)):
        t = f / FPS; img = end_card(t)
        n += 1
        im = img.convert("RGBA"); im.alpha_composite(logo, (22, 16)); im.convert("RGB").save(os.path.join(tmp, f"o{n:05d}.jpg"), quality=94)
    dur = n / FPS
    enc = ["-preset", "veryfast", "-crf", "24"] if a.preview else ["-preset", "slow", "-crf", "17"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "o%05d.jpg"), "-i", a.audio,
                    "-map", "0:v", "-map", "1:a", "-t", f"{dur:.3f}", "-c:v", "libx264", *enc, "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", a.out], check=True)
    print("wrote", a.out, round(dur, 2), "s", "missing frames:", missing)


if __name__ == "__main__":
    main()
