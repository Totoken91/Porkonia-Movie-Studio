"""Exporter la V10 : python3 intro.py 1440 1080 50 intro.mp4"""
from pathlib import Path
import shutil
import subprocess
import sys
import y2k_intro as Y

def export(w, h, fps, output):
    if min(w, h, fps) <= 0 or w % 2 or h % 2:
        raise ValueError("Cadence positive et dimensions paires requises")
    if output.resolve() in (Y.MASTER, Y.MIX):
        raise ValueError("Choisir une destination distincte du master")
    shutil.copyfile(Y.MIX, "intro_audio.wav")
    if (w, h, fps) == (Y.CW, Y.CH_, Y.RATE):
        shutil.copyfile(Y.MASTER, output)
        return
    _, frame, _ = Y.build_intro(w, h, fps)
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-i", str(Y.MIX),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", str(output)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as proc:
        for i in range(round(Y.DUR * fps)):
            proc.stdin.write(frame(i / fps).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise subprocess.CalledProcessError(proc.returncode, args)

if __name__ == "__main__":
    export(*map(int, sys.argv[1:4]), Path(sys.argv[4]))
