"""Render transparent 1080x1920 PNG overlays from shots.json:
subtitle boxes (subNN.png), label cards (cardNN.png) and the end title (title.png).

usage: python3 scripts/make_overlays.py examples/chamadevi/shots.json
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
from common import load, path, font

cfg = load(sys.argv[1])
W, H = cfg['width'], cfg['height']
out = path(cfg, cfg['overlays_dir']); os.makedirs(out, exist_ok=True)
FS, FT, FC = font('Kanit-Medium', 44), font('Kanit-SemiBold', 58), font('Sarabun-Regular', 27)
d0 = ImageDraw.Draw(Image.new('L', (10, 10)))

SUB_Y, LINE_H = 1208, 66          # subtitle box centre and line height
BOX = (40, 30, 20, 200)           # subtitle box colour (dark brown, ~80% opaque)
TEXT = (250, 246, 236, 255)
CARD_Y = 320                      # label card centre
TILTS = [-1.6, 1.2, -1.0, 1.5]

for s in cfg['shots']:
    k, lines = s['shot'], s.get('subtitle') or []
    if lines:
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        bw = max(d.textlength(l, font=FS) for l in lines) + 80
        if bw > W - 20:
            print(f'warning: shot {k} subtitle is {bw:.0f}px wide, split it into two lines')
        bh = 100 if len(lines) == 1 else 34 + LINE_H * len(lines) + 10
        x0, y0 = (W - bw) / 2, SUB_Y - bh / 2
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=20, fill=BOX)
        ty = SUB_Y - len(lines) * LINE_H / 2
        for i, l in enumerate(lines):
            d.text((W / 2, ty + i * LINE_H + LINE_H / 2), l, font=FS, fill=TEXT, anchor='mm')
        im.save(os.path.join(out, f'sub{k:02d}.png'))

cards = [s for s in cfg['shots'] if s.get('card')]
for i, s in enumerate(cards):
    t, sub = s['card']['title'], s['card'].get('subtitle', '')
    cw = int(max(d0.textlength(t, font=FT), d0.textlength(sub, font=FC)) + 90); ch = 170
    c = Image.new('RGBA', (cw + 60, ch + 60), (0, 0, 0, 0))
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([34, 38, 34 + cw, 38 + ch], fill=(0, 0, 0, 90))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(c)
    d.rectangle([30, 30, 30 + cw, 30 + ch], fill=(240, 234, 214, 255))
    d.rectangle([30, 30 + ch - 9, 30 + cw, 30 + ch], fill=(178, 52, 40, 255))
    d.text((30 + cw / 2, 92), t, font=FT, fill=(40, 32, 26, 255), anchor='mm')
    d.text((30 + cw / 2, 152), sub, font=FC, fill=(80, 70, 60, 255), anchor='mm')
    c = c.rotate(TILTS[i % len(TILTS)], resample=Image.BICUBIC, expand=True)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    im.alpha_composite(c, (int((W - c.width) / 2), int(CARD_Y - c.height / 2)))
    im.save(os.path.join(out, f'card{s["shot"]:02d}.png'))

et = cfg.get('end_title')
if et:
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle([200, 1120, 880, 1400], radius=40, fill=(250, 240, 215, 150))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    d.text((W / 2, 1225), et['title'], font=font('Kanit-SemiBold', 150), fill=(70, 40, 22, 255), anchor='mm')
    d.text((W / 2, 1352), et.get('subtitle', ''), font=font('Kanit-Medium', 34), fill=(110, 60, 35, 255), anchor='mm')
    im.save(os.path.join(out, 'title.png'))
print('overlays ->', out)
