"""Run on a free Colab/Kaggle GPU (UNTESTED here: no GPU in this container).
!pip install -q diffusers transformers accelerate sentencepiece imageio-ffmpeg pillow
Usage: python generate_shots.py [first_id last_id]   e.g. s01 s05
Each clip starts from the official BB Boy pose image so the design stays on-model."""
import json, sys, os, torch
from PIL import Image
from diffusers import LTXImageToVideoPipeline
from diffusers.utils import export_to_video
shots = json.load(open("shots.json"))
lo, hi = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ("s01", "s99")
pipe = LTXImageToVideoPipeline.from_pretrained("Lightricks/LTX-Video", torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload(); pipe.vae.enable_tiling()
neg = "worst quality, deformed, extra limbs, extra horns, different character, text, watermark, blurry"
os.makedirs("clips", exist_ok=True)
for s in shots:
    if not (lo <= s["id"] <= hi): continue
    out = f"clips/{s['id']}.mp4"
    if os.path.exists(out): continue
    img = Image.open(s["pose"]).convert("RGB").resize((704, 480))
    frames = pipe(image=img, prompt=s["prompt"], negative_prompt=neg, width=704, height=480,
                  num_frames=97, num_inference_steps=40,
                  generator=torch.Generator().manual_seed(7)).frames[0]
    export_to_video(frames, out, fps=24)
    print("done", s["id"])
