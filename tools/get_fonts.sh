#!/usr/bin/env bash
# Fetch Kanit + Sarabun (SIL OFL, Cadson Demak) from npm @fontsource and build TTFs into fonts/.
# Needs: npm, python3 with fonttools + brotli  (pip install fonttools brotli)
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p fonts /tmp/_fonts; cd /tmp/_fonts
npm pack @fontsource/kanit @fontsource/sarabun >/dev/null
for t in *.tgz; do mkdir -p "${t%.tgz}"; tar xzf "$t" -C "${t%.tgz}"; done
python3 - "$OLDPWD/fonts" <<'E'
import sys, glob
from fontTools.ttLib import TTFont
from fontTools import merge
out = sys.argv[1]
def get(pkg, fam, w, sub):
    f = glob.glob(f'{pkg}*/package/files/{fam}-{sub}-{w}-normal.woff2')[0]
    t = TTFont(f); t.flavor = None; p = f'/tmp/_fonts/{fam}-{sub}-{w}.ttf'; t.save(p); return p
for fam, pkg, w, name in [('kanit','fontsource-kanit','500','Kanit-Medium'), ('kanit','fontsource-kanit','600','Kanit-SemiBold'),
                          ('sarabun','fontsource-sarabun','400','Sarabun-Regular')]:
    merge.Merger().merge([get(pkg, fam, w, 'thai'), get(pkg, fam, w, 'latin')]).save(f'{out}/{name}.ttf')
    print('fonts/' + name + '.ttf')
E
