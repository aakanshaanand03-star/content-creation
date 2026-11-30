import sys, json, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
V="/tmp/claude-0/-home-user-content-creation/9d162b94-e96b-54f2-b3c2-295357ed79f9/scratchpad/voice/"
k=Kokoro(V+"kokoro-v1.0.onnx",V+"voices-v1.0.bin")
lines=[
"Your body is begging for this, every single morning.",
"While you sleep, you lose water with every breath.",
"So you wake up slightly dehydrated.",
"Your brain is about seventy five percent water. That's why you feel foggy.",
"But drink one glass of water,",
"and it moves straight into your bloodstream.",
"Oxygen-rich blood wakes up your brain.",
"Your kidneys filter out waste.",
"And your metabolism gets a short boost.",
"So tomorrow, water first. Then chai. Save this!",
]
out=[]
for i,t in enumerate(lines):
    s,sr=k.create(t,voice="af_heart",speed=1.08,lang="en-us")
    # trim silence
    idx=np.where(np.abs(s)>0.01)[0]; s=s[max(idx[0]-200,0):idx[-1]+2000]
    sf.write(f"vo{i}.wav",s,sr); out.append(round(len(s)/sr,2))
print(json.dumps(out), sum(out), sr)
