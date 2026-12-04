"""Decode Speko audio.synthesize results (saved tool-result JSON files) into audio/s1.wav ... sN.wav.
Usage: python3 decode_tts.py [--tempo 1.08] result1.txt result2.txt ...   (in segment order)
Speko returns raw PCM s16le mono 24 kHz in audio_base64.
"""
import sys, json, base64, subprocess, os
args = sys.argv[1:]
tempo = 1.0
if args[:1] == ["--tempo"]:
    tempo = float(args[1]); args = args[2:]
os.makedirs("audio", exist_ok=True)
total = 0
for i, f in enumerate(args, 1):
    d = json.load(open(f))
    raw = base64.b64decode(d["audio_base64"])
    rate = d.get("sample_rate", 24000)
    open(f"audio/s{i}.raw", "wb").write(raw)
    af = f"-af atempo={tempo}" if tempo != 1.0 else ""
    subprocess.run(f"ffmpeg -v error -y -f s16le -ar {rate} -ac 1 -i audio/s{i}.raw {af} -ar 24000 audio/s{i}.wav", shell=True, check=True)
    dur = float(subprocess.check_output(f"ffprobe -v error -show_entries format=duration -of csv=p=0 audio/s{i}.wav", shell=True))
    total += dur
    print(f"s{i}: {dur:.1f}s")
print(f"voix totale: {total:.1f}s  (vidéo ≈ {total + 0.3*len(args) + 1.8:.0f}s, limite Shorts 180s)")
