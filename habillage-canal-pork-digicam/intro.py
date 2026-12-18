"""L'intro « Canal Pork 2004 » seule, en vidéo (le pendant de habillage-canal-pork/intro.py).
Usage : python3 intro.py LARGEUR HAUTEUR CADENCE sortie.mp4      (1440 1080 50 pour du 4:3 ; 1080 1920 30 pour un Short)
Le son sort brut (aussi dans intro_audio.wav) : à régler au niveau de la voix ou de la musique au montage, comme le jingle VHS.
"""
import sys, os, wave, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import y2k_intro, digicam_sfx as S

W, H, FPS, OUT = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
DUR, frame, au = y2k_intro.build_intro(W, H, FPS)
with wave.open("intro_audio.wav", "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR)
    w.writeframes((np.stack([au, au], 1) * 32767).astype(np.int16).tobytes())
br = "8000k" if W > H else "4000k"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", "intro_audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-b:v", br, "-pix_fmt", "yuv420p", "-c:a", "aac",
                      "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(int(round(DUR * FPS))): p.stdin.write(np.ascontiguousarray(frame(i / FPS)).tobytes())
p.stdin.close(); p.wait(); print("intro ok", OUT)
