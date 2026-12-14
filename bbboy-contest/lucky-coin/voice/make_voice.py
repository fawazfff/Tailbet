"""Generate all voice lines with Kokoro (kokoro-onnx). Run: python make_voice.py MODELDIR OUTDIR
Writes OUTDIR/<id>.wav (24k mono) + lines.json with durations."""
import sys, json, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M, OUT = sys.argv[1], sys.argv[2]
k = Kokoro(f"{M}/kokoro-v1.0.onnx", f"{M}/voices-v1.0.bin")
# (id, who, text, voice, speed, pitch_semitones)
L = [
 ("vo01","nar","This is BB Boy. Rent is due, the fridge is empty... and his wallet is mostly air.","am_michael",0.92,0),
 ("vo02","nar","Then, one rainy morning, luck rolled right up to his sneakers. One gold coin.","am_michael",0.92,0),
 ("vo03","nar","He had big plans. Designer sneakers. A five-star dinner. A shiny new car.","am_michael",0.92,0),
 ("vo04","nar","Turns out... one coin doesn't go very far.","am_michael",0.9,0),
 ("vo05","nar","Then he heard it. A tiny musician, playing his heart out... to absolutely no one.","am_michael",0.9,0),
 ("vo06","nar","BB Boy looked at his coin. Then at the empty hat. And he let it go.","am_michael",0.9,0),
 ("vo07","nar","And something funny happened. He danced. Badly. People stopped. People laughed. And then... people gave.","am_michael",0.92,0),
 ("vo08","nar","They split it right down the middle. Two bowls of noodles, one new friend... and the richest night of his life.","am_michael",0.9,0),
 # BB Boy: cute babble + real words (pitched up)
 ("bb_hm","bb","Bah doo bwee?","af_nicole",1.1,5),
 ("bb_what","bb","Moo? Bwa bwa!","af_nicole",1.15,5),
 ("bb_rich","bb","Rich?!","af_nicole",1.0,5),
 ("bb_ohno","bb","Aww... buh buh buh.","af_nicole",0.95,4),
 ("bb_hey","bb","Ba ba ba! Hee hee!","af_nicole",1.15,5),
 ("bb_noodles","bb","Noodles!","af_nicole",1.0,5),
 ("bb_mmm","bb","Mmm, nom nom nom.","af_nicole",1.0,5),
 # Pip: tiny, bright
 ("pip_thanks","pip","Thank you!","af_bella",1.0,7),
 ("pip_go","pip","Let's go!","af_bella",1.05,7),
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
