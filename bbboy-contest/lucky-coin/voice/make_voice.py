"""Generate all voice lines with Kokoro (kokoro-onnx). Run: python make_voice.py MODELDIR OUTDIR
Writes OUTDIR/<id>.wav (24k mono) + lines.json with durations."""
import sys, json, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M, OUT = sys.argv[1], sys.argv[2]
k = Kokoro(f"{M}/kokoro-v1.0.onnx", f"{M}/voices-v1.0.bin")
# (id, who, text, voice, speed, pitch_semitones)
L = [
 ("vo01","nar","Morning. BB Boy woke up hungry. The fridge was empty... and his wallet? Mostly air.","am_michael",0.92,0),
 ("vo02","nar","But on his way out, in the rain, luck rolled right up to his sneakers. One gold coin.","am_michael",0.92,0),
 ("vo03a","nar","He had big plans. First, designer sneakers.","am_michael",0.92,0),
 ("vo03b","nar","Then, a five-star dinner.","am_michael",0.92,0),
 ("vo03c","nar","And a shiny new car.","am_michael",0.92,0),
 ("vo04","nar","Turns out... one coin doesn't go very far.","am_michael",0.9,0),
 ("vo05","nar","That evening, he heard music. A tiny guitarist, playing his heart out... to absolutely no one.","am_michael",0.9,0),
 ("vo06","nar","BB Boy looked at his coin. Then at the empty guitar case. And he let it go.","am_michael",0.9,0),
 ("vo07","nar","And something funny happened. He danced. Badly. People stopped. People laughed. And then... people gave.","am_michael",0.92,0),
 ("vo08","nar","By sunset, they split it right down the middle. Two bowls of noodles, one new friend... and the richest day of his life.","am_michael",0.9,0),
 # BB Boy: cute but clear (light pitch so the words read)
 ("bb_hungry","bb","So hungry...","af_bella",0.95,2),
 ("bb_rich","bb","Rich?!","af_bella",1.0,3),
 ("bb_ohno","bb","Oh no!","af_bella",1.0,3),
 ("bb_toomuch","bb","Too much!","af_bella",1.0,3),
 ("bb_nonono","bb","Oh no, no, no!","af_bella",1.1,3),
 ("bb_aww","bb","Aww...","af_bella",0.9,2),
 ("bb_hee","bb","Hee hee! Ba ba ba!","af_bella",1.1,3),
 ("bb_noodles","bb","Noodles!","af_bella",1.0,3),
 ("bb_mmm","bb","Mmm! So good!","af_bella",1.0,3),
 # Pip: tiny, bright
 ("pip_thanks","pip","Thank you!","af_nicole",1.0,6),
 ("pip_go","pip","Let's go!","af_nicole",1.05,6),
]
info = {}
for i, who, text, voice, sp, pitch in L:
    a, sr = k.create(text, voice=voice, speed=sp, lang="en-us")
    a = a.astype(np.float32)
    p = f"{OUT}/{i}.wav"
    sf.write(p, a, sr)
    if pitch:  # pitch shift keeping tempo
        r = 2 ** (pitch / 12)
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",p,"-af",f"asetrate={sr*r},aresample={sr},atempo={1/r}",p.replace(".wav","_p.wav")],check=True)
        import os; os.replace(p.replace(".wav","_p.wav"), p)
    d = sf.info(p).duration
    info[i] = {"who": who, "text": text, "dur": round(d, 2)}
    print(i, who, round(d, 2))
json.dump(info, open(f"{OUT}/lines.json","w"), indent=1)
