"""Cut the film: shot frames (+ end card) -> rain, vignette, BiFu logo -> subtitles -> soundtrack -> mp4.
Usage: python3 assemble.py FRAMES_ROOT OUT.mp4 [--step N] [--scale 1920]
FRAMES_ROOT holds s1/ s2/ ... (from film.py). With --step N, each rendered frame is held N frames (drafts)."""
import sys, os, glob, subprocess, argparse
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from post import corner_logo, Rain, vignette
SHOTS = {"s1": 240, "s2": 240, "s3a": 108, "s3b": 96, "s3c": 108, "s4": 144, "s5": 264, "s6": 216, "s7": 408, "s8": 288}   # keep in step with film.py

LC = os.path.join(HERE, "..")
FPS = 24
ORDER = ["s1", "s2", "s3a", "s3b", "s3c", "s4", "s5", "s6", "s7", "s8"]
RAIN = {"s1": 0.9, "s2": 0.9, "s3b": 0.6, "s4": 1.0, "s5": 0.7, "s6": 0.5}      # outdoor night shots only
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# subtitles: (start, end, text). Narrator lines + BB Boy's and Pip's real words.
def subs():
    import json
    L = json.load(open(os.path.join(LC, "voice", "lines.json")))
    V = {"vo01": 0.6, "vo02": 10.6, "vo03": 21.0, "vo04": 33.5, "vo05": 39.5, "vo06": 50.5, "vo07": 60.3, "vo08": 78.2,
         "bb_rich": 16.05, "pip_thanks": 57.9, "pip_go": 59.2, "bb_noodles": 76.6}
    who = {"bb": "BB Boy: ", "pip": "Pip: "}
    out = []
    for k, t in V.items():
        txt = L[k]["text"].replace("...", "…"); pre = "" if k.startswith("vo") else who[k.split("_")[0]]
        # split long narrator lines into two subtitle cards at a sentence break
        parts = [p.strip() for p in txt.replace("…", "…|").replace(". ", ".|").split("|") if p.strip()]
        if len(txt) > 60 and len(parts) > 1:
            half = len(txt) / 2; acc = ""; first = []
            for p in parts:
                if len(acc) < half: first.append(p); acc += p + " "
            second = parts[len(first):]
            d = L[k]["dur"]; split = t + d * len(" ".join(first)) / len(txt)
            out += [(t, split, " ".join(first)), (split, t + d + 0.2, " ".join(second))] if second else [(t, t + d + 0.2, txt)]
        else:
            out.append((t, t + L[k]["dur"] + 0.3, pre + txt))
    return sorted(out)


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]


def end_card(W, H, t):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(img)
    # warm sunset gradient
    for y in range(H):
        k = y / H; c = (int(40 + 200 * k), int(20 + 90 * k), int(70 - 20 * k))
        d.line((0, y, W, y), fill=c + (255,))
    a = max(0.0, min(1.0, t / 0.8))
    f1 = ImageFont.truetype(FONT, int(H * 0.075)); f2 = ImageFont.truetype(FONT, int(H * 0.035))
    msg = "Rich is who you share it with."
    tw = d.textlength(msg, font=f1)
    d.text(((W - tw) / 2, H * 0.36), msg, font=f1, fill=(255, 236, 200, int(255 * a)), stroke_width=3, stroke_fill=(60, 20, 10, int(200 * a)))
    tags = "#BiFu  #BiFuAICreativeVideoContest  #BBBoyLuxeLife"
    tw2 = d.textlength(tags, font=f2)
    d.text(((W - tw2) / 2, H * 0.52), tags, font=f2, fill=(255, 255, 255, int(230 * a)))
    lg = Image.open(os.path.join(LC, "..", "assets", "logo_white.png")).convert("RGBA")
    lw = int(W * 0.2); lg = lg.resize((lw, int(lg.height * lw / lg.width)))
    lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lg, ((W - lw) // 2, int(H * 0.64)))
    return img


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("out")
    ap.add_argument("--step", type=int, default=1); ap.add_argument("--scale", type=int, default=1920)
    ap.add_argument("--audio", default=os.path.join(LC, "audio", "soundtrack_v1.wav"))
    a = ap.parse_args()
    W = a.scale; H = W * 9 // 16
    logo = corner_logo(); s = W / 1280; logo = logo.resize((int(logo.width * s), int(logo.height * s)))
    vig = vignette(W, H, 0.4); rain = Rain(W, H)
    S = subs(); fsub = ImageFont.truetype(FONT, int(H * 0.04))
    tmp = os.path.join(a.root, "_final"); os.makedirs(tmp, exist_ok=True)
    n = 0; t0 = 0.0
    def frame_out(img, t):
        nonlocal n
        img = img.convert("RGBA")
        if img.size != (W, H): img = img.resize((W, H), Image.LANCZOS)
        img.alpha_composite(vig)
        img.alpha_composite(logo, (int(18 * s), int(14 * s)))
        for st, en, txt in S:
            if st <= t < en:
                d = ImageDraw.Draw(img); lines = wrap(d, txt, fsub, W * 0.8)
                y = H * 0.86 - (len(lines) - 1) * H * 0.05
                for ln in lines:
                    tw = d.textlength(ln, font=fsub)
                    d.text(((W - tw) / 2, y), ln, font=fsub, fill=(255, 255, 255), stroke_width=max(2, int(H * 0.004)), stroke_fill=(0, 0, 0))
                    y += H * 0.05
        n += 1; img.convert("RGB").save(os.path.join(tmp, f"o{n:05d}.jpg"), quality=93)
    for sh in ORDER:
        files = sorted(glob.glob(os.path.join(a.root, sh, "f*.png")))
        if not files: print("missing", sh); continue
        idx = {int(os.path.basename(p)[1:5]): p for p in files}
        last = None
        for f in range(1, SHOTS[sh] + 1):
            p = idx.get(f) or last
            if p is None: p = files[0]
            last = p
            t = t0 + (f - 1) / FPS
            img = Image.open(p).convert("RGBA")
            if img.size != (W, H): img = img.resize((W, H), Image.LANCZOS)
            if sh in RAIN: img = rain.draw(img, t, RAIN[sh])
            frame_out(img, t)
        t0 += SHOTS[sh] / FPS
        print(sh, "done", round(t0, 2), flush=True)
    for f in range(5 * FPS):                                       # end card, 88-93 s
        frame_out(end_card(W, H, f / FPS), t0 + f / FPS)
    dur = n / FPS
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "o%05d.jpg"), "-i", a.audio,
                    "-map", "0:v", "-map", "1:a", "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", a.out], check=True)
    print("wrote", a.out, round(dur, 2), "s")


if __name__ == "__main__":
    main()
