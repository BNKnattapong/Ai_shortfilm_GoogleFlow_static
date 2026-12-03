"""Render the video frames for a range of frames (Ken Burns + dissolves + overlays).

usage: python3 scripts/render.py shots.json START_FRAME END_FRAME out.mp4
Split long films into chunks (e.g. 4 x ~1000 frames), run them in parallel,
then join with scripts/finish.sh, which adds the original audio.
Images are read from <images_dir>/sNN.jpg.
"""
import os, sys, math, subprocess
import numpy as np
from PIL import Image
from common import load, path, ease, trim

cfg = load(sys.argv[1]); f0, f1, outp = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
W, H, FPS, TR = cfg['width'], cfg['height'], cfg['fps'], cfg.get('dissolve_frames', 8)
shots = cfg['shots']; N = len(shots)
S = [s['start_frame'] for s in shots]; END = cfg['end_frame']
# default camera moves (zoom0, zoom1, cx0, cx1, cy0, cy1), cycled when a shot sets none
DEF = [(1.00, 1.07, .50, .50, .50, .48), (1.08, 1.00, .50, .50, .48, .52), (1.06, 1.06, .46, .54, .50, .50),
       (1.00, 1.08, .50, .50, .52, .47), (1.07, 1.07, .54, .46, .50, .50), (1.08, 1.01, .50, .50, .46, .52)]
IMG, SUB, CARD = {}, {}, {}
ov = path(cfg, cfg['overlays_dir'])
for s in shots:
    k = s['shot']
    IMG[k] = trim(Image.open(path(cfg, cfg['images_dir'], f's{k:02d}.jpg')).convert('RGB'), s)
    if os.path.exists(os.path.join(ov, f'sub{k:02d}.png')): SUB[k] = Image.open(os.path.join(ov, f'sub{k:02d}.png'))
    if s.get('card'): CARD[k] = Image.open(os.path.join(ov, f'card{k:02d}.png'))
ET = cfg.get('end_title'); TITLE = Image.open(os.path.join(ov, 'title.png')) if ET else None


def rng(i): return S[i], (S[i + 1] if i + 1 < N else END)


def fade(img, a):
    arr = np.asarray(img).copy(); arr[..., 3] = (arr[..., 3].astype(float) * a).astype(np.uint8)
    return Image.fromarray(arr)


def frame(i, f):
    s = shots[i]; k = s['shot']; a, b = rng(i)
    e = ease((f - a) / max(b - a - 1, 1))
    z0, z1, cx0, cx1, cy0, cy1 = s.get('move') or DEF[k % len(DEF)]
    im = IMG[k]; iw, ih = im.size
    kk = max(W / iw, H / ih) * (z0 + (z1 - z0) * e)
    cx, cy = (cx0 + (cx1 - cx0) * e) * iw, (cy0 + (cy1 - cy0) * e) * ih
    hw, hh = W / 2 / kk, H / 2 / kk
    cx = min(max(cx, hw), iw - hw); cy = min(max(cy, hh), ih - hh)
    if s.get('shake') and f - a < 20:
        amp = (1 - (f - a) / 20) * 6 / kk; cx += amp * math.sin(f * 2.1); cy += amp * math.cos(f * 1.7)
    inv = 1 / kk
    out = im.transform((W, H), Image.AFFINE, (inv, 0, cx - W / 2 * inv, 0, inv, cy - H / 2 * inv),
                       resample=Image.BICUBIC).convert('RGBA')
    if k in CARD:  # card slides/fades in shortly after the shot starts
        p = ease((f - a - (3 if s['cut_in'] == 'cut' else 9)) / 12)
        if p > 0:
            c = fade(CARD[k], p)
            if p < 1: c = c.transform(c.size, Image.AFFINE, (1, 0, 0, 0, 1, int(14 * (1 - p))))
            out.alpha_composite(c)
    if ET and k == ET['shot']:
        p = ease((f - a - 10) / 20)
        if p > 0: out.alpha_composite(fade(TITLE, p))
    if k in SUB: out.alpha_composite(SUB[k])
    return np.asarray(out.convert('RGB')).astype(np.float32)


def shot_index(f):
    i = 0
    while i + 1 < N and f >= S[i + 1]: i += 1
    return i


enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                        '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17',
                        '-pix_fmt', 'yuv420p', '-g', '60', outp], stdin=subprocess.PIPE)
for f in range(f0, f1):
    i = shot_index(f); a, _ = rng(i)
    if i > 0 and shots[i]['cut_in'] == 'dissolve' and f < a + TR:
        w = ease((f - a + 1) / (TR + 1)); px = (1 - w) * frame(i - 1, f) + w * frame(i, f)
    else:
        px = frame(i, f)
    enc.stdin.write(np.clip(px, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print('done', outp, f0, f1)
