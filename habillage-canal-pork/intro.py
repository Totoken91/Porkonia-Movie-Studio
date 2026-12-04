"""Canal Pork intro clip (pork_intro.build_intro, « banc-titre fanfare », 5.4 s), through the Porko Effect v3 picture.
Usage: python3 intro.py WIDTH HEIGHT FPS out.mp4      (e.g. 1080 1920 30 for a Short, 1440 1080 50 for 4:3)
The sound is the raw jingle (also written to intro_audio.wav): the tape sound (pork_tape_audio) is applied once,
to the whole final soundtrack (step 9). The VHS clock starts at 0 here; the programme after it must continue it
(frame offset int(pork_intro.DUR * FPS), 5.4 s). The snow at the start is passed with colour=0.
"""
import sys, os, subprocess, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pork_vhs2, pork_vhs3, pork_intro

W, H, FPS, OUT = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
pork_vhs2.TRACKING, pork_vhs2.CREASE = [], []
DUR, frame, au = pork_intro.build_intro(W, H, FPS)
SR = pork_intro.SR
au = au / np.abs(au).max() * 0.9
with wave.open("intro_audio.wav", "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.stack([au, au], 1) * 32767).astype(np.int16).tobytes())
br = "6000k" if W > H else "2500k"
proc = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -i intro_audio.wav -c:v libx264 -preset medium -b:v {br} -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest {OUT}", shell=True, stdin=subprocess.PIPE)
for fi in range(int(round(DUR * FPS))):
    t = fi / FPS
    proc.stdin.write(pork_vhs3.vhs3(np.clip(frame(t), 0, 255).astype(np.uint8), t, fi, colour=0.0 if t < 0.30 else 1.0).tobytes())
proc.stdin.close(); proc.wait()
print("intro ok", OUT)
