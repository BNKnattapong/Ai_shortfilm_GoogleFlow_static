"""Shared helpers: config loading, fonts, image trimming and cover-fit."""
import json, math, os
import numpy as np
from PIL import Image, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, 'fonts')


def load(cfg_path):
    with open(cfg_path, encoding='utf-8') as f:
        cfg = json.load(f)
    cfg['_dir'] = os.path.dirname(os.path.abspath(cfg_path))
    return cfg


def path(cfg, *p):
    return os.path.join(cfg['_dir'], *p)


def font(name, size):
    """name: Kanit-Medium, Kanit-SemiBold, Sarabun-Regular (see tools/get_fonts.sh)."""
    return ImageFont.truetype(os.path.join(FONT_DIR, name + '.ttf'), size,
                              layout_engine=ImageFont.Layout.RAQM)


def ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * min(max(t, 0), 1))


def trim(im, shot=None):
    """Remove a flat paper border the image model sometimes adds.

    Only crops when at least 3 sides have a flat band, so an intentionally calm
    sky at the top is kept. A shot may also set crop_rows [top, bottom] (0-1).
    """
    if shot and shot.get('crop_rows'):
        w, h = im.size
        t, b = shot['crop_rows']
        return im.crop((0, int(h * t), w, int(h * b)))
    a = np.asarray(im.convert('RGB')).astype(float)
    h, w, _ = a.shape

    def side(lines, lim):
        edge = lines[:3].reshape(-1, 3).mean(0)
        for i in range(3, lim):
            if np.abs(lines[i].mean(0) - edge).max() > 22:
                return i + 4 if lines[:i].reshape(-1, 3).std(0).max() < 12 else 0
        return 0

    t = side(a, int(h * .13)); b = side(a[::-1], int(h * .13))
    l = side(a.transpose(1, 0, 2), int(w * .13)); r = side(a.transpose(1, 0, 2)[::-1], int(w * .13))
    if sum(1 for x in (t, b, l, r) if x) >= 3:
        im = im.crop((l, t, w - r, h - b))
    return im


def cover(im, W, H):
    iw, ih = im.size
    s = max(W / iw, H / ih)
    im = im.resize((round(iw * s), round(ih * s)), Image.LANCZOS)
    iw, ih = im.size
    return im.crop(((iw - W) // 2, (ih - H) // 2, (iw - W) // 2 + W, (ih - H) // 2 + H))
