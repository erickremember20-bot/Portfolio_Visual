"""Nega Nagô case: "Do Figma ao ar" (Figma to live). 14 s seamless loop, 1920x1080, 30 fps.

The approved pixel robot (orange, from the JOVI LinkedIn post) as a programmer: yellow headset instead of the hard hat.
Everything on the screens is real:
  - Figma frame "1.2 Produto — Mobile 360" (file Nega_Nago_Final, node 415:514), exported at 3x via the MCP;
    layer names and selection sizes from the same frame.
  - the built page = neganago.com product page captured at 360 px, DPR 3 (cap.js);
  - the CSS lines = the site's own rules (cap.js reads them from the stylesheet);
  - the QA = a real Figma-vs-code measurement (24/24 values match, cap.js) and a real pixel difference
    between the Figma export and the capture;
  - the tap = a real click on "Long Bob" (the total goes to R$ 340,00). Never clicks Zap.

Story:
 0.0-2.1   the robot stands under the Figma frame; MCP get_design_context; its eyes scan the frame, layer by layer
 2.1-3.3   it walks to the middle, sits, opens the laptop
 3.3-7.8   four blocks, one by one: the block is selected in Figma, a copy lifts off, breaks into pixels and enters
           the laptop; the robot types the block's real CSS; the rendered block comes out of pixels and lands in the page
 7.9-10.5  QA: the robot walks to the page with a magnifier; the Figma frame lies over the code, the difference goes
           black; the measured values check in, one by one (24/24)
10.5-12.9  live: neganago.com; the page becomes the phone; a real tap updates the total
12.4-14.0  the phone returns, the page dissolves back into pixels, the robot walks back to Figma (last frame == first)

usage: python3 build_nega.py CAPTURE_DIR OUT.mp4 [en]
"""
import cv2, numpy as np, sys, math, subprocess, json, os
from PIL import Image, ImageDraw, ImageFont

C = sys.argv[1]; OUT = sys.argv[2]; EN = len(sys.argv) > 3 and sys.argv[3] == 'en'
FPS, T = 30, 14.0
OW, OH = 1920, 1080
SS = 1.5
WW, WH = int(OW * SS), int(OH * SS)
J = json.load(open(os.path.join(C, 'j.json')))
FONT = '/root/.fonts/'
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf'
MONOB = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def sm(u): u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10)
def seg(t, a, b): return clamp((t - a) / (b - a))
def out_back(u, s=1.35):
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1
def lerp(a, b, u): return a + (b - a) * u
def L(n): im = cv2.imread(os.path.join(C, n + '.png')); assert im is not None, n; return im.astype(np.float32)

# ------------------------------------------------------------------ colours (BGR)
ORANGE = (87, 118, 213)          # robot #D57657 (approved post)
YELLOW = (51, 193, 242)          # #F2C133
INK = (35, 33, 35)
EYE = (250, 247, 247)
CREAM = (231, 238, 248)
MUTED = (150, 165, 182)
MINT = (163, 217, 87)            # #57D9A3 measurement pass
SEL = (255, 153, 13)             # selection blue #0D99FF
EDITOR = (24, 26, 33)            # #211A18
PREV = (234, 239, 244)           # #F4EFEA preview canvas
CANVAS = (229, 231, 233)

# ------------------------------------------------------------------ real material
FIG = L('figma')                                  # 1080 x 2757 (360 x 919 css, 3x)
SITE = L('site1')[:FIG.shape[0]]                  # capture, Chanel selected (as in the Figma frame)
PH1, PH2 = L('phone1'), L('phone2')               # 1080 x 2340
DIFF = np.clip(np.abs(FIG - SITE).sum(2, keepdims=True) * .9, 0, 255).repeat(3, 2)

# ------------------------------------------------------------------ helpers
_rr = {}
def rrect(w, h, r):
    key = (w, h, int(r))
    if key not in _rr:
        ss = 4; m = np.zeros((h * ss, w * ss), np.uint8); R = max(1, int(r * ss))
        R = min(R, h * ss // 2, w * ss // 2)
        cv2.rectangle(m, (R, 0), (w * ss - R - 1, h * ss - 1), 255, -1)
        cv2.rectangle(m, (0, R), (w * ss - 1, h * ss - R - 1), 255, -1)
        for cx, cy in [(R, R), (w * ss - R - 1, R), (R, h * ss - R - 1), (w * ss - R - 1, h * ss - R - 1)]:
            cv2.circle(m, (cx, cy), R, 255, -1, cv2.LINE_AA)
        if len(_rr) > 300: _rr.clear()
        _rr[key] = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    return _rr[key]

def paste(img, x, y, rgb, a):
    h, w = a.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    sx, sy = x0 - x, y0 - y
    aa = a[sy:sy + y1 - y0, sx:sx + x1 - x0]
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - aa) + rgb[sy:sy + y1 - y0, sx:sx + x1 - x0] * aa

def fill(img, x, y, w, h, col, a=1.0, r=0):
    """rect in frame px"""
    W_, H_ = max(1, int(round(w * SS))), max(1, int(round(h * SS)))
    c = np.empty((H_, W_, 3), np.float32); c[:] = col
    m = rrect(W_, H_, r * SS) if r else np.ones((H_, W_, 1), np.float32)
    paste(img, x * SS, y * SS, c, m * a)

def soft_shadow(img, x, y, w, h, r, lift, k=1.0):
    """world px. shadow grows with lift (0..1)"""
    if k <= 0: return
    blur = (10 + 46 * lift) * SS; dy = (6 + 34 * lift) * SS; alpha = (.30 + .30 * lift) * k
    pad = int(blur * 3); w, h = int(w), int(h)
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    m[pad:pad + h, pad:pad + w] = rrect(w, h, r)[..., 0]
    m = cv2.GaussianBlur(m, (0, 0), blur)[..., None]
    X, Y = int(x) - pad, int(y + dy) - pad
    x0, y0, x1, y1 = max(0, X), max(0, Y), min(img.shape[1], X + m.shape[1]), min(img.shape[0], Y + m.shape[0])
    if x1 <= x0 or y1 <= y0: return
    img[y0:y1, x0:x1] *= (1 - alpha * m[y0 - Y:y1 - Y, x0 - X:x1 - X])

_txt = {}
def text(s, size, color, font='Barlow-SemiBold.ttf'):
    key = (s, size, color, font)
    if key not in _txt:
        f = ImageFont.truetype(font if font.startswith('/') else FONT + font, int(size * SS))
        bb = f.getbbox(s); w = max(4, bb[2] + 8); h = int(size * SS * 1.45)
        im = Image.new('L', (w, h), 0); ImageDraw.Draw(im).text((0, 0), s, font=f, fill=255)
        a = np.asarray(im, np.float32)[..., None] / 255
        rgb = np.empty((h, w, 3), np.float32); rgb[:] = color
        if len(_txt) > 2000: _txt.clear()
        _txt[key] = (rgb, a)
    return _txt[key]

def put_text(img, s, x, y, size, color, alpha=1.0, font='Barlow-SemiBold.ttf', anchor='l'):
    if alpha <= 0 or not s: return 0
    rgb, a = text(s, size, color, font)
    w = a.shape[1]
    X = x * SS - (w if anchor == 'r' else w / 2 if anchor == 'c' else 0)
    paste(img, X, y * SS, rgb, a * alpha)
    return w / SS

def pixelate(im, f):
    """the code motif: an image broken into square pixels of f world px"""
    if f <= 1.5: return im
    h, w = im.shape[:2]
    sw, sh = max(1, int(w / f)), max(1, int(h / f))
    return cv2.resize(cv2.resize(im, (sw, sh), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_NEAREST)

# ------------------------------------------------------------------ background: warm dark studio (case palette) + grain
def make_bg():
    yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    r = np.sqrt(((xx - WW * .5) / WW) ** 2 * 1.2 + ((yy - WH * .42) / WH) ** 2)
    c0 = np.array([24, 40, 78], np.float32); c1 = np.array([8, 12, 24], np.float32)
    u = np.clip(r * 1.5, 0, 1)[..., None]
    img = c0 * (1 - u) + c1 * u
    # floor glow under the robot's path
    fl = np.exp(-((yy - 1000 * SS) / (60 * SS)) ** 2)[..., None] * np.array([10, 20, 40], np.float32)
    img += fl
    img += np.random.default_rng(7).normal(0, 2.2, img.shape).astype(np.float32)
    return img
BG = make_bg()

# ------------------------------------------------------------------ layout (frame px)
WY, WHh = 66, 736                                  # windows top / height
FWX, CWX, WWd = 78, 1122, 720                      # Figma window x, code window x, width
TB = 40                                            # title bar
K = 0.66                                           # css px -> frame px for both pages
FX, FY = FWX + 200 + (520 - 360 * K) / 2, WY + TB + 50          # Figma frame origin
EDW = 340                                          # editor width
PX, PY = CWX + EDW + (380 - 360 * K) / 2, FY       # preview page origin
FLOOR = 1014
XA, XC, XP = FX + 180 * K, 960.0, PX + 180 * K     # robot stations: under Figma, middle, under the page
PAGE_H = 919

# blocks: css rows of the page, plus the real Figma layer(s) selected for each (bbox and size badge)
BLK = [dict(r=(0, 64), sel=(0, 0, 360, 64), layers=[1], code=[
            ('.barra__in {', 0), ('padding: 16px var(--gut);', 1), ('display: flex;', 1), ('}', 0)]),
       dict(r=(64, 297), sel=(0, 64, 360, 225), layers=[3, 5], code=[
            ('.pdp {', 0), ('display: flex; gap: 16px;', 1), ('}', 0),
            ('.pdp__foto {', 0), ('aspect-ratio: 328 / 140;', 1), ('border-radius: 8px;', 1), ('}', 0)]),
       dict(r=(297, 769), sel=(16, 305, 328, 456), layers=[6, 7], code=[
            ('.opt {', 0), ('gap: 12px; padding: 12px;', 1), ('border-radius: 10px;', 1), ('background: var(--cartao);', 1), ('}', 0)]),
       dict(r=(769, 919), sel=(0, 777, 360, 142), layers=[8], code=[
            ('.btn {', 0), ('min-height: 51px;', 1), ('padding: 12px 16px;', 1), ('background: var(--terracota);', 1), ('}', 0)])]
B0, BD = 3.3, 1.1                                  # first block start, spacing
for i, b in enumerate(BLK):
    b['t'] = B0 + i * BD
    y0, y1 = b['r']
    b['fig'] = cv2.resize(FIG[y0 * 3:y1 * 3], (int(360 * K * SS), int((y1 - y0) * K * SS)), interpolation=cv2.INTER_AREA)
    b['site'] = cv2.resize(SITE[y0 * 3:y1 * 3], (int(360 * K * SS), int((y1 - y0) * K * SS)), interpolation=cv2.INTER_AREA)

FIGW = cv2.resize(FIG, (int(360 * K * SS), int(PAGE_H * K * SS)), interpolation=cv2.INTER_AREA)
SITEW = cv2.resize(SITE, FIGW.shape[1::-1], interpolation=cv2.INTER_AREA)
DIFFW = cv2.resize(DIFF, FIGW.shape[1::-1], interpolation=cv2.INTER_AREA)

LAYERS = ['1.2 Produto — Mobile 360', 'Topbar', 'PDP', 'pdp__media', 'pdp__info', 'H2', 'Option list', 'Addon', 'CTA wrap']
LDEPTH = [0, 1, 1, 2, 2, 3, 3, 3, 3]
LAYER_Y = [0, 0, 64, 64, 236, 236, 305, 713, 777]  # top of each layer (css), used by the scan

# ------------------------------------------------------------------ windows
def window(img, x, y, w, h, title, body_col):
    soft_shadow(img, x * SS, y * SS, w * SS, h * SS, 14 * SS, .55)
    fill(img, x, y, w, h, body_col, 1, 14)
    fill(img, x, y, w, TB, (246, 245, 244), 1, 14); fill(img, x, y + 20, w, TB - 20, (246, 245, 244))
    fill(img, x, y + TB - 1, w, 1, (222, 220, 218))
    for i, c in enumerate([(94, 95, 255), (46, 189, 254), (64, 200, 40)]):
        cv2.circle(img, (int((x + 22 + i * 20) * SS), int((y + 20) * SS)), int(6 * SS), c, -1, cv2.LINE_AA)
    put_text(img, title, x + w / 2, y + 9, 17, (120, 115, 112), 1, 'Barlow-SemiBold.ttf', 'c')

def figma_window(img, t, scan_y, sel_blk, sel_k):
    window(img, FWX, WY, WWd, WHh, 'Nega_Nago_Final  ·  06 · Protótipo final', CANVAS)
    # layers panel (real layer names)
    fill(img, FWX, WY + TB, 200, WHh - TB, (255, 255, 255)); fill(img, FWX + 200, WY + TB, 1, WHh - TB, (226, 226, 226))
    fill(img, FWX, WY + WHh - 14, 200, 14, (255, 255, 255))
    put_text(img, 'Layers' if EN else 'Camadas', FWX + 16, WY + TB + 14, 15, (60, 60, 60), 1, 'Barlow-SemiBold.ttf')
    for i, n in enumerate(LAYERS):
        ry = WY + TB + 46 + i * 30
        hi = 0.0
        if scan_y is not None and i > 0 and scan_y >= LAYER_Y[i]: hi = max(hi, .55)
        if sel_blk is not None and i in BLK[sel_blk]['layers']: hi = max(hi, sel_k)
        if hi > 0: fill(img, FWX + 6, ry - 3, 188, 26, (255, 236, 214), hi, 5)
        put_text(img, n, FWX + 18 + LDEPTH[i] * 12, ry, 15, (40, 40, 40) if i == 0 else (90, 90, 90), 1,
                 'Barlow-SemiBold.ttf' if i == 0 else 'Barlow-Regular.ttf')
    # frame + label
    put_text(img, '1.2 Produto — Mobile 360', FX, FY - 24, 14, (130, 130, 130), 1, 'Barlow-Regular.ttf')
    soft_shadow(img, FX * SS, FY * SS, FIGW.shape[1], FIGW.shape[0], 2, .05, .5)
    paste(img, FX * SS, FY * SS, FIGW, np.ones(FIGW.shape[:2] + (1,), np.float32))
    if sel_blk is not None and sel_k > 0:
        x, y, w, h = BLK[sel_blk]['sel']
        X0, Y0, X1, Y1 = FX + x * K, FY + y * K, FX + (x + w) * K, FY + (y + h) * K
        ov = img.copy()
        cv2.rectangle(ov, (int(X0 * SS), int(Y0 * SS)), (int(X1 * SS), int(Y1 * SS)), SEL, int(2 * SS))
        for hx, hy in [(X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1)]:
            cv2.rectangle(ov, (int((hx - 4) * SS), int((hy - 4) * SS)), (int((hx + 4) * SS), int((hy + 4) * SS)), (255, 255, 255), -1)
            cv2.rectangle(ov, (int((hx - 4) * SS), int((hy - 4) * SS)), (int((hx + 4) * SS), int((hy + 4) * SS)), SEL, int(1.2 * SS))
        img[:] = img * (1 - sel_k) + ov * sel_k
        badge = '%d × %d' % (w, h)
        bw = text(badge, 14, (255, 255, 255), 'Barlow-SemiBold.ttf')[1].shape[1] / SS + 12
        fill(img, (X0 + X1) / 2 - bw / 2, Y1 + 6, bw, 22, SEL, sel_k, 4)
        put_text(img, badge, (X0 + X1) / 2, Y1 + 8, 14, (255, 255, 255), sel_k, 'Barlow-SemiBold.ttf', 'c')

# ------------------------------------------------------------------ code
def code_color(s, ind):
    if ind == 0: return (122, 200, 245)          # selector, warm yellow
    return (205, 214, 226)

def draw_code_line(img, x, y, s, ind, n, alpha):
    """n = characters shown; syntax: property muted-blue, values cream, var(--x) terracota-light"""
    if alpha <= 0 or n <= 0: return
    s = s[:n]; fx = x + ind * 20
    if ind == 0 or ':' not in s:
        put_text(img, s, fx, y, 15, code_color(s, ind), alpha, MONO); return
    for part in s.split(';'):
        if not part.strip(): continue
        if ':' in part:
            p, v = part.split(':', 1)
            fx += put_text(img, p.strip() + ':', fx, y, 15, (226, 180, 140), alpha, MONO) + 9
            col = (128, 160, 240) if 'var(' in v else (205, 214, 226)
            fx += put_text(img, v.strip() + ';', fx, y, 15, col, alpha, MONO) + 9
        else:
            fx += put_text(img, part.strip(), fx, y, 15, (205, 214, 226), alpha, MONO)

def typed(t, a, b, s): return int(len(s) * clamp((t - a) / (b - a))) if t > a else 0

QA = [('QA · Figma × ' + ('code' if EN else 'código'), None),
      ('✓ .opt         328 × 72', 0), ('✓ .opt-lista   gap 8', 1), ('✓ .opt         padding 12', None),
      ('✓ #p-cta       328 × 51', 2), ('✓ .rodape      padding 12 16', None),
      ('24/24 ' + ('values match Figma' if EN else 'medidas iguais ao Figma'), None)]
QA0 = 9.0

def code_window(img, t, url_n, out_k):
    window(img, CWX, WY, WWd, WHh, '', PREV)
    # URL field
    fill(img, CWX + 120, WY + 8, 480, 24, (233, 231, 229), 1, 7)
    if url_n > 0: put_text(img, 'neganago.com'[:url_n], CWX + 360, WY + 10, 16, (60, 56, 54), 1, 'Barlow-SemiBold.ttf', 'c')
    # editor
    fill(img, CWX, WY + TB, EDW, WHh - TB, EDITOR); fill(img, CWX, WY + WHh - 14, EDW, 14, EDITOR, 1, 0)
    ex, ey = CWX + 20, WY + TB + 16
    put_text(img, 'produto.css', ex, ey, 14, MUTED, 1, MONO)
    fill(img, CWX, ey + 26, EDW, 1, (52, 48, 46))
    # MCP command
    cmd = 'get_design_context'
    a_cmd = (1 - out_k)
    if t > .6:
        put_text(img, 'MCP ›', ex, ey + 40, 15, (128, 160, 240), a_cmd, MONOB)
        put_text(img, cmd[:typed(t, .65, 1.15, cmd)], ex + 58, ey + 40, 15, CREAM, a_cmd, MONO)
        arg = '1.2 Produto — Mobile 360'
        put_text(img, arg[:typed(t, 1.1, 1.45, arg)], ex + 58, ey + 62, 14, MUTED, a_cmd, MONO)
        if t > 2.05: put_text(img, '✓', ex + 290, ey + 40, 16, MINT, a_cmd * seg(t, 2.05, 2.2), 'Barlow-SemiBold.ttf')
    # CSS, typed block by block; scrolls away for the QA log
    scroll = 260 * sm(seg(t, 8.6, 9.1))
    a_css = (1 - sm(seg(t, 8.7, 9.0))) * (1 - out_k)
    y = ey + 100 - scroll
    for b in BLK:
        a0 = b['t'] + .42; tot = sum(len(s) for s, _ in b['code']); span = .5; acc = 0
        for s, ind in b['code']:
            n = 0
            if t > a0: n = int(clamp((t - a0) / span * tot - acc, 0, len(s)))
            if n > 0 and y > ey + 84: draw_code_line(img, ex, y, s, ind, n, a_css)
            acc += len(s); y += 22
        y += 6
    # QA log (real measurement)
    a_qa = sm(seg(t, 8.95, 9.15)) * (1 - sm(seg(t, 12.45, 12.8)))
    if a_qa > 0:
        for i, (s, _) in enumerate(QA):
            a0 = QA0 + .1 + i * .2
            n = typed(t, a0, a0 + .25, s)
            yy = ey + 100 + i * 30 + (8 if i == len(QA) - 1 else 0)
            if i == 0: put_text(img, s[:n], ex, yy, 15, MUTED, a_qa, MONOB); continue
            if i == len(QA) - 1:
                put_text(img, s[:n], ex, yy, 16, MINT, a_qa, MONOB); continue
            if n > 0:
                put_text(img, s[:1], ex, yy, 15, MINT, a_qa, MONOB)
                put_text(img, s[1:n], ex + 12, yy, 15, (205, 214, 226), a_qa, MONO)

# ------------------------------------------------------------------ the robot (approved pixel robot, programmer version)
U = 13.0                                          # frame px per robot pixel unit
def R(img, x0, y0, c0, r0, c1, r1, col, a=1.0):
    """robot-grid rect: columns c0..c1, rows r0..r1, relative to origin (x0,y0) in frame px"""
    X0, Y0 = int(round((x0 + c0 * U) * SS)), int(round((y0 + r0 * U) * SS))
    X1, Y1 = int(round((x0 + c1 * U) * SS)), int(round((y0 + r1 * U) * SS))
    if a >= 1: cv2.rectangle(img, (X0, Y0), (X1 - 1, Y1 - 1), col, -1)
    else:
        ov = img[max(0, Y0):Y1, max(0, X0):X1]
        ov[:] = ov * (1 - a) + np.array(col, np.float32) * a

def robot(img, x, t, st):
    """x = centre (frame px); st: walk (phase or None), sit (0..1), look (dx,dy), blink (0..1), type (phase or None),
    hop (0..1), mag (0..1 magnifier raised), laptop (0..1)"""
    sit = st.get('sit', 0.0); hop = st.get('hop', 0.0)
    walk = st.get('walk'); lx, ly = st.get('look', (0, 0))
    bob = 0.0
    if walk is not None: bob = -abs(math.sin(walk * math.pi)) * .45
    jump = -math.sin(hop * math.pi) * 5.0 if hop > 0 else 0
    sq = 1.0
    y_feet = FLOOR
    oy = y_feet - 10 * U + (bob + jump + sit * 2.2) * U       # body top (row 0)
    ox = x - 6 * U
    # ground shadow
    sw = (150 - 40 * (-jump / 5.0)) * SS
    m = np.zeros((int(40 * SS), int(sw + 60 * SS)), np.float32)
    cv2.ellipse(m, (m.shape[1] // 2, m.shape[0] // 2), (int(sw / 2), int(7 * SS)), 0, 0, 360, 1, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 5 * SS)[..., None]
    paste(img, x * SS - m.shape[1] / 2, (y_feet + 2) * SS - m.shape[0] / 2, np.zeros(m.shape[:2] + (3,), np.float32), m * .5)
    # legs (two pairs alternate while walking)
    if sit < .5:
        for i, c in enumerate([1, 3, 8, 10]):
            lift = 0.0
            if walk is not None:
                ph = math.sin(walk * math.pi + (0 if i in (0, 2) else math.pi))
                lift = max(0, ph) * .9
            R(img, ox, oy, c, 7.5 - lift * .2, c + 1, 10 - lift - (bob if walk is not None else 0) * 0, ORANGE)
    # body
    R(img, ox, oy, 0, 0, 12, 7.5, ORANGE)
    # arms: nubs at rows 3.75..5.75; typing alternates, magnifier raises the right arm
    tp = st.get('type')
    la = ra = 0.0
    if tp is not None: la, ra = max(0, math.sin(tp * math.pi)) * .7, max(0, -math.sin(tp * math.pi)) * .7
    if st.get('wave', 0) > 0: ra = st['wave']
    R(img, ox, oy, -2, 3.75 - la, 0, 5.75 - la, ORANGE)
    R(img, ox, oy, 12, 3.75 - ra, 14, 5.75 - ra, ORANGE)
    # eyes
    bl = st.get('blink', 0.0)
    eh = 2.25 * (1 - .85 * bl)
    ec = 1.5 + (2.25 - eh) / 2
    R(img, ox, oy, 2 + lx, ec + ly, 3 + lx, ec + eh + ly, EYE)
    R(img, ox, oy, 9 + lx, ec + ly, 10 + lx, ec + eh + ly, EYE)
    # headset: band over the head, yellow ear cups, mic boom
    R(img, ox, oy, .5, -1.4, 11.5, -.6, INK)
    R(img, ox, oy, -.4, -.9, .6, 1.0, INK); R(img, ox, oy, 11.4, -.9, 12.4, 1.0, INK)
    R(img, ox, oy, -1.1, .6, .7, 3.2, YELLOW); R(img, ox, oy, 11.3, .6, 13.1, 3.2, YELLOW)
    R(img, ox, oy, .7, 3.0, 2.6, 3.4, INK); R(img, ox, oy, 2.4, 2.8, 3.2, 3.6, YELLOW)
    # laptop (programmer): seen from behind, '</>' on the lid
    lk = st.get('laptop', 0.0)
    if lk > 0:
        s = out_back(lk)
        cx_, by = x, y_feet
        w_, h_ = 13 * U * s, 2.7 * U * s
        lx0, ly0 = cx_ - w_ / 2, by - h_ - .7 * U * s
        fill(img, lx0, ly0, w_, h_, (46, 42, 40), clamp(lk * 3))
        fill(img, lx0, ly0, w_, max(1, .25 * U * s), (82, 76, 72), clamp(lk * 3))
        fill(img, cx_ - 7.5 * U * s, by - .7 * U * s, 15 * U * s, .7 * U * s, (70, 64, 60), clamp(lk * 3))
        glow = st.get('lglow', 0.0)
        if s > .5:
            gc = tuple(lerp(c, 255, .25 * glow) for c in YELLOW)
            put_text(img, '</>', cx_, ly0 + h_ * .12, 22 * s, gc, clamp(lk * 3), MONOB, 'c')
        if tp is not None:                    # typing throws code bits (pixels) out of the laptop
            for k in range(12):
                ph = (tp * .045 + k / 12) % 1
                bx = cx_ + ((k * 37) % 11 - 5) * U * .9 + math.sin(k * 2.3 + ph * 3) * U * .4
                byy = ly0 - ph * 4.2 * U
                col = [YELLOW, (240, 200, 128), CREAM][k % 3]
                fill(img, bx - .45 * U, byy - .45 * U, .9 * U, .9 * U, col, (1 - ph) * .9 * clamp(lk * 3))
    # magnifier (QA)
    mg = st.get('mag', 0.0)
    if mg > 0:
        hx, hy = ox + 14 * U, oy + (4.5 - 2.6 * mg) * U
        cxm, cym = hx + 2.4 * U, hy - 2.4 * U
        ov = img.copy()
        cv2.line(ov, (int(hx * SS), int(hy * SS)), (int((cxm - 1.2 * U) * SS), int((cym + 1.2 * U) * SS)), INK, int(.9 * U * SS))
        cv2.circle(ov, (int(cxm * SS), int(cym * SS)), int(2.0 * U * SS), (238, 232, 226), -1, cv2.LINE_AA)
        cv2.circle(ov, (int(cxm * SS), int(cym * SS)), int(2.0 * U * SS), INK, int(.7 * U * SS), cv2.LINE_AA)
        cv2.circle(ov, (int((cxm - .6 * U) * SS), int((cym - .6 * U) * SS)), int(.45 * U * SS), (255, 255, 255), -1, cv2.LINE_AA)
        a = clamp(mg * 2)
        img[:] = img * (1 - a) + ov * a
    return oy

# robot path over time: (t, x)
RX = [(0, XA), (2.15, XA), (2.95, XC), (7.95, XC), (9.0, XP), (12.4, XP), (13.85, XA), (14, XA)]
def robot_x(t):
    for a, b in zip(RX, RX[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            if a[1] == b[1]: return a[1], None
            e = sm(u) * .25 + u * .75                       # nearly constant pace, soft start/stop
            dist = abs(b[1] - a[1]); steps = max(2, round(dist / 70))
            return lerp(a[1], b[1], e), e * steps * 1.0
    return XA, None

def robot_state(t):
    x, walk = robot_x(t)
    st = dict(walk=walk)
    d = 0
    if walk is not None:
        for a, b in zip(RX, RX[1:]):
            if a[0] <= t <= b[0]: d = 1 if b[1] > a[1] else -1
    look = (.5 * d, 0)
    if t < 2.15:                                   # reading the Figma frame: eyes up, following the scan
        k = sm(seg(t, .5, .8)) * (1 - sm(seg(t, 2.0, 2.15)))
        look = (0, -.7 * k)
    sitk = sm(seg(t, 2.95, 3.15)) * (1 - sm(seg(t, 7.8, 7.95)))
    st['sit'] = sitk
    st['laptop'] = clamp(seg(t, 3.0, 3.3)) * (1 - seg(t, 7.75, 7.92))
    for b in BLK:
        if b['t'] + .4 <= t <= b['t'] + .95:
            st['type'] = (t - b['t']) * 14
            st['lglow'] = 1.0
        if b['t'] + .1 <= t <= b['t'] + .45: look = (-.5, -.3)          # watching the block arrive
        if b['t'] + .8 <= t <= b['t'] + 1.15: look = (.5, -.3)          # watching it land
    if 9.0 <= t <= 10.4:                           # QA: magnifier up, eyes on the page
        st['mag'] = sm(seg(t, 9.0, 9.25)) * (1 - sm(seg(t, 10.2, 10.4)))
        look = (0, -.7)
    st['hop'] = seg(t, 11.55, 11.9) if 11.55 <= t <= 11.9 else (seg(t, 12.0, 12.3) if 12.0 <= t <= 12.3 else 0)
    if 10.6 <= t <= 12.3 and walk is None: look = (-.5, -.5)
    for bt in (1.6, 5.6, 10.8):
        if bt <= t <= bt + .16: st['blink'] = math.sin(seg(t, bt, bt + .16) * math.pi)
    st['look'] = look
    return x, st

# ------------------------------------------------------------------ phone (as in the approved Nega pieces)
BEZ = 18
def phone(img, cx, cy, sh, content, a=1.0):
    sh_ = int(round(sh * SS)); sw_ = int(round(sh_ * 360 / 780)); b = int(BEZ * SS * sh / 880)
    r = int(70 * SS * sh / 880)
    X = cx * SS - sw_ / 2; Y = cy * SS - sh_ / 2
    W_, H_ = sw_ + 2 * b, sh_ + 2 * b
    soft_shadow(img, X - b, Y - b, W_, H_, r + b, .75, a)
    body = np.empty((H_, W_, 3), np.float32); body[:] = (52, 58, 66)
    paste(img, X - b, Y - b, body, rrect(W_, H_, r + b) * a)
    body2 = np.empty((H_ - 6, W_ - 6, 3), np.float32); body2[:] = (14, 16, 19)
    paste(img, X - b + 3, Y - b + 3, body2, rrect(W_ - 6, H_ - 6, r + b - 3) * a)
    scr = cv2.resize(content, (sw_, sh_), interpolation=cv2.INTER_AREA)
    paste(img, X, Y, scr, rrect(sw_, sh_, r) * a)
    iw, ih = int(sw_ * .27), int(sw_ * .075)
    paste(img, X + (sw_ - iw) / 2, Y + sw_ * .035, np.zeros((ih, iw, 3), np.float32), rrect(iw, ih, ih // 2) * a)
    return X, Y, sw_ / 360.0

def touch(img, x, y, age):
    if age < 0 or age > .5: return
    a = min(1, age / .08) * (1 - max(0, (age - .18) / .32))
    r = (22 + 16 * min(1, age / .2)) * SS
    ov = img.copy(); cv2.circle(ov, (int(x * SS), int(y * SS)), int(r), (245, 245, 250), -1, cv2.LINE_AA)
    img[:] = img * (1 - .4 * a) + ov * .4 * a

# ------------------------------------------------------------------ flights
def bez(p0, p1, p2, u): return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
                                (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
LAP = (XC, FLOOR - 40)                            # laptop mouth (frame px)

def flying(img, im, cx, cy, s, pix, a, lift):
    if a <= 0 or s <= .02: return
    w, h = max(2, int(im.shape[1] * s)), max(2, int(im.shape[0] * s))
    c = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    c = pixelate(c, pix)
    X, Y = cx * SS - w / 2, cy * SS - h / 2
    soft_shadow(img, X, Y, w, h, 4 * SS, lift, a)
    paste(img, X, Y, c, np.ones((h, w, 1), np.float32) * a)

# ------------------------------------------------------------------ camera
CAMK = [(0.0, 960, 540, 1.0), (0.45, 960, 540, 1.0), (1.05, 650, 560, 1.13), (2.05, 650, 560, 1.13),
        (2.95, 960, 545, 1.02), (7.8, 960, 545, 1.03), (8.6, 1180, 548, 1.15), (10.3, 1180, 548, 1.15),
        (10.95, 960, 540, 1.0), (11.45, 960, 520, 1.1), (12.35, 960, 520, 1.1), (12.95, 960, 540, 1.0), (14.0, 960, 540, 1.0)]
def cam(t):
    t = clamp(t, 0, T)
    for a, b in zip(CAMK, CAMK[1:]):
        if a[0] <= t <= b[0]:
            u = sm((t - a[0]) / (b[0] - a[0]))
            return lerp(a[1], b[1], u), lerp(a[2], b[2], u), math.exp(lerp(math.log(a[3]), math.log(b[3]), u))
    return CAMK[-1][1:]
def camM(t):
    cx, cy, z = cam(t)
    vw, vh = OW / z, OH / z
    cx = clamp(cx, vw / 2, OW - vw / 2); cy = clamp(cy, vh / 2, OH - vh / 2)
    s = z / SS
    return np.float32([[s, 0, OW / 2 - z * cx], [0, s, OH / 2 - z * cy]]), z

# ------------------------------------------------------------------ scene
def scene(t):
    img = BG.copy()
    # ---- Figma window: scan (MCP read) and selections
    scan_y = None
    if .9 <= t <= 2.05: scan_y = PAGE_H * sm(seg(t, .9, 2.0))
    sel_blk, sel_k = None, 0.0
    for i, b in enumerate(BLK):
        k = sm(seg(t, b['t'], b['t'] + .15)) * (1 - sm(seg(t, b['t'] + .55, b['t'] + .75)))
        if k > sel_k: sel_blk, sel_k = i, k
    figma_window(img, t, scan_y, sel_blk, sel_k)
    # ---- code window
    url_n = typed(t, 10.55, 10.95, 'neganago.com') if t < 12.55 else int(len('neganago.com') * (1 - seg(t, 12.55, 12.8)))
    out_k = sm(seg(t, 12.6, 13.1))
    code_window(img, t, url_n, out_k)
    # ---- preview page: empty slot, then blocks land one by one
    fill(img, PX - 1, PY - 1, 360 * K + 2, PAGE_H * K + 2, (214, 220, 226), 1)
    fill(img, PX, PY, 360 * K, PAGE_H * K, (241, 248, 255), 1)
    pw = FIGW.shape[1]
    for i, b in enumerate(BLK):
        land = b['t'] + 1.12
        if t < land: continue
        y0, y1 = b['r']; im = b['site']
        # dissolve back into pixels at the end (bottom to top)
        d0 = 12.95 + (3 - i) * .12
        dk = seg(t, d0, d0 + .32)
        if dk >= 1: continue
        c = pixelate(im, 1 + 26 * dk * dk)
        settle = 1 - out_back(seg(t, land, land + .25), 2.2) if t < land + .25 else 0
        paste(img, PX * SS, (PY + y0 * K + settle * 6) * SS, c, np.ones(c.shape[:2] + (1,), np.float32) * (1 - dk))
    # QA overlay: Figma over the code (onion), then the difference goes black, then back to the page
    onion = sm(seg(t, 8.55, 8.95)) * (1 - sm(seg(t, 9.55, 9.7)))
    dif = sm(seg(t, 9.0, 9.35)) * (1 - sm(seg(t, 9.9, 10.15)))
    if onion > 0 or dif > 0:
        reg = img[int(PY * SS):int(PY * SS) + FIGW.shape[0], int(PX * SS):int(PX * SS) + pw]
        mix = reg * (1 - .5 * onion) + FIGW * .5 * onion
        reg[:] = mix * (1 - dif) + DIFFW * dif
    # measurement lines on the page (real values; each line lights its QA row)
    for j, (row, rect) in enumerate([(1, (16, 305, 328, 72)), (2, (16, 377, 328, 8)), (4, (16, 856, 328, 51))]):
        a0 = QA0 + .1 + row * .2 + .15
        a = sm(seg(t, a0, a0 + .2)) * (1 - sm(seg(t, 10.45, 10.7)))
        if a <= 0: continue
        x, y, w, h = rect
        X0, Y0, X1, Y1 = PX + x * K, PY + y * K, PX + (x + w) * K, PY + (y + h) * K
        ov = img.copy()
        cv2.rectangle(ov, (int(X0 * SS), int(Y0 * SS)), (int(X1 * SS), int(Y1 * SS)), MINT, int(1.6 * SS), cv2.LINE_AA)
        img[:] = img * (1 - a) + ov * a
    # ---- path of the MCP while building (dotted, pixel motif)
    pa = sm(seg(t, 3.1, 3.4)) * (1 - sm(seg(t, 7.8, 8.1)))
    if pa > 0:
        p0 = (FX + 180 * K, FY + PAGE_H * K + 8); p2 = LAP; p1 = ((p0[0] + p2[0]) / 2 - 60, p2[1] + 10)
        q0 = LAP; q2 = (PX + 180 * K, PY + PAGE_H * K + 8); q1 = ((q0[0] + q2[0]) / 2 + 60, q0[1] + 10)
        for P in [(p0, p1, p2), (q0, q1, q2)]:
            for k in range(26):
                x, y = bez(*P, k / 25)
                fill(img, x - 2, y - 2, 4, 4, (120, 150, 190), pa * .55)
        mx, my = bez(p0, p1, p2, .45)
        put_text(img, 'MCP', mx - 10, my + 12, 18, (150, 175, 205), pa, 'Barlow-SemiBold.ttf', 'r')
    # ---- reading beam: from the robot's eyes up to the scan line on the frame
    if scan_y is not None:
        a = sm(seg(t, .9, 1.05)) * (1 - sm(seg(t, 1.9, 2.05)))
        sy = FY + scan_y * K
        ov = np.zeros_like(img)
        ex, ey = XA, FLOOR - 10 * U + 2.5 * U
        pts = np.int32([[ex * SS - 20, ey * SS], [ex * SS + 20, ey * SS], [(FX + 360 * K) * SS, sy * SS], [FX * SS, sy * SS]])
        cv2.fillPoly(ov, [pts], (200, 225, 255), cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 6 * SS)
        img += ov * .14 * a
        line = np.zeros_like(img[..., :1])
        cv2.line(line, (int(FX * SS), int(sy * SS)), (int((FX + 360 * K) * SS), int(sy * SS)), 1, int(2 * SS))
        line = cv2.GaussianBlur(line, (0, 0), 3 * SS)
        if line.ndim == 2: line = line[..., None]
        img += line * np.array([120, 200, 255], np.float32) * 1.6 * a
    # ---- publish: the page becomes the phone; real tap updates the total
    up = sm(seg(t, 10.95, 11.55)); down = sm(seg(t, 12.35, 12.85))
    ph = up * (1 - down)
    if ph > 0:
        img *= (1 - .55 * ph)
        cx = lerp(PX + 180 * K, 960, ph); cy = lerp(PY + PAGE_H * K / 2, 520, ph)
        sh = lerp(PAGE_H * K * 780 / 919, 760, ph)
        content = PH1 if t < 11.95 else PH1 * (1 - seg(t, 11.95, 12.05)) + PH2 * seg(t, 11.95, 12.05)
        Xs, Ys, k = phone(img, cx, cy, sh, content, clamp(ph * 3))
        tx, ty = J['tap2'][0] + J['tap2'][2] * .45, J['tap2'][1] + J['tap2'][3] / 2
        touch(img, (Xs + tx * k) / SS, (Ys + ty * k) / SS, t - 11.85)
    # ---- robot
    x, st = robot_state(t)
    robot(img, x, t, st)
    # ---- blocks in flight: Figma copy -> pixels -> laptop; laptop -> pixels -> page
    for i, b in enumerate(BLK):
        y0, y1 = b['r']; h = (y1 - y0) * K
        src = (FX + 180 * K, FY + y0 * K + h / 2); dst = (PX + 180 * K, PY + y0 * K + h / 2)
        u = seg(t, b['t'] + .15, b['t'] + .55)
        if 0 < u < 1:
            e = sm(u); lift = out_back(seg(t, b['t'] + .15, b['t'] + .28))
            p = bez(src, (LAP[0] - 60, src[1] - 30), LAP, e)
            s = lerp(1.0 + .06 * lift, .16, e ** 1.3)
            flying(img, b['fig'], p[0], p[1], s, 1 + 30 * e * e, 1 - clamp((e - .85) / .15), .7 * (1 - e) + .2)
        u = seg(t, b['t'] + .75, b['t'] + 1.12)
        if 0 < u < 1:
            e = sm(u)
            p = bez(LAP, (LAP[0] + 60, dst[1] - 30), dst, e)
            s = lerp(.16, 1.0, e ** .8)
            flying(img, b['site'], p[0], p[1], s, 1 + 30 * (1 - e) ** 2, clamp(e / .12), .6 * (1 - e) + .15)
    return img

# ------------------------------------------------------------------ render
def frame(t):
    img = scene(t)
    Mt, z = camM(t)
    a = cam(t); b = cam(t + 1 / FPS)
    speed = abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(math.log(a[2]) - math.log(b[2])) * 900
    if speed > 1.2:
        acc = np.zeros((OH, OW, 3), np.float32)
        for d in (-.15, 0, .15):
            M_, _ = camM(t + d / FPS)
            acc += cv2.warpAffine(img, M_, (OW, OH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        out = acc / 3
    else:
        out = cv2.warpAffine(img, Mt, (OW, OH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    if z > 1.08:
        bl = cv2.GaussianBlur(out, (0, 0), 1.0); out = out + (out - bl) * .3 * min(1, (z - 1.08) / .2)
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    only = os.environ.get('ONLY')
    if only:
        for s in only.split(','):
            cv2.imwrite(OUT.replace('.mp4', '_%s.png' % s), frame(float(s)))
        sys.exit()
    N = int(T * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (OW, OH),
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                          '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
