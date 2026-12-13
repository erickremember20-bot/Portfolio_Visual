#!/usr/bin/env python3
"""One-colour logo set for the Home 'Brands & ecosystems' bar -> assets/home/logos/mono/.

PNG logos (assets/home/logos/logo-*.png, grayscale): white knocked out, ink recoloured to #39332e, trimmed.
JOVI: mono/jovi.svg is the official wordmark from the JOVI Y21 campaign Figma (component 'Logo / JOVI'),
without its blue box, paths recoloured to #39332e (made by hand, not by this script).
Only brands documented in the portfolio go in the bar (Erick, Jan 2027): no Apple, Samsung, Google, Nike or Motorola.
Run once after changing a source logo: python3 build/logos_mono.py
"""
import os, re, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'home', 'logos')
OUT = os.path.join(SRC, 'mono')
INK = (0x39, 0x33, 0x2e)
os.makedirs(OUT, exist_ok=True)

for n in ('magalu', 'canaltech', 'kabum', 'netshoes'):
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
