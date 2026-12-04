"""Channel Pork vertical video builder.
Usage: python3 make_video.py project.json
project.json:
{
  "title": "KEVIN RANGA",                      # title card, first 4 s
  "tag": "PORKOPÉDIA · FIGURE HISTORIQUE",     # red pill above title
  "output": "kevin-ranga.mp4",
  "images": {"portrait": "/path/a.jpg", ...},
  "keywords": "(Kevin Ranga|curry|RangaNet)",  # regex, subtitle chunks matching it turn yellow
  "segments": [ {"text": "subtitle text (as displayed)",
                 "shots": [["portrait", [cx, cy, zoom], [cx, cy, zoom]], ...]}, ... ]
}
Audio: audio/s1.wav ... audio/sN.wav (one per segment, already decoded and tempo-adjusted).
cx, cy = centre of the 9:16 crop as a fraction of the image; zoom 1.0 = crop height equals image height.
Env PREVIEW=1 renders only the first 5 s (quick check).
"""
import subprocess, re, wave, sys, os, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pork_look, pork_vhs2

P = json.load(open(sys.argv[1]))
W, H, FPS = 1080, 1920, 30
GAP = 0.3
VHS_OFF = int(2.6 * FPS)  # frames of the channel intro: the VHS clock continues from it, so the tracking band does not jump at the cut
BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FONT = ImageFont.truetype(BOLD, 82)
TFONT = ImageFont.truetype(BOLD, 64)
TEXTS = [s["text"] for s in P["segments"]]
SHOTS = [[(n, tuple(a), tuple(b)) for n, a, b in s["shots"]] for s in P["segments"]]
KW = P.get("keywords", "(?!x)x")
imgs = {k: cv2.imread(v) for k, v in P["images"].items()}
for k, v in imgs.items():
    assert v is not None, f"image introuvable: {k}"

def wav_dur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

def speech_bounds(p):
    with wave.open(p) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float); sr = w.getframerate()
    win = int(sr * 0.02); e = np.array([np.abs(a[i:i+win]).mean() for i in range(0, len(a) - win, win)])
    idx = np.where(e > e.max() * 0.04)[0]
    return idx[0] * 0.02, (idx[-1] + 1) * 0.02

def chunks(text):
    # keep French punctuation glued to the previous word (non-breaking space), split on normal spaces only
    words = text.replace(" :", " :").replace(" ?", " ?").replace(" !", " !").replace("« ", "« ").replace(" »", " »").split(" ")
    out = []; cur = []
    for w in words:
        cur.append(w)
        # always cut after punctuation, so a chunk never straddles two sentences (that caused sync drift)
        if re.search(r"[.?!:,;…»]$", w) or len(cur) >= 4 or len(" ".join(cur)) > 22:
            out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    # glue a lone short word onto its neighbour when that keeps the chunk readable
    merged = []
    for c in out:
        if merged and len(c.split(" ")) == 1 and not re.search(r"[.?!…:]$", merged[-1]) and len(merged[-1]) + len(c) < 26:
            merged[-1] += " " + c
        else:
            merged.append(c)
    return merged

def pauses(p):
    """Centres (s) and lengths of silent gaps inside the speech, from a 10 ms energy envelope."""
    with wave.open(p) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float); sr = w.getframerate()
    win = int(sr * 0.01); e = np.array([np.abs(a[i:i+win]).mean() for i in range(0, len(a) - win, win)])
    e = np.convolve(e, np.ones(3) / 3, mode="same")
    quiet = e < e.max() * 0.06
    out = []; i = 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if (j - i) >= 8: out.append(((i + j) / 2 * 0.01, (j - i) * 0.01))  # >= 80 ms
            i = j
        else: i += 1
    return out

def align(cs, s0, s1, ps):
    """Chunk start/end times: chunk ends with punctuation snap to the nearest real pause,
    the rest are spread by character count between anchors (fixes drift when the voice slows down)."""
    ps = [(c, l) for c, l in ps if s0 + 0.1 < c < s1 - 0.1]
    wts = [len(c) + (6 if re.search(r"[.?!…]$", c) else 3 if re.search(r"[,:;]$", c) else 0) for c in cs]
    tot = sum(wts); cum = np.cumsum(wts)
    ends = [s0 + (s1 - s0) * c / tot for c in cum]
    used = set(); anchors = {len(cs) - 1: s1}
    for k in range(len(cs) - 1):
        strong = re.search(r"[.?!…:]$", cs[k]); weak = re.search(r"[,;]$", cs[k])
        if not (strong or weak): continue
        win = 1.2 if strong else 0.6
        cand = [(abs(c - ends[k]) - l * 0.5, idx, c) for idx, (c, l) in enumerate(ps) if idx not in used and abs(c - ends[k]) < win]
        if cand:
            _, idx, c = min(cand); used.add(idx); anchors[k] = c
    keys = sorted(anchors)
    # keep anchors monotonic
    mono = {}; last = s0
    for k in keys:
        if anchors[k] > last: mono[k] = anchors[k]; last = anchors[k]
    mono[len(cs) - 1] = s1
    out = []; prev_k = -1; prev_t = s0
    for k in sorted(mono):
        seg = list(range(prev_k + 1, k + 1)); w = [wts[i] for i in seg]; T = mono[k] - prev_t; acc = prev_t
        for i, wi in zip(seg, w):
            d = T * wi / sum(w); out.append((acc, acc + d)); acc += d
        prev_k, prev_t = k, mono[k]
    return out

# timeline
segs = []; t = 0.6
for i, txt in enumerate(TEXTS):
    p = f"audio/s{i+1}.wav"; d = wav_dur(p); s0, s1 = speech_bounds(p)
    cs = chunks(txt)
    times = align(cs, s0, s1, pauses(p))
    subs = [(t + a, t + b, c) for (a, b), c in zip(times, cs)]
    segs.append(dict(start=t, dur=d, subs=subs)); t += d + GAP
TOTAL = t + 1.2
if os.environ.get("PREVIEW"): TOTAL_R = 5.0
else: TOTAL_R = TOTAL

# audio: voice + low ominous bed
with open("audio/concat.txt", "w") as f:
    f.write("file 'lead.wav'\n")
    for i in range(len(TEXTS)):
        f.write(f"file 's{i+1}.wav'\nfile 'gap.wav'\n")
subprocess.run("cd audio && ffmpeg -v error -y -f lavfi -i anullsrc=r=24000:cl=mono -t 0.6 lead.wav && ffmpeg -v error -y -f lavfi -i anullsrc=r=24000:cl=mono -t %.2f gap.wav && ffmpeg -v error -y -f concat -safe 0 -i concat.txt -c copy voice.wav" % GAP, shell=True, check=True)
subprocess.run(f"""ffmpeg -v error -y -f lavfi -i "sine=f=55:d={TOTAL}" -f lavfi -i "sine=f=82.4:d={TOTAL}" -f lavfi -i "anoisesrc=d={TOTAL}:c=brown:a=0.5" -i audio/voice.wav -filter_complex "[0]volume=0.10[a];[1]volume=0.05,tremolo=f=0.2:d=0.6[b];[2]lowpass=f=400,volume=0.12[c];[a][b][c]amix=3:normalize=0,afade=t=in:d=2,afade=t=out:st={TOTAL-2}:d=2[bed];[3]apad,loudnorm=I=-15:TP=-1.5[v];[bed][v]amix=2:normalize=0:duration=first,alimiter=limit=0.95[out]" -map "[out]" -ar 44100 -ac 2 audio/mix.wav""", shell=True, check=True)

def frame_from(img, cx, cy, z):
    h, w = img.shape[:2]
    ch = h / z; cw = ch * W / H
    x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
    sx = W / cw
    M = np.float32([[sx, 0, -x0 * sx], [0, sx, -y0 * sx]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def ease(x): return x * x * (3 - 2 * x)

def draw_text_layer(text, font, y, fill=(255, 255, 255), stroke=10, scale=1.0):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    f = font if scale == 1.0 else ImageFont.truetype(font.path, int(font.size * scale))
    # wrap with the FULL-size font so the pop-in animation never re-wraps lines (that caused the flicker)
    lines = []; cur = ""
    for wd in text.split(" "):
        test = (cur + " " + wd).strip()
        if d.textlength(test.replace(" ", " "), font=font) > W - 140 and cur: lines.append(cur); cur = wd
        else: cur = test
    lines.append(cur)
    lh = font.size * 1.18; yy = y - lh * len(lines) / 2
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, yy), ln, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
        yy += lh
    return layer

out_name = P["output"] if not os.environ.get("PREVIEW") else "preview.mp4"
proc = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -i audio/mix.wav -c:v libx264 -preset medium -b:v 1300k -maxrate 1500k -bufsize 3000k -pix_fmt yuv420p -c:a aac -b:a 128k -shortest -movflags +faststart {out_name}", shell=True, stdin=subprocess.PIPE)

shots = []
for i, sg in enumerate(segs):
    st = sg["start"] if i else 0.0
    en = segs[i + 1]["start"] if i + 1 < len(segs) else TOTAL
    n = len(SHOTS[i]); L = (en - st) / n
    for k, sh in enumerate(SHOTS[i]): shots.append((st + k * L, st + (k + 1) * L, sh))
all_subs = [s for sg in segs for s in sg["subs"]]
YELLOW = (255, 214, 0)
yy_, xx_ = np.mgrid[0:H, 0:W]
vig = np.clip(1 - 0.55 * (((xx_ - W / 2) / (W / 1.3)) ** 2 + ((yy_ - H / 2) / (H / 1.3)) ** 2), 0.35, 1)[..., None].astype(np.float32)

title_layer = draw_text_layer(P["title"], TFONT, 400, stroke=9)
td = ImageDraw.Draw(title_layer); sf = ImageFont.truetype(BOLD, 40)
lw = td.textlength(P["tag"], font=sf)
td.rounded_rectangle(((W - lw) / 2 - 24, 270, (W + lw) / 2 + 24, 330), 14, fill=(200, 20, 30, 255))
td.text(((W - lw) / 2, 275), P["tag"], font=sf, fill=(255, 255, 255))
sub_cache = {}

nf = int(TOTAL_R * FPS)
for fi in range(nf):
    t = fi / FPS
    for j, (a, b, sh) in enumerate(shots):
        if a <= t < b or j == len(shots) - 1: break
    name, s, e = sh; p = ease(min(max((t - a) / (b - a), 0), 1))
    cx, cy, z = [s[q] + (e[q] - s[q]) * p for q in range(3)]
    fr = frame_from(imgs[name], cx, cy, z).astype(np.float32)
    if j + 1 < len(shots) and b - t < 0.3:
        n2, s2, e2 = shots[j + 1][2]
        al = 1 - (b - t) / 0.3
        fr = fr * (1 - al) + frame_from(imgs[n2], *s2).astype(np.float32) * al
    fr = fr * vig
    if t < 0.5: fr *= t / 0.5
    if t > TOTAL - 1.5: fr *= max(TOTAL - t, 0) / 1.5
    base = Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")
    if t < 4.2:
        tl = title_layer
        if t > 3.7:
            tl = title_layer.copy(); tl.putalpha(Image.eval(tl.getchannel("A"), lambda v: int(v * (4.2 - t) / 0.5)))
        base = Image.alpha_composite(base, tl)
    for (a2, b2, txt) in all_subs:
        if a2 <= t < b2:
            sc = round(0.85 + 0.15 * min((t - a2) / 0.12, 1), 2)
            k2 = (txt, sc)
            if k2 not in sub_cache:
                if not any(k[0] == txt for k in sub_cache): sub_cache.clear()  # keep memory flat
                col = YELLOW if re.search(KW, txt, re.I) else (255, 255, 255)
                sub_cache[k2] = draw_text_layer(txt.upper(), FONT, 1300, fill=col, stroke=12, scale=sc)
            base = Image.alpha_composite(base, sub_cache[k2])
            break
    base = Image.alpha_composite(base, pork_look.logo_layer())
    rgbf = pork_vhs2.vhs2(np.array(base.convert("RGB")), (fi + VHS_OFF) / FPS, fi + VHS_OFF)
    proc.stdin.write(rgbf[..., ::-1].tobytes())
    if fi % 600 == 0: print(f"{fi}/{nf}", flush=True)
proc.stdin.close(); proc.wait()
print("DONE", out_name, "duration", round(TOTAL, 1))
