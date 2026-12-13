#!/usr/bin/env python3
"""One-colour logo set for the Home 'Brands & ecosystems' bar -> assets/home/logos/mono/.

PNG logos (assets/home/logos/logo-*.png, grayscale): white knocked out, ink recoloured to #39332e, trimmed.
Global brands: official marks from simple-icons (CC0-1.0, npm simple-icons@16.40.0), tight viewBox, same colour.
Run once after changing a source logo: python3 build/logos_mono.py <path to simple-icons/icons>
"""
import os, re, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'home', 'logos')
OUT = os.path.join(SRC, 'mono')
INK = (0x39, 0x33, 0x2e)
os.makedirs(OUT, exist_ok=True)

for n in ('magalu', 'canaltech', 'kabum', 'netshoes', 'motorola'):
    a = np.asarray(Image.open(os.path.join(SRC, 'logo-%s.png' % n)).convert('RGBA')).astype(np.float32)
    lum = a[..., :3].mean(-1)
    ink = (a[..., 3] / 255.0) * np.clip((232.0 - lum) / 70.0, 0, 1)   # light/white parts become transparent
    out = np.zeros(a.shape, np.uint8)
    out[..., 0], out[..., 1], out[..., 2] = INK
    out[..., 3] = np.round(ink * 255).astype(np.uint8)
    im = Image.fromarray(out, 'RGBA')
    im = im.crop(im.getbbox())
    im.save(os.path.join(OUT, n + '.png'), optimize=True)
    print(n, im.size)

if len(sys.argv) > 1:
    icons = sys.argv[1]
    # tight boxes measured with getBBox() in Chromium (x, y, w, h in the 24x24 icon space)
    BOX = {'apple': (2.225, 0, 19.55, 24.0), 'samsung': (0, 10.166, 24, 3.668),
           'google': (0.307, 0, 23.386, 24), 'nike': (0.0, 7.8, 24.0, 8.401)}
    for n, (x, y, w, h) in BOX.items():
        d = re.search(r' d="([^"]+)"', open(os.path.join(icons, n + '.svg'), encoding='utf-8').read()).group(1)
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%g %g %g %g" fill="#39332e">'
               '<!-- %s mark: simple-icons 16.40.0 (CC0-1.0) --><path d="%s"/></svg>\n') % (x, y, w, h, n, d)
        open(os.path.join(OUT, n + '.svg'), 'w', encoding='utf-8').write(svg)
        print(n, 'svg', round(w / h, 2))
