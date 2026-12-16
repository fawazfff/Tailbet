"""Record every line of The Jar v2 with the chosen voices (Kokoro, offline).
Run: tts-python record.py MODELDIR OUTDIR  -> OUTDIR/<id>.wav + OUTDIR/lines.json (durations)"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
k = Kokoro(f"{M}/kokoro-v1.0.onnx", f"{M}/voices-v1.0.bin")

# chosen voices (voice, speed, semitones, formant)
CAST = {
    "N":  ("am_onyx", 0.92, -1.0, "preserved"),   # user pick: option 1
    "BB": ("af_bella", 1.0, 3.0, "shifted"),
    "PIP": ("af_kore", 0.95, 3.0, "preserved"),  # formant-shift blurred words (Whisper: "order app")
    "DOOR": ("bm_lewis", 0.9, -0.5, "preserved"),
}
# (id, segment 1-20, role, text, zh subtitle, gain)
LINES = [
    ("s01_n", 1, "N", "High above the city, on floor eighty-eight, was the place everyone dreamed of.", "在城市高处的八十八层，是每个人梦想的地方。", 1.0),
    ("s02_n", 2, "N", "But far below, in the busy night market, a little noodle cart kept the street warm.", "而在遥远的下方，热闹的夜市里，一辆小面摊温暖着整条街。", 1.0),
    ("s03_n", 3, "N", "BB Boy worked there, with his best friend, Pip.", "BB Boy 和他最好的朋友 Pip 在那里工作。", 1.0),
    ("s03_pip", 3, "PIP", "Noodles are ready!", "面好啦！", 1.0),
    ("s03_bb", 3, "BB", "Coming right up!", "马上来！", 1.0),
    ("s04_bb", 4, "BB", "One day... I'll go up there!", "总有一天……我要上去！", 1.0),
    ("s04_n", 4, "N", "BB Boy had one big dream.", "BB Boy 有一个大大的梦想。", 1.0),
    ("s05_n", 5, "N", "So he started saving. Every single coin.", "于是他开始存钱，每一枚硬币都不放过。", 1.0),
    ("s06_bb", 6, "BB", "Wait for me...", "等着我……", 0.55),
    ("s07_pip", 7, "PIP", "Noodles, BB?", "吃面吗，BB？", 1.0),
    ("s07_bb", 7, "BB", "Sorry Pip, I'm saving!", "对不起 Pip，我在存钱！", 1.0),
    ("s07_n", 7, "N", "Through the rain...", "风雨中……", 1.0),
    ("s08_pip", 8, "PIP", "Ice noodles?", "冰面要吗？", 1.0),
    ("s08_bb", 8, "BB", "Still saving!", "还在存钱！", 1.0),
    ("s08_n", 8, "N", "through the summer heat...", "烈日下……", 1.0),
    ("s09_n", 9, "N", "and the winter snow. Until one day...", "还有冬日的大雪。直到有一天……", 1.0),
    ("s10_n", 10, "N", "he finally had enough.", "他终于存够了。", 1.0),
    ("s10_door", 10, "DOOR", "Welcome to the Luxe Life, sir.", "欢迎来到奢华人生，先生。", 1.0),
    ("s11_bb", 11, "BB", "Floor eighty-eight... here I come!", "八十八层……我来啦！", 1.0),
    ("s12_n", 12, "N", "It was everything he'd dreamed of...", "这里就是他梦想中的一切……", 1.0),
    ("s12_bb", 12, "BB", "Wow...", "哇……", 0.8),
    ("s13_bb", 13, "BB", "Hello! Nice to meet you!", "你好！很高兴认识你！", 1.0),
    ("s14_bb", 14, "BB", "Ha ha ha!", "哈哈哈！", 1.0),
    ("s15_n", 15, "N", "The room was full of gold... but no one said hello.", "满屋都是金子……却没有人对他说一声你好。", 1.0),
    ("s16_n", 16, "N", "Then, far below, he saw a little light he knew.", "这时，在遥远的下方，他看见了一盏熟悉的小灯。", 1.0),
    ("s18_bb", 18, "BB", "Hey, Pip!", "嘿，Pip！", 1.0),
    ("s18_pip", 18, "PIP", "You're back!", "你回来啦！", 1.0),
    ("s18_bb2", 18, "BB", "I missed you so much!", "我好想你！", 1.0),
    ("s19_bb", 19, "BB", "Mmm! So good!", "嗯！真好吃！", 1.0),
    ("s19_pip", 19, "PIP", "Hee hee!", "嘻嘻！", 1.0),
    ("s20_n", 20, "N", "Luxury fills a room. Friends fill a life.", "奢华填满房间，朋友填满人生。", 1.0),
]


def say(text, voice, speed, semis, formant):
    a, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
    tmp = f"{OUT}/_t.wav"; sf.write(tmp, a.astype(np.float32), sr)
    if semis:
        r = 2 ** (semis / 12)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af",
                        f"rubberband=pitch={r}:formant={formant}", tmp + ".wav"], check=True)
        os.replace(tmp + ".wav", tmp)
    x, sr = sf.read(tmp)
    # trim leading/trailing silence (-45 dB), keep 40 ms pads
    e = np.abs(x) > 10 ** (-45 / 20) * np.max(np.abs(x))
    i0, i1 = np.argmax(e), len(x) - np.argmax(e[::-1])
    p = int(0.04 * sr)
    return x[max(0, i0 - p): i1 + p], sr


meta = []
for lid, seg, role, text, zh, g in LINES:
    v, sp, st, fm = CAST[role]
    x, sr = say(text, v, sp, st, fm)
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.8 * g
    sf.write(f"{OUT}/{lid}.wav", x, sr)
    meta.append(dict(id=lid, seg=seg, role=role, text=text, zh=zh, dur=round(len(x) / sr, 3)))
    print(lid, meta[-1]["dur"])
os.remove(f"{OUT}/_t.wav")
# BB's laugh is a real recording (Mixkit 2265 "Happy child laughing"): TTS laughs transcribe as words
LAUGH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio", "assets", "voice", "mk-2265.wav")
if os.path.exists(LAUGH):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", LAUGH, "-ac", "1", "-ar", "24000", f"{OUT}/_l.wav"], check=True)
    y, sr = sf.read(f"{OUT}/_l.wav"); os.remove(f"{OUT}/_l.wav")
    e = np.abs(y) > 0.03 * np.abs(y).max(); i0 = max(0, np.argmax(e) - int(.02 * sr)); i1 = len(y) - np.argmax(e[::-1]) + int(.05 * sr)
    y = y[i0:i1]; y = y / np.abs(y).max() * 0.8; n = int(.03 * 24000); y[-n:] *= np.linspace(1, 0, n)
    sf.write(f"{OUT}/s14_bb.wav", y, 24000)
    for m in meta:
        if m["id"] == "s14_bb": m["dur"] = round(len(y) / 24000, 3); m["source"] = "Mixkit 2265 (real recording)"
json.dump(dict(cast=CAST, lines=meta), open(f"{OUT}/lines.json", "w"), ensure_ascii=False, indent=1)
