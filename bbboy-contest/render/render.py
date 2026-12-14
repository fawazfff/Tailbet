"""Render the film.  python3 render.py            -> out/BBBoy_RichForADay.mp4
                    python3 render.py --stills   -> out/stills/*.png (one frame from the middle of each shot)
                    python3 render.py --only s07 -> re-render that shot's clip"""
import os, sys, subprocess, multiprocessing as mp
from PIL import Image
from lib import *
from shots import SHOTS
import audio

OUT = os.path.join(ROOT, "out")

def frame(sh, t):
    c = Canvas(bg(sh["bg"]))
    sh["fn"](c, t, sh["dur"])
    img = c.img
    if sh["cam"]:
        z, cx, cy = sh["cam"](t, sh["dur"]); img = camera(img, z, cx, cy)
    for f in c.post: f(img)
    if sh["sub"]:
        s, t0, t1 = sh["sub"]
        if t0 <= t <= t1: subtitle(img, s, min(clamp((t - t0) / 0.15), clamp((t1 - t) / 0.15)))
    if c.flash > 0: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * clamp(c.flash)))))
    if c.fade > 0: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * clamp(c.fade)))))
    img.alpha_composite(corner_logo(), (22, 18))            # contest rule: BiFu logo top-left, always
    return img.convert("RGB")

def render_shot(i):
    sh = SHOTS[i]; path = f"{OUT}/clips/{i:02d}_{sh['name']}.mp4"
    n = int(round(sh["dur"] * FPS))
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-r", str(FPS), path], stdin=subprocess.PIPE)
    for f in range(n):
        p.stdin.write(frame(sh, f / FPS).tobytes())
    p.stdin.close(); p.wait()
    return path

def main():
    os.makedirs(f"{OUT}/clips", exist_ok=True)
    if "--stills" in sys.argv:
        os.makedirs(f"{OUT}/stills", exist_ok=True)
        for i, sh in enumerate(SHOTS):
            for frac in (0.25, 0.75):
                frame(sh, sh["dur"] * frac).save(f"{OUT}/stills/{i:02d}_{sh['name']}_{int(frac*100)}.png")
        print("stills done"); return
    idx = range(len(SHOTS))
    if "--only" in sys.argv:
        want = sys.argv[sys.argv.index("--only") + 1]; idx = [i for i, s in enumerate(SHOTS) if s["name"].startswith(want)]
    with mp.Pool(max(1, os.cpu_count())) as pool:
        for path in pool.imap_unordered(render_shot, idx): print("rendered", os.path.basename(path), flush=True)
    clips = [f"{OUT}/clips/{i:02d}_{s['name']}.mp4" for i, s in enumerate(SHOTS)]
    with open(f"{OUT}/list.txt", "w") as f: f.write("".join(f"file '{p}'\n" for p in clips))
    wav = audio.build(SHOTS, f"{OUT}/soundtrack.wav")
    final = f"{OUT}/BBBoy_RichForADay.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-i", wav,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", final], check=True)
    print("final:", final, sum(s["dur"] for s in SHOTS), "s")

if __name__ == "__main__":
    main()
