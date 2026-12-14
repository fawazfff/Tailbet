#!/usr/bin/env bash
# Joins clips/*.mp4, adds the BiFu logo (top-left, whole video), voice lines at each shot's start, optional music.
set -euo pipefail
cd "$(dirname "$0")"
python3 - <<'P'
import json,subprocess,os
shots=json.load(open("shots.json")); T=4
lst=[f"file 'clips/{s['id']}.mp4'" for s in shots if os.path.exists(f"clips/{s['id']}.mp4")]
open("list.txt","w").write("\n".join(lst))
ins=[];fl=[];mix=[]
k=1
for i,s in enumerate(shots):
    v=f"voice/{s['id']}.wav"
    if s["voice"] and os.path.exists(v):
        ins+=["-i",v]; ms=int((i*T+0.5)*1000)
        fl.append(f"[{k}:a]adelay={ms}|{ms}[v{k}]"); mix.append(f"[v{k}]"); k+=1
fa=";".join(fl)+(";" if fl else "")
fa+="".join(mix)+f"amix=inputs={max(len(mix),1)}:normalize=0,apad[a]" if mix else "anullsrc=r=24000:cl=mono[a]"
cmd=["ffmpeg","-y","-f","concat","-safe","0","-i","list.txt"]+ins+["-i","assets/logo_white.png",
 "-filter_complex",f"[0:v]scale=1280:720,setsar=1[bg];[{k}:v]scale=170:-1[lg];[bg][lg]overlay=24:20[v];{fa}",
 "-map","[v]","-map","[a]","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-c:a","aac","-shortest","BBBoy_RichForADay.mp4"]
print(" ".join(cmd)); subprocess.run(cmd,check=True)
P
