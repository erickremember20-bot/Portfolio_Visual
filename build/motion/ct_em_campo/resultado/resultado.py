#!/usr/bin/env python3
"""CT em Campo case, 07 · Resultado static (2320x1306, shown at 1160 wide).
Left: the numbers Erick reported (+63% time on the campaign page, buy click reached 27% faster) and the template reuse.
Right: the real wireframe (project Figma, page 'Landing VIP — Wireframe', frame 11:20) next to the final page.
Usage: resultado.py <wireframe_desktop.png> <out.png> [en]"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
L = os.path.join(HERE, '..', 'L')
F = '/root/.fonts/'
W, H = 2320, 1100
EN = len(sys.argv) > 3 and sys.argv[3] == 'en'

def font(n, s): return ImageFont.truetype(F + n, s)

# background: same navy as the other case statics (radial blue glow, top right), with fine grain
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
base = np.array([8, 18, 52], np.float32)
glow = np.exp(-(((x - 1700) / 1100) ** 2 + ((y - 120) / 700) ** 2))
glow2 = np.exp(-(((x - 300) / 900) ** 2 + ((y - 1300) / 500) ** 2))
img = base[None, None] * (1 - 0.45 * (y / H))[..., None]
img += np.array([14, 34, 140], np.float32)[None, None] * glow[..., None]
img += np.array([4, 10, 40], np.float32)[None, None] * glow2[..., None]
img += np.random.default_rng(7).normal(0, 2.2, (H, W, 1))
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')

def card(src, w, radius=28):
    s = Image.open(src).convert('RGBA')
    h = round(s.height * w / s.width)
    s = s.resize((w, h), Image.LANCZOS)
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    s.putalpha(m)
    return s

def shadow(c, blur=40, off=(0, 28), alpha=150):
    sh = Image.new('RGBA', (c.width + blur * 4, c.height + blur * 4), (0, 0, 0, 0))
    a = Image.new('L', c.size, alpha)
    a = Image.composite(a, Image.new('L', c.size, 0), c.split()[3])
    sh.paste((2, 6, 24, 255), (blur * 2, blur * 2), a)
    return sh.filter(ImageFilter.GaussianBlur(blur)), (off[0] - blur * 2, off[1] - blur * 2)

CW, GAP = 630, 64
wf = card(sys.argv[1], CW, 20)
fn = card(os.path.join(L, 'desktop.png'), CW, 20)
TOP = (H - max(wf.height, fn.height)) // 2 + 28
pos_wf, pos_fn = (896, TOP), (896 + CW + GAP, TOP)
for c, p in ((wf, pos_wf), (fn, pos_fn)):
    sh, o = shadow(c, 30, (0, 22), 140)
    im.alpha_composite(sh, (p[0] + o[0], p[1] + o[1]))
    im.alpha_composite(c, p)
# the same skeleton: section boundaries measured on both frames (header, VIP bar, hero, curation, community)
WF_Y = [98, 139, 747, 916, 1036]          # wireframe frame 11:20, 1400 wide
FN_Y = [137, 199, 1040, 1270, 1428]       # final page, 1960 wide
d = ImageDraw.Draw(im)
MUTED, WHITE, YEL = (168, 182, 222), (255, 255, 255), (255, 222, 0)
lab = font('Barlow-SemiBold.ttf', 30)
for a_, b_ in zip(WF_Y, FN_Y):
    y1 = pos_wf[1] + a_ * CW / 1400; y2 = pos_fn[1] + b_ * CW / 1960
    x1, x2 = pos_wf[0] + CW + 8, pos_fn[0] - 8
    n = 14
    for i in range(n):
        if i % 2: continue
        t0, t1 = i / n, (i + 1) / n
        d.line((x1 + (x2 - x1) * t0, y1 + (y2 - y1) * t0, x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1), fill=YEL, width=3)
    for (xx, yy) in ((x1, y1), (x2, y2)):
        d.ellipse((xx - 5, yy - 5, xx + 5, yy + 5), fill=YEL)
d.text((pos_wf[0], pos_wf[1] - 56), 'WIREFRAME · O ESQUELETO' if not EN else 'WIREFRAME · THE SKELETON', font=lab, fill=MUTED)
fh = fn.height
d.text((pos_fn[0], pos_wf[1] - 56), 'PÁGINA FINAL' if not EN else 'FINAL PAGE', font=lab, fill=MUTED)

# left column
X = 120
d.text((X, 96), 'RESULTADO' if not EN else 'RESULTS', font=font('Barlow-SemiBold.ttf', 32), fill=MUTED)
big = font('BarlowCondensed-ExtraBold.ttf', 200)
lbl = font('Barlow-Regular.ttf', 40)
sm_lbl = font('Barlow-Regular.ttf', 32)
def stat(y0, num, line1, line2):
    d.text((X - 6, y0), num, font=big, fill=WHITE)
    d.text((X, y0 + 222), line1, font=lbl, fill=WHITE)
    d.text((X, y0 + 276), line2, font=sm_lbl, fill=MUTED)
# Erick's numbers (Dec 2026): average time on the campaign page went up 63% (before: about 51 s);
# visitors who arrived already decided reached the buy click 27% faster (before: 42 s on average).
# Checkout happens on Netshoes' domain, outside the campaign analytics (Erick, Jan 2027): never say 'purchase'.
if not EN:
    stat(150, '+63%', 'mais tempo na página da campanha', 'média anterior: cerca de 51 s')
    stat(494, '27%', 'mais rápido até o clique de compra', 'quem já chegou decidido · antes, 42 s')
else:
    stat(150, '+63%', 'more time on the campaign page', 'previous average: about 51 s')
    stat(494, '27%', 'faster to the buy click', 'visitors who arrived decided · before, 42 s')
d.line((X, 866, X + 640, 866), fill=(60, 78, 140), width=2)
d.text((X, 896), 'O template virou padrão' if not EN else 'The template became the standard', font=font('Barlow-Bold.ttf', 44), fill=YEL)
sub = font('Barlow-Regular.ttf', 32)
lines = (['o mesmo esqueleto foi reaproveitado', 'em outras campanhas especiais do Canaltech'] if not EN else
         ['the same skeleton was reused in other', 'Canaltech special campaigns'])
for i, t in enumerate(lines):
    d.text((X, 960 + i * 46), t, font=sub, fill=MUTED)
im.convert('RGB').save(sys.argv[2], optimize=True)
print('ok', sys.argv[2])
