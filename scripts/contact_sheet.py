"""Contact sheet of all shot images (sNN.jpg), numbered, to check every image matches its shot before rendering.
usage: python3 scripts/contact_sheet.py examples/<ep>/images sheet.jpg [columns]"""
import sys, glob, os, re
from PIL import Image, ImageDraw

src, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8
files = sorted(glob.glob(os.path.join(src, "s[0-9][0-9].jpg")))
W, H = 160, 286
rows = (len(files) + cols - 1) // cols
c = Image.new("RGB", (W * cols, H * rows), "black"); d = ImageDraw.Draw(c)
for i, f in enumerate(files):
    k = int(re.search(r"s(\d\d)", f).group(1))
    x, y = (i % cols) * W, (i // cols) * H
    c.paste(Image.open(f).convert("RGB").resize((W, H)), (x, y))
    d.rectangle([x, y, x + 28, y + 18], fill="black"); d.text((x + 4, y + 3), str(k), fill="white")
c.save(out, quality=85)
print(out, len(files), "images")
