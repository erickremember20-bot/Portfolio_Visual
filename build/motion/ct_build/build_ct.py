"""CT em Campo case: "Do Figma ao código" (Figma to code). 16 s seamless loop, 1920x1080, 30 fps.

The standard build-animation cast and layout (approved on Nega Nagô): the orange pixel robot as a programmer,
Figma window on the left, code window (editor + preview) on the right, the robot walking on the floor between them.
CT em Campo's own language: a tactical board (pitch, chalk lines), the MCP path drawn as chalk play arrows, and
the project's Figma variables (Brand → Core) flying into the code before any block.

Everything on the screens is real:
  - Figma frame "Mobile — 360" (file CT_em_Campo, page Projeto, node 23:2695), exported at 3x via the MCP;
    variables (collection Brand, mode Netshoes), layer names and selection sizes from the same file;
  - the page = the landing coded from that frame through the MCP (build/motion/ct_build/page), captured at
    360 px DPR 3 by cap.js; the CSS lines are lines of that page; the countdown is its own JS running;
  - the QA = the real Figma-vs-code measurement (13/13, cap.js), the real pixel difference, and the real
    contrast ratios of the CTA tokens (white on green-600 = 4.55:1, on green-500 = 3.84:1);
  - the tap = the real pressed state of COMPRAR AGORA (green-900).
CT em Campo never had a coded landing: this page was coded from the Figma file for this case, with the same flow.

Story:
 0.0-2.0   under the Figma frame: MCP get_variable_defs (the Brand variables light up), get_design_context (scan)
 2.0-3.1   walks to the middle, sits, opens the laptop
 3.1-4.4   tokens first: each Brand variable leaves the panel as a pixel and becomes a CSS custom property
 4.4-9.9   six blocks, one by one (header, product, live countdown, coupon + CTA, seleção, sticky bar);
           the canvas scrolls to the sticky bar, which lands fixed at the bottom of the viewport
 9.9-10.9  the page scrolls under the fixed sticky bar; the robot walks to the page
10.9-12.5  QA: Figma over code, difference goes black, measurements and contrast check in (13/13)
12.5-14.6  the page becomes the phone: scroll, countdown running, tap COMPRAR AGORA (pressed = green-900)
14.3-16.0  back: the page dissolves into pixels, the robot walks back to Figma (last frame == first)

usage: python3 build_ct.py CAPTURE_DIR OUT.mp4 [en]
"""
import cv2, numpy as np, sys, math, subprocess, json, os
from PIL import Image, ImageDraw, ImageFont

C = sys.argv[1]; OUT = sys.argv[2]; EN = len(sys.argv) > 3 and sys.argv[3] == 'en'
FPS, T = 30, 16.0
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
def hexc(h): h = h.lstrip('#'); return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

# ------------------------------------------------------------------ colours (BGR)
ORANGE = (87, 118, 213)          # robot #D57657 (approved)
YELLOW = (51, 193, 242)          # headset #F2C133 (approved robot)
INK = (35, 33, 35)
EYE = (250, 247, 247)
CREAM = (231, 238, 248)
MUTED = (150, 165, 182)
MINT = (163, 217, 87)            # measurement pass #57D9A3
SEL = (255, 153, 13)             # Figma selection #0D99FF
EDITOR = (24, 22, 20)
PREV = (238, 240, 241)
CANVAS = (229, 231, 233)
CHALK = (236, 240, 235)
CTY = hexc('FFF000')             # project yellow
CTB = hexc('0039FF')             # project blue

# ------------------------------------------------------------------ real material
FIG = L('figma')                                   # 1080 x 4632 (Figma frame 360 x 1544 at 3x)
PNS = L('page_ns')                                 # coded page, sticky hidden (1080 x 4632)
STK, STKP = L('sticky'), L('sticky_pressed')       # 1080 x 237
CD = [L('cd_%d' % k) for k in range(15)]           # countdown element, k seconds after the designed value
VH = 1030                                          # viewport rows shown (css) = 951 page rows + 79 sticky
STY = VH - 79
assert STK.shape[0] == 237

def compose(scroll, k, pressed=False, h=VH, sticky=True):
    """what the browser shows: page rows [scroll, scroll+h) + live countdown + the fixed sticky bar (3x)"""
    s3 = int(round(scroll * 3))
    v = PNS[s3:s3 + h * 3].copy()
    cd = CD[max(0, min(14, k))]
    y = 1800 - s3
    y0, y1 = max(0, y), min(v.shape[0], y + cd.shape[0])
    if y1 > y0: v[y0:y1, 48:48 + cd.shape[1]] = cd[y0 - y:y1 - y]
    if sticky: v[(h - 79) * 3:] = STKP if pressed else STK
    return v

# Figma viewport (what the design means for a 1030 px screen: content + sticky bar at the bottom) and the code's
FV = np.concatenate([FIG[:STY * 3], FIG[1465 * 3:1544 * 3]], 0)
SV = compose(0, 0)
DIFF = np.clip(np.abs(FV - SV).sum(2, keepdims=True) * .9, 0, 255).repeat(3, 2)

# ------------------------------------------------------------------ helpers (standard build-animation kit)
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
    W_, H_ = max(1, int(round(w * SS))), max(1, int(round(h * SS)))
    c = np.empty((H_, W_, 3), np.float32); c[:] = col
    m = rrect(W_, H_, r * SS) if r else np.ones((H_, W_, 1), np.float32)
    paste(img, x * SS, y * SS, c, m * a)

def soft_shadow(img, x, y, w, h, r, lift, k=1.0):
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
        if len(_txt) > 3000: _txt.clear()
        _txt[key] = (rgb, a)
    return _txt[key]

def put_text(img, s, x, y, size, color, alpha=1.0, font='Barlow-SemiBold.ttf', anchor='l'):
    if alpha <= 0 or not s: return 0
    rgb, a = text(s, size, color, font)
    w = a.shape[1]
    X = x * SS - (w if anchor == 'r' else w / 2 if anchor == 'c' else 0)
    paste(img, X, y * SS, rgb, a * alpha)
    return w / SS

def text_w(s, size, font): return text(s, size, (255, 255, 255), font)[1].shape[1] / SS

def pixelate(im, f):
    if f <= 1.5: return im
    h, w = im.shape[:2]
    sw, sh = max(1, int(w / f)), max(1, int(h / f))
    return cv2.resize(cv2.resize(im, (sw, sh), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_NEAREST)

# ------------------------------------------------------------------ background: the CT em Campo tactical board
FLOOR = 1014
def make_bg():
    yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    img = np.empty((WH, WW, 3), np.float32); img[:] = hexc('0B4424')
    stripe = ((xx // (150 * SS)).astype(int) % 2 == 0)
    img[stripe] *= 1.07
    r = np.sqrt(((xx - WW * .5) / (WW * .62)) ** 2 + ((yy - WH * .45) / (WH * .8)) ** 2)
    img *= (1.0 - .45 * np.clip(r, 0, 1))[..., None]
    img *= .62                                                     # dimmed: the windows lead
    m = np.zeros((WH, WW), np.uint8)
    def ln(p, q, w=3): cv2.line(m, (int(p[0] * SS), int(p[1] * SS)), (int(q[0] * SS), int(q[1] * SS)), 255, int(w * SS), cv2.LINE_AA)
    ln((960, -10), (960, FLOOR + 6))                               # halfway line
    cv2.circle(m, (int(960 * SS), int(470 * SS)), int(250 * SS), 255, int(3 * SS), cv2.LINE_AA)
    cv2.circle(m, (int(960 * SS), int(470 * SS)), int(6 * SS), 255, -1, cv2.LINE_AA)
    ln((-10, FLOOR + 6), (1930, FLOOR + 6))                        # touchline: the robot walks on it
    for gx, sx in ((-10, 1), (1930, -1)):                          # penalty areas at the edges
        cv2.rectangle(m, (int(gx * SS), int(170 * SS)), (int((gx + sx * 70) * SS), int(770 * SS)), 255, int(3 * SS), cv2.LINE_AA)
    m = m.astype(np.float32) / 255
    m *= .30 * (.8 + .2 * np.random.default_rng(5).random((WH, WW)).astype(np.float32))
    img = img * (1 - m[..., None]) + np.float32(CHALK) * m[..., None]
    fl = np.exp(-((yy - (FLOOR + 8) * SS) / (70 * SS)) ** 2)[..., None] * np.float32([14, 26, 16])
    img += fl
    img += np.random.default_rng(7).normal(0, 2.2, img.shape).astype(np.float32)
    return img
BG = make_bg()

# ------------------------------------------------------------------ layout (frame px)
WY, WHh = 66, 736
FWX, CWX, WWd = 78, 1122, 720
TB = 40
K = 0.62
FX, FY = FWX + 200 + (520 - 360 * K) / 2, WY + TB + 44
EDW = 404
PX, PY = CWX + EDW + (WWd - EDW - 360 * K) / 2, FY
XA, XC, XP = FX + 180 * K, 960.0, PX + 180 * K
CANV = (FWX + 200, WY + TB, 520, WHh - TB)                    # Figma canvas area
PW = int(round(360 * K * SS))
def S(im, rows=None):
    h = int(round((im.shape[0] / 3) * K * SS)); w = int(round((im.shape[1] / 3) * K * SS))
    return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
FIGS = S(FIG)                                                   # whole Figma frame, scaled
FVS, SVS, DIFFS = S(FV), S(SV), S(DIFF)
STKS = S(STK)
CDS = [S(c) for c in CD]
PNSS = S(PNS)
def rows(im, y0, y1): return im[int(round(y0 * K * SS)):int(round(y1 * K * SS))]

# Brand variables (collection Brand, mode Netshoes) → Core
VARS = [('primary', 'blue-500', '0039FF'), ('accent', 'yellow-500', 'FFF000'), ('cta', 'green-600', '00892E'),
        ('cta-hover', 'green-700', '006B24'), ('surface-dark', 'gray-500', '141414'),
        ('coupon-surface', 'green-50', 'E6F5EB'), ('coupon-border', 'green-500', '009732')]
VAR_Y0 = WY + TB + 78
def var_row_y(i): return VAR_Y0 + i * 34
TK0 = 3.15                                                       # tokens beat start
def tok_t(i): return TK0 + i * .15

# real layer names of the frame (sticky name truncated as Figma's panel does)
LAYERS = ['Mobile — 360', 'header', 'banner/vip', 'conteudo', 'galeria', 'titulo-produto', 'preco', 'countdown',
          'cupom-pre-aplicado', 'cta/garantir-bola', 'selos-confianca', 'secoes', 'sticky-cta-bar (fixa < 768px)']
LDEPTH = [0, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 1, 1]
LAYER_Y = [0, 0, 62, 128, 144, 416, 490, 600, 707, 771, 843, 883, 1465]

# blocks: page rows, Figma selection, layers lit, real CSS lines of the coded page
BLK = [dict(r=(0, 128), sel=(0, 0, 360, 128), layers=[1, 2], code=[
            ('.header {', 0), ('height: 62px;', 1), ('background: var(--brand-primary);', 1), ('}', 0)]),
       dict(r=(128, 592), sel=(16, 144, 328, 440), layers=[4, 5, 6], code=[
            ('.galeria {', 0), ('border-radius: var(--radius-12);', 1), ('}', 0),
            ('.preco .por {', 0), ('font: 800 40px/1.1 Barlow;', 1), ('}', 0)]),
       dict(r=(592, 699), sel=(16, 600, 328, 91), layers=[7], code=[
            ('.countdown {', 0), ('gap: var(--space-8);', 1), ('}', 0), ('setInterval(tick, 250);', 0)]),
       dict(r=(699, 835), sel=(16, 707, 328, 120), layers=[8, 9], code=[
            ('.cta {', 0), ('height: 56px;', 1), ('background: var(--brand-cta);', 1), ('}', 0)]),
       dict(r=(835, STY), sel=(0, 843, 360, 108), layers=[10, 11], code=[
            ('.selecao {', 0), ('height: 380px;', 1), ('justify-content: center;', 1), ('}', 0)]),
       dict(r=(1465, 1544), sel=(0, 1465, 360, 79), layers=[12], sticky=True, code=[
            ('.sticky {', 0), ('position: fixed;', 1), ('bottom: 0;', 1), ('}', 0)])]
B0, BD = 4.4, .9
for i, b in enumerate(BLK):
    b['t'] = B0 + i * BD
    y0, y1 = b['r']
    b['fig'] = rows(FIGS, y0, y1)
    b['site'] = STKS if b.get('sticky') else rows(PNSS, y0, y1)
    b['land'] = b['t'] + 1.0
CD_LAND = BLK[2]['land']
def cd_k(t): return int(clamp(math.floor(t - CD_LAND), 0, 14)) if t > CD_LAND else 0

# Figma canvas scroll (to reach the sticky bar at the bottom of the frame) and preview scroll (page under the fixed bar)
FSMAX = 514
def fscroll(t): return FSMAX * (sm(seg(t, 8.5, 8.95)) - sm(seg(t, 9.75, 10.2)))
def pscroll(t): return 300 * (sm(seg(t, 10.05, 10.5)) - sm(seg(t, 10.55, 11.0)))

# ------------------------------------------------------------------ windows
def window(img, x, y, w, h, title, body_col):
    soft_shadow(img, x * SS, y * SS, w * SS, h * SS, 14 * SS, .55)
    fill(img, x, y, w, h, body_col, 1, 14)
    fill(img, x, y, w, TB, (246, 245, 244), 1, 14); fill(img, x, y + 20, w, TB - 20, (246, 245, 244))
    fill(img, x, y + TB - 1, w, 1, (222, 220, 218))
    for i, c in enumerate([(94, 95, 255), (46, 189, 254), (64, 200, 40)]):
        cv2.circle(img, (int((x + 22 + i * 20) * SS), int((y + 20) * SS)), int(6 * SS), c, -1, cv2.LINE_AA)
    if title: put_text(img, title, x + w / 2, y + 9, 17, (120, 115, 112), 1, 'Barlow-SemiBold.ttf', 'c')

def panel_mode(t):
    """1 = Variables, 0 = Layers"""
    return 1 - sm(seg(t, 4.2, 4.45)) + sm(seg(t, 14.9, 15.3))

def figma_window(img, t, scan_y, var_lit, sel_blk, sel_k, fs):
    window(img, FWX, WY, WWd, WHh, 'CT_em_Campo  ·  Projeto', CANVAS)
    # ---- canvas: the frame, scrolled by fs, clipped to the canvas
    cx, cy, cw, ch = CANV
    cv_ = np.empty((int(ch * SS), int(cw * SS), 3), np.float32); cv_[:] = CANVAS
    ox, oy = (FX - cx) * SS, (FY - cy - fs * K) * SS
    put_text(cv_, 'Mobile — 360', (FX - cx), (FY - cy - fs * K) - 24, 14, (130, 130, 130), 1, 'Barlow-Regular.ttf')
    soft_shadow(cv_, ox, oy, FIGS.shape[1], FIGS.shape[0], 2, .05, .5)
    paste(cv_, ox, oy, FIGS, np.ones(FIGS.shape[:2] + (1,), np.float32))
    if sel_blk is not None and sel_k > 0:
        x, y, w, h = BLK[sel_blk]['sel']
        X0, Y0 = (FX - cx + x * K) * SS, (FY - cy + (y - fs) * K) * SS
        X1, Y1 = X0 + w * K * SS, Y0 + h * K * SS
        ov = cv_.copy()
        cv2.rectangle(ov, (int(X0), int(Y0)), (int(X1), int(Y1)), SEL, int(2 * SS))
        for hx, hy in [(X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1)]:
            cv2.rectangle(ov, (int(hx - 4 * SS), int(hy - 4 * SS)), (int(hx + 4 * SS), int(hy + 4 * SS)), (255, 255, 255), -1)
            cv2.rectangle(ov, (int(hx - 4 * SS), int(hy - 4 * SS)), (int(hx + 4 * SS), int(hy + 4 * SS)), SEL, int(1.2 * SS))
        cv_[:] = cv_ * (1 - sel_k) + ov * sel_k
        badge = '%d × %d' % (w, h)
        bw = text_w(badge, 14, 'Barlow-SemiBold.ttf') + 12
        by = Y1 / SS + 6 if Y1 / SS + 30 < ch else Y0 / SS - 28
        fill(cv_, (X0 + X1) / 2 / SS - bw / 2, by, bw, 22, SEL, sel_k, 4)
        put_text(cv_, badge, (X0 + X1) / 2 / SS, by + 2, 14, (255, 255, 255), sel_k, 'Barlow-SemiBold.ttf', 'c')
    if scan_y is not None:                                         # MCP read: a light line runs down the frame
        a = sm(seg(t, .95, 1.1)) * (1 - sm(seg(t, 1.9, 2.05)))
        sy = (FY - cy + scan_y * K) * SS
        line = np.zeros(cv_.shape[:2], np.float32)
        cv2.line(line, (int(ox), int(sy)), (int(ox + PW), int(sy)), 1, int(2 * SS))
        line = cv2.GaussianBlur(line, (0, 0), 3 * SS)[..., None]
        cv_ += line * np.float32([255, 200, 120]) * 1.4 * a
        above = np.zeros(cv_.shape[:2], np.float32)
        above[int(max(0, oy)):int(max(0, sy)), int(ox):int(ox + PW)] = 1
        cv_ += above[..., None] * np.float32([255, 220, 160]) * .07 * a
    mask = np.ones(cv_.shape[:2] + (1,), np.float32)                 # the window's rounded bottom-right corner
    r2 = int(28 * SS); q = rrect(r2, r2, 14 * SS)
    mask[-r2 // 2:, -r2 // 2:] = q[r2 - r2 // 2:, r2 - r2 // 2:]
    paste(img, cx * SS, cy * SS, np.clip(cv_, 0, 255), mask)
    # ---- left panel: Variables (MCP get_variable_defs) ↔ Layers
    fill(img, FWX, WY + TB, 200, WHh - TB, (255, 255, 255)); fill(img, FWX + 200, WY + TB, 1, WHh - TB, (226, 226, 226))
    pm = panel_mode(t)
    if pm > 0:
        a = pm
        put_text(img, 'Variables' if EN else 'Variáveis', FWX + 16, WY + TB + 14, 15, (60, 60, 60), a)
        put_text(img, 'Brand · Netshoes', FWX + 16, WY + TB + 42, 13, (140, 140, 140), a, 'Barlow-Regular.ttf')
        for i, (n, alias, hx) in enumerate(VARS):
            ry = var_row_y(i)
            if var_lit[i] > 0: fill(img, FWX + 6, ry - 5, 188, 30, (214, 236, 255), var_lit[i] * a, 5)
            # swatch leaves its row during the tokens beat and comes back for the loop
            gone = sm(seg(t, tok_t(i), tok_t(i) + .08)) * (1 - sm(seg(t, 14.95, 15.3)))
            fill(img, FWX + 16, ry + 1, 16, 16, (205, 205, 205), a, 4)
            fill(img, FWX + 17, ry + 2, 14, 14, hexc(hx), a * (1 - gone), 3)
            put_text(img, n, FWX + 42, ry - 1, 14, (50, 50, 50), a, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'page/f/Barlow-Medium.ttf'))
            put_text(img, alias, FWX + 188, ry + 1, 12, (150, 150, 150), a, 'Barlow-Regular.ttf', 'r')
    if pm < 1:
        a = 1 - pm
        put_text(img, 'Layers' if EN else 'Camadas', FWX + 16, WY + TB + 14, 15, (60, 60, 60), a)
        for i, n in enumerate(LAYERS):
            ry = WY + TB + 46 + i * 30
            hi = 0.0
            if sel_blk is not None and i in BLK[sel_blk]['layers']: hi = max(hi, sel_k)
            if hi > 0: fill(img, FWX + 6, ry - 3, 188, 26, (255, 236, 214), hi * a, 5)
            nm = n
            fz = 14
            while text_w(nm, fz, 'Barlow-Regular.ttf') > 176 - LDEPTH[i] * 12 and len(nm) > 4: nm = nm[:-2] + '…' if not nm.endswith('…') else nm[:-2] + '…'
            put_text(img, nm, FWX + 18 + LDEPTH[i] * 12, ry, fz, (40, 40, 40) if i == 0 else (90, 90, 90), a,
                     'Barlow-SemiBold.ttf' if i == 0 else 'Barlow-Regular.ttf')

# ------------------------------------------------------------------ code
CF = 13                                                        # code font size
def draw_code_line(img, x, y, s, ind, n, alpha):
    if alpha <= 0 or n <= 0: return
    s = s[:n]; fx = x + ind * 18
    if ind == 0 or ':' not in s:
        col = (122, 200, 245) if ind == 0 and not s.startswith('setInterval') else (205, 214, 226)
        if s.startswith('setInterval'): col = (226, 180, 140)
        put_text(img, s, fx, y, CF, col, alpha, MONO); return
    p, v = s.split(':', 1)
    fx += put_text(img, p.strip() + ':', fx, y, CF, (226, 180, 140), alpha, MONO) + 7
    col = (128, 200, 140) if 'var(' in v else (205, 214, 226)
    put_text(img, v.strip(), fx, y, CF, col, alpha, MONO)

def typed(t, a, b, s): return int(len(s) * clamp((t - a) / (b - a))) if t > a else 0

# all code lines with their typing window: tokens first, then the blocks
LINES = []
LINES.append(('/* Figma variables · Brand */', 0, 3.1, 3.3, 'c'))
LINES.append((':root {', 0, 3.25, 3.32, ''))
for i, (n, alias, hx) in enumerate(VARS):
    a0 = tok_t(i) + .32
    LINES.append(('--brand-%s: var(--%s);' % (n, alias), 1, a0, a0 + .22, ''))
LINES.append(('}', 0, tok_t(6) + .56, tok_t(6) + .6, ''))
for b in BLK:
    a0 = b['t'] + .38; tot = sum(len(s) for s, _ in b['code']); span = .42; acc = 0
    first = True
    for s, ind in b['code']:
        st = a0 + acc / tot * span; en = a0 + (acc + len(s)) / tot * span
        LINES.append((s, ind, st, en, 'gap' if first else '')); acc += len(s); first = False

QA = [('QA · Figma × ' + ('code' if EN else 'código'), None),
      ('✓ #countdown   328 × 91', 0), ('✓ #cupom       328 × 48', 1), ('✓ #cta         328 × 56', 2),
      ('✓ #sticky      360 × 79', 3), ('✓ --brand-cta   4,55:1 AA', 4) if not EN else ('✓ --brand-cta   4.55:1 AA', 4),
      ('  green-500     3,84:1' if not EN else '  green-500     3.84:1', None),
      ('13/13 ' + ('values match Figma' if EN else 'medidas iguais ao Figma'), None)]
QA0 = 11.25

def code_window(img, t, url_n, out_k):
    window(img, CWX, WY, WWd, WHh, '', PREV)
    fill(img, CWX + 120, WY + 8, 480, 24, (233, 231, 229), 1, 7)
    if url_n > 0: put_text(img, 'index.html'[:url_n], CWX + 360, WY + 10, 16, (60, 56, 54), 1, 'Barlow-SemiBold.ttf', 'c')
    fill(img, CWX, WY + TB, EDW, WHh - TB, EDITOR); fill(img, CWX, WY + WHh - 14, EDW, 14, EDITOR)
    ex, ey = CWX + 20, WY + TB + 16
    put_text(img, 'index.html', ex, ey, 14, MUTED, 1, MONO)
    fill(img, CWX, ey + 26, EDW, 1, (52, 48, 46))
    a_cmd = 1 - out_k
    # MCP commands (real tool names)
    cmds = [('get_variable_defs', .45, .8, 1.0), ('get_design_context', 1.05, 1.4, 2.0)]
    for j, (cmd, a0, a1, ok) in enumerate(cmds):
        if t > a0 - .05:
            yy = ey + 40 + j * 24
            put_text(img, 'MCP ›', ex, yy, CF, (128, 160, 240), a_cmd, MONOB)
            put_text(img, cmd[:typed(t, a0, a1, cmd)], ex + 54, yy, CF, CREAM, a_cmd, MONO)
            if t > ok: put_text(img, '✓', ex + 350, yy, 15, MINT, a_cmd * seg(t, ok, ok + .15), MONOB)
    # editor body: lines appear as typed; the view scrolls to keep the cursor in sight (like an editor)
    top, bottom = ey + 100, WY + WHh - 34
    LH = 20
    ys = []; y = 0
    for s, ind, a0, a1, kind in LINES:
        if kind == 'gap': y += 8
        ys.append(y); y += LH
    last = max([i for i, l in enumerate(LINES) if t > l[2]] or [-1])
    # smooth scroll target: last typed line near the bottom
    def target(tt):
        lst = max([i for i, l in enumerate(LINES) if tt > l[2]] or [-1])
        return max(0, (ys[lst] if lst >= 0 else 0) - (bottom - top - LH))
    scr = sum(target(t - k * .05) for k in range(6)) / 6
    scr += 300 * sm(seg(t, 10.95, 11.25))
    a_css = (1 - sm(seg(t, 11.0, 11.25))) * (1 - out_k)
    for (s, ind, a0, a1, kind), yy in zip(LINES, ys):
        Y = top + yy - scr
        if Y < top - 2 or Y > bottom: continue
        n = len(s) if t >= a1 else (int(len(s) * (t - a0) / (a1 - a0)) if t > a0 else 0)
        if kind == 'c': put_text(img, s[:n], ex, Y, CF, (120, 128, 140), a_css, MONO); continue
        draw_code_line(img, ex, Y, s, ind, n, a_css)
        # token swatch next to its custom property (the value that just arrived from Figma)
        if s.startswith('--brand-') and n >= len(s):
            vi = [i for i, v in enumerate(VARS) if s.startswith('--brand-%s:' % v[0])][0]
            fill(img, CWX + 4, Y + 2, 12, 12, (90, 86, 82), a_css, 3); fill(img, CWX + 5, Y + 3, 10, 10, hexc(VARS[vi][2]), a_css, 2)
    # QA log (real measurement + contrast)
    a_qa = sm(seg(t, 11.2, 11.4)) * (1 - sm(seg(t, 14.6, 14.9)))
    if a_qa > 0:
        for i, (s, _) in enumerate(QA):
            a0 = QA0 + .1 + i * .17
            n = typed(t, a0, a0 + .22, s)
            yy = top + i * 28 + (8 if i == len(QA) - 1 else 0)
            if i == 0: put_text(img, s[:n], ex, yy, CF, MUTED, a_qa, MONOB); continue
            if i == len(QA) - 1: put_text(img, s[:n], ex, yy, 15, MINT, a_qa, MONOB); continue
            if s.startswith('  '): put_text(img, s[:n], ex, yy - 6, 12.5, (120, 128, 140), a_qa, MONO); continue
            if n > 0:
                put_text(img, s[:1], ex, yy, CF, MINT, a_qa, MONOB)
                put_text(img, s[1:n], ex + 12, yy, CF, (205, 214, 226), a_qa, MONO)

# ------------------------------------------------------------------ the robot (standard character, programmer version)
U = 13.0
def R(img, x0, y0, c0, r0, c1, r1, col, a=1.0):
    X0, Y0 = int(round((x0 + c0 * U) * SS)), int(round((y0 + r0 * U) * SS))
    X1, Y1 = int(round((x0 + c1 * U) * SS)), int(round((y0 + r1 * U) * SS))
    if a >= 1: cv2.rectangle(img, (X0, Y0), (X1 - 1, Y1 - 1), col, -1)
    else:
        ov = img[max(0, Y0):Y1, max(0, X0):X1]
        ov[:] = ov * (1 - a) + np.array(col, np.float32) * a

def robot(img, x, t, st):
    sit = st.get('sit', 0.0); hop = st.get('hop', 0.0)
    walk = st.get('walk'); lx, ly = st.get('look', (0, 0))
    bob = -abs(math.sin(walk * math.pi)) * .45 if walk is not None else 0.0
    jump = -math.sin(hop * math.pi) * 5.0 if hop > 0 else 0
    y_feet = FLOOR
    oy = y_feet - 10 * U + (bob + jump + sit * 2.2) * U
    ox = x - 6 * U
    sw = (150 - 40 * (-jump / 5.0)) * SS
    m = np.zeros((int(40 * SS), int(sw + 60 * SS)), np.float32)
    cv2.ellipse(m, (m.shape[1] // 2, m.shape[0] // 2), (int(sw / 2), int(7 * SS)), 0, 0, 360, 1, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 5 * SS)[..., None]
    paste(img, x * SS - m.shape[1] / 2, (y_feet + 2) * SS - m.shape[0] / 2, np.zeros(m.shape[:2] + (3,), np.float32), m * .5)
    if sit < .5:
        for i, c in enumerate([1, 3, 8, 10]):
            lift = 0.0
            if walk is not None:
                ph = math.sin(walk * math.pi + (0 if i in (0, 2) else math.pi))
                lift = max(0, ph) * .9
            R(img, ox, oy, c, 7.5 - lift * .2, c + 1, 10 - lift, ORANGE)
    R(img, ox, oy, 0, 0, 12, 7.5, ORANGE)
    tp = st.get('type')
    la = ra = 0.0
    if tp is not None: la, ra = max(0, math.sin(tp * math.pi)) * .7, max(0, -math.sin(tp * math.pi)) * .7
    R(img, ox, oy, -2, 3.75 - la, 0, 5.75 - la, ORANGE)
    R(img, ox, oy, 12, 3.75 - ra, 14, 5.75 - ra, ORANGE)
    bl = st.get('blink', 0.0)
    eh = 2.25 * (1 - .85 * bl)
    ec = 1.5 + (2.25 - eh) / 2
    R(img, ox, oy, 2 + lx, ec + ly, 3 + lx, ec + eh + ly, EYE)
    R(img, ox, oy, 9 + lx, ec + ly, 10 + lx, ec + eh + ly, EYE)
    R(img, ox, oy, .5, -1.4, 11.5, -.6, INK)
    R(img, ox, oy, -.4, -.9, .6, 1.0, INK); R(img, ox, oy, 11.4, -.9, 12.4, 1.0, INK)
    R(img, ox, oy, -1.1, .6, .7, 3.2, YELLOW); R(img, ox, oy, 11.3, .6, 13.1, 3.2, YELLOW)
    R(img, ox, oy, .7, 3.0, 2.6, 3.4, INK); R(img, ox, oy, 2.4, 2.8, 3.2, 3.6, YELLOW)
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
        if tp is not None:
            for k in range(12):
                ph = (tp * .045 + k / 12) % 1
                bx = cx_ + ((k * 37) % 11 - 5) * U * .9 + math.sin(k * 2.3 + ph * 3) * U * .4
                byy = ly0 - ph * 4.2 * U
                col = [YELLOW, (240, 200, 128), CREAM][k % 3]
                fill(img, bx - .45 * U, byy - .45 * U, .9 * U, .9 * U, col, (1 - ph) * .9 * clamp(lk * 3))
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

RX = [(0, XA), (2.0, XA), (2.85, XC), (9.95, XC), (10.9, XP), (14.3, XP), (15.85, XA), (16, XA)]
def robot_x(t):
    for a, b in zip(RX, RX[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            if a[1] == b[1]: return a[1], None
            e = sm(u) * .25 + u * .75
            dist = abs(b[1] - a[1]); steps = max(2, round(dist / 70))
            return lerp(a[1], b[1], e), e * steps
    return XA, None

def robot_state(t):
    x, walk = robot_x(t)
    st = dict(walk=walk)
    d = 0
    if walk is not None:
        for a, b in zip(RX, RX[1:]):
            if a[0] <= t <= b[0]: d = 1 if b[1] > a[1] else -1
    look = (.5 * d, 0)
    if t < 2.0:
        k = sm(seg(t, .4, .7)) * (1 - sm(seg(t, 1.85, 2.0)))
        look = (-.4 * (1 - sm(seg(t, .9, 1.1))), -.7 * k)          # first the variables panel, then the frame
    sitk = sm(seg(t, 2.85, 3.05)) * (1 - sm(seg(t, 9.8, 9.95)))
    st['sit'] = sitk
    st['laptop'] = clamp(seg(t, 2.9, 3.2)) * (1 - seg(t, 9.7, 9.88))
    if TK0 + .2 <= t <= tok_t(6) + .6:
        st['type'] = (t - TK0) * 14; st['lglow'] = 1.0
    if TK0 - .05 <= t <= tok_t(6) + .3: look = (-.5, -.35)
    for b in BLK:
        if b['t'] + .36 <= t <= b['t'] + .84:
            st['type'] = (t - b['t']) * 14; st['lglow'] = 1.0
        if b['t'] + .08 <= t <= b['t'] + .38: look = (-.5, -.3)
        if b['t'] + .72 <= t <= b['t'] + 1.05: look = (.5, -.3)
    if 9.95 <= t <= 10.9 and walk is not None: look = (.5, -.2)
    if 11.2 <= t <= 12.6:
        st['mag'] = sm(seg(t, 11.2, 11.45)) * (1 - sm(seg(t, 12.4, 12.6)))
        look = (0, -.7)
    st['hop'] = seg(t, 13.9, 14.22) if 13.9 <= t <= 14.22 else 0
    if 12.8 <= t <= 14.3 and walk is None: look = (-.5, -.5)
    for bt in (1.55, 6.9, 12.9):
        if bt <= t <= bt + .16: st['blink'] = math.sin(seg(t, bt, bt + .16) * math.pi)
    st['look'] = look
    return x, st

# ------------------------------------------------------------------ phone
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

# ------------------------------------------------------------------ flights + chalk play arrows (the MCP path)
def bez(p0, p1, p2, u): return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
                                (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
LAP = (XC, FLOOR - 40)

def flying(img, im, cx, cy, s, pix, a, lift):
    if a <= 0 or s <= .02: return
    w, h = max(2, int(im.shape[1] * s)), max(2, int(im.shape[0] * s))
    c = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    c = pixelate(c, pix)
    X, Y = cx * SS - w / 2, cy * SS - h / 2
    soft_shadow(img, X, Y, w, h, 4 * SS, lift, a)
    paste(img, X, Y, c, np.ones((h, w, 1), np.float32) * a)

def chalk_arrow(img, P, a, draw=1.0):
    """dashed chalk curve with an arrow head, like a play on the tactical board"""
    if a <= 0 or draw <= 0: return
    ov = np.zeros(img.shape[:2], np.float32)
    n = 60; pts = [bez(*P, k / n) for k in range(int(n * draw) + 1)]
    for k in range(0, len(pts) - 1):
        if (k // 3) % 2 == 0:
            cv2.line(ov, (int(pts[k][0] * SS), int(pts[k][1] * SS)), (int(pts[k + 1][0] * SS), int(pts[k + 1][1] * SS)), 1, int(3.2 * SS), cv2.LINE_AA)
    if draw >= .98:
        (x1, y1), (x0, y0) = pts[-1], pts[-4]
        ang = math.atan2(y1 - y0, x1 - x0)
        for da in (2.6, -2.6):
            cv2.line(ov, (int(x1 * SS), int(y1 * SS)), (int((x1 + 16 * math.cos(ang + da)) * SS), int((y1 + 16 * math.sin(ang + da)) * SS)), 1, int(3.2 * SS), cv2.LINE_AA)
    ov = cv2.GaussianBlur(ov, (0, 0), .6 * SS)[..., None] * a * .85
    img[:] = img * (1 - ov) + np.float32(CHALK) * ov

# ------------------------------------------------------------------ camera
CAMK = [(0.0, 960, 540, 1.0), (0.4, 960, 540, 1.0), (1.0, 650, 560, 1.13), (2.0, 650, 560, 1.13),
        (2.85, 960, 545, 1.02), (9.95, 960, 545, 1.03), (10.85, 1180, 548, 1.15), (12.45, 1180, 548, 1.15),
        (13.0, 960, 540, 1.0), (13.45, 960, 520, 1.1), (14.2, 960, 520, 1.1), (14.75, 960, 540, 1.0), (16.0, 960, 540, 1.0)]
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
VPH = int(round(VH * K * SS))
def scene(t):
    img = BG.copy()
    # ---- Figma
    scan_y = 1040 * sm(seg(t, 1.0, 1.95)) if 1.0 <= t <= 2.05 else None
    var_lit = [sm(seg(t, .55 + i * .06, .65 + i * .06)) * (1 - sm(seg(t, .95, 1.1))) for i in range(len(VARS))]
    for i in range(len(VARS)):                                      # tokens beat: the row being sent lights up
        k = sm(seg(t, tok_t(i) - .06, tok_t(i))) * (1 - sm(seg(t, tok_t(i) + .2, tok_t(i) + .32)))
        var_lit[i] = max(var_lit[i], k)
    sel_blk, sel_k = None, 0.0
    for i, b in enumerate(BLK):
        k = sm(seg(t, b['t'], b['t'] + .14)) * (1 - sm(seg(t, b['t'] + .5, b['t'] + .68)))
        if k > sel_k: sel_blk, sel_k = i, k
    fs = fscroll(t)
    figma_window(img, t, scan_y, var_lit, sel_blk, sel_k, fs)
    # ---- code window
    url_n = typed(t, 12.5, 12.8, 'index.html') if t < 14.6 else int(len('index.html') * (1 - seg(t, 14.6, 14.85)))
    out_k = sm(seg(t, 14.7, 15.2))
    code_window(img, t, url_n, out_k)
    # ---- preview viewport: empty, then blocks land; the sticky bar lands fixed at the bottom
    fill(img, PX - 1, PY - 1, 360 * K + 2, VH * K + 2, (214, 220, 226), 1)
    vp = np.empty((VPH, PW, 3), np.float32); vp[:] = (250, 250, 250)
    ps = pscroll(t)
    k_cd = cd_k(t)
    for i, b in enumerate(BLK):
        if t < b['land']: continue
        d0 = 14.55 + (5 - i) * .1
        dk = seg(t, d0, d0 + .3)
        if dk >= 1: continue
        settle = 1 - out_back(seg(t, b['land'], b['land'] + .25), 2.2) if t < b['land'] + .25 else 0
        if b.get('sticky'):
            im = b['site']; y = (VH - 79) * K + settle * 5
        else:
            y0, y1 = b['r']
            yb = y1 if i < 4 else 1544                              # block 5 continues below the fold when scrolling
            if i == 4: yb = STY + 320
            im = rows(PNSS, y0, yb).copy()
            if i == 2:                                              # the countdown is alive
                c = CDS[k_cd]; oy_ = int(round(8 * K * SS)); ox_ = int(round(16 * K * SS))
                hh = min(c.shape[0], im.shape[0] - oy_); im[oy_:oy_ + hh, ox_:ox_ + c.shape[1]] = c[:hh]
            y = (y0 - ps) * K + settle * 5
        c = pixelate(im, 1 + 22 * dk * dk)
        paste(vp, 0, y * SS, c, np.ones(c.shape[:2] + (1,), np.float32) * (1 - dk))
    # sticky bar drawn last so the page scrolls under it
    # QA overlay on the viewport: Figma over the code, then the difference
    onion = sm(seg(t, 10.95, 11.3)) * (1 - sm(seg(t, 11.85, 12.0)))
    dif = sm(seg(t, 11.3, 11.6)) * (1 - sm(seg(t, 12.2, 12.45)))
    if onion > 0 or dif > 0:
        mix = vp * (1 - onion) + (SVS * .5 + FVS * .5) * onion
        vp[:] = mix * (1 - dif) + DIFFS * dif
    paste(img, PX * SS, PY * SS, vp, np.ones(vp.shape[:2] + (1,), np.float32))
    # measurement outlines (real values; each lights its QA row)
    for row, rect in [(1, (16, 600, 328, 91)), (2, (16, 707, 328, 48)), (3, (16, 771, 328, 56)), (4, (0, STY, 360, 79)), (5, (16, 771, 328, 56))]:
        a0 = QA0 + .1 + row * .17 + .12
        a = sm(seg(t, a0, a0 + .18)) * (1 - sm(seg(t, 12.6, 12.85)))
        if a <= 0: continue
        x, y, w, h = rect
        X0, Y0, X1, Y1 = PX + x * K, PY + y * K, PX + (x + w) * K, PY + (y + h) * K
        ov = img.copy()
        cv2.rectangle(ov, (int(X0 * SS), int(Y0 * SS)), (int(X1 * SS) - 1, int(Y1 * SS) - 1), MINT, int(1.6 * SS), cv2.LINE_AA)
        img[:] = img * (1 - a) + ov * a
    # ---- chalk play arrows: Figma → laptop → page (the MCP path)
    pa = sm(seg(t, 3.0, 3.3)) * (1 - sm(seg(t, 9.75, 10.05)))
    if pa > 0:
        p0 = (FX + 180 * K, WY + WHh + 12); p2 = (LAP[0] - 34, LAP[1] - 30); p1 = ((p0[0] + p2[0]) / 2 - 40, p2[1] + 40)
        q0 = (LAP[0] + 34, LAP[1] - 30); q2 = (PX + 180 * K, WY + WHh + 12); q1 = ((q0[0] + q2[0]) / 2 + 40, q0[1] + 40)
        chalk_arrow(img, (p0, p1, p2), pa, sm(seg(t, 3.0, 3.45)))
        chalk_arrow(img, (q0, q1, q2), pa, sm(seg(t, 3.25, 3.7)))
        mx, my = bez(p0, p1, p2, .5)
        put_text(img, 'MCP', mx, my + 10, 20, CHALK, pa * .9, 'BarlowCondensed-Bold.ttf', 'c')
    # ---- publish: the page becomes the phone (scroll under the fixed bar, countdown running, tap)
    up = sm(seg(t, 12.8, 13.35)); down = sm(seg(t, 14.2, 14.7))
    ph = up * (1 - down)
    if ph > 0:
        img *= (1 - .55 * ph)
        cx = lerp(PX + 180 * K, 960, ph); cy = lerp(PY + VH * K / 2, 520, ph)
        sh = lerp(VH * K * 780 / VH, 760, ph)
        s_ = 330 * sm(seg(t, 13.35, 13.8))
        pressed = 13.9 <= t
        content = compose(s_, k_cd, pressed, 780)
        Xs, Ys, k = phone(img, cx, cy, sh, content, clamp(ph * 3))
        tx, ty = J['tapS'][0] + J['tapS'][2] * .5, (780 - 79) + J['tapS'][1] + J['tapS'][3] / 2
        touch(img, (Xs + tx * k) / SS, (Ys + ty * k) / SS, t - 13.85)
    # ---- robot
    x, st = robot_state(t)
    robot(img, x, t, st)
    # ---- tokens in flight: each Brand variable leaves its row as a pixel and enters the laptop
    for i, (n, alias, hx) in enumerate(VARS):
        u = seg(t, tok_t(i), tok_t(i) + .4)
        if 0 < u < 1:
            e = sm(u)
            src = (FWX + 24, var_row_y(i) + 9)
            p = bez(src, (src[0] + 260, src[1] - 120), LAP, e)
            sz = lerp(14, 22, out_back(seg(u, 0, .3))) * (1 - .55 * e)
            soft_shadow(img, (p[0] - sz / 2) * SS, (p[1] - sz / 2) * SS, sz * SS, sz * SS, 3 * SS, .5 * (1 - e))
            fill(img, p[0] - sz / 2, p[1] - sz / 2, sz, sz, hexc(hx), 1 - clamp((e - .88) / .12), 3)
    # ---- blocks in flight: Figma copy -> pixels -> laptop; laptop -> pixels -> page
    for i, b in enumerate(BLK):
        y0, y1 = b['r']; h = (y1 - y0) * K
        src = (FX + 180 * K, FY + (y0 - fscroll(b['t'] + .14)) * K + h / 2)
        dst = (PX + 180 * K, PY + ((VH - 79) if b.get('sticky') else (y0 - pscroll(b['land']))) * K + h / 2)
        u = seg(t, b['t'] + .14, b['t'] + .5)
        if 0 < u < 1:
            e = sm(u); lift = out_back(seg(t, b['t'] + .14, b['t'] + .26))
            p = bez(src, (LAP[0] - 60, src[1] - 30), LAP, e)
            s = lerp(1.0 + .06 * lift, .16, e ** 1.3)
            flying(img, b['fig'], p[0], p[1], s, 1 + 28 * e * e, 1 - clamp((e - .85) / .15), .7 * (1 - e) + .2)
        u = seg(t, b['t'] + .66, b['land'])
        if 0 < u < 1:
            e = sm(u)
            p = bez(LAP, (LAP[0] + 60, dst[1] - 30), dst, e)
            s = lerp(.16, 1.0, e ** .8)
            im = b['site'] if b.get('sticky') else rows(PNSS, y0, y1)
            flying(img, im, p[0], p[1], s, 1 + 28 * (1 - e) ** 2, clamp(e / .12), .6 * (1 - e) + .15)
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
