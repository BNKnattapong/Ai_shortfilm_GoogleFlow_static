"""Storyboard pages (A4 landscape, 300 dpi, 12 shots per page) + one PDF.

usage: python3 scripts/storyboard.py shots.json out_dir
"""
import os, sys
from PIL import Image, ImageDraw
from common import load, path, font, trim, cover

cfg = load(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
fH, fHs = font('Kanit-SemiBold', 64), font('Kanit-Medium', 34)
fN, fT, fS, fC = font('Kanit-SemiBold', 38), font('Kanit-Medium', 26), font('Kanit-Medium', 29), font('Sarabun-Regular', 26)
d0 = ImageDraw.Draw(Image.new('RGB', (10, 10)))


def wrap(t, f, w):
    lines, cur = [], ''
    for word in t.split(' '):
        c = (cur + ' ' + word).strip()
        if d0.textlength(c, font=f) <= w: cur = c; continue
        if cur: lines.append(cur)
        cur = word
        while d0.textlength(cur, font=f) > w:
            i = len(cur)
            while d0.textlength(cur[:i], font=f) > w: i -= 1
            lines.append(cur[:i]); cur = cur[i:]
    if cur: lines.append(cur)
    return lines


PW, PH, IW, IH, GX, COLS = 3508, 2480, 460, 818, 60, 6
X0 = (PW - (COLS * IW + (COLS - 1) * GX)) // 2; Y0 = 200; RH = IH + 300
BG, INK, MUTE, RED = (246, 240, 226), (52, 36, 24), (120, 100, 80), (178, 52, 40)
shots = cfg['shots']; pages = [shots[i:i + 12] for i in range(0, len(shots), 12)]
dur = len(shots) and cfg['end_frame'] / cfg['fps']
imgs = []
for pi, pg in enumerate(pages):
    P = Image.new('RGB', (PW, PH), BG); d = ImageDraw.Draw(P)
    d.text((X0, 70), cfg['title'], font=fH, fill=INK, anchor='lm')
    d.text((PW - X0, 70), f"สตอรีบอร์ด · {cfg.get('series', '')} · 9:16 · {int(dur // 60)}:{int(dur % 60):02d} นาที · หน้า {pi + 1}/{len(pages)}",
           font=fHs, fill=MUTE, anchor='rm')
    d.line([(X0, 140), (PW - X0, 140)], fill=(210, 196, 170), width=3)
    for i, s in enumerate(pg):
        k = s['shot']; x = X0 + (i % COLS) * (IW + GX); y = Y0 + (i // COLS) * RH
        im = cover(trim(Image.open(path(cfg, cfg['images_dir'], f's{k:02d}.jpg')).convert('RGB'), s), IW, IH)
        d.rectangle([x - 3, y - 3, x + IW + 2, y + IH + 2], fill=(200, 186, 160)); P.paste(im, (x, y))
        d.rounded_rectangle([x + 12, y + 12, x + 104, y + 66], radius=12, fill=(40, 30, 20))
        d.text((x + 58, y + 39), f'{k:02d}', font=fN, fill=(250, 244, 230), anchor='mm')
        ty = y + IH + 16
        d.text((x, ty), f"{s['start']}  ·  {s['seconds']:.2f} วิ", font=fT, fill=MUTE); ty += 40
        for ln in wrap(' '.join(s.get('subtitle') or ['(ชื่อเรื่อง)']), fS, IW)[:3]: d.text((x, ty), ln, font=fS, fill=INK); ty += 40
        if s.get('card'):
            for ln in wrap(f"ป้าย: {s['card']['title']} / {s['card'].get('subtitle', '')}", fC, IW)[:2]: d.text((x, ty), ln, font=fC, fill=RED); ty += 34
        for ln in wrap('ภาพ: ' + s.get('scene', ''), fC, IW)[:2]: d.text((x, ty), ln, font=fC, fill=MUTE); ty += 34
    fn = os.path.join(out, f'storyboard_p{pi + 1}.png'); P.save(fn, optimize=True); imgs.append(P); print(fn)
imgs[0].save(os.path.join(out, 'storyboard.pdf'), save_all=True, append_images=imgs[1:], resolution=300)
