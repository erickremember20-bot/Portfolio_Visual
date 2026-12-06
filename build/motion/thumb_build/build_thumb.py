"""ThumbDrop case: "Do handoff ao editor" (from the handoff to the editor). 16 s seamless loop, 1920x1080, 30 fps.

The standard build-animation cast and layout (approved on Nega Nagô and CT em Campo): the orange pixel robot as a
programmer, Figma window on the left, code window (editor + preview) on the right, the robot on the floor between them.
ThumbDrop's own language: the robot follows the order written in the file's own handoff note ("PARA O CLAUDE CODE ·
ordem de implementação sugerida"), and that order is drawn with the product's own Trilha/Passo component and colour rule
(blue = where you are, green = done); the MCP path is the dropzone's dashed line; the world is the editor's dark ink
with the blue → orange glow of the credits pill.

Everything on the screens is real:
  - Figma frame "Desktop · Passo 1 · Imagem" (file Thumbdrop_mockups, node 1:324) rendered at 2x, the handoff frame
    "🧾 Handoff · pronto para implementar" (2:750), the collection "ThumbDrop" (mode Dark) and the frame's layer names;
  - the editor = Passo 1 coded from that frame through the MCP (build/motion/thumb_build/page), captured by cap.js at
    1440 x 900 DPR 2; the CSS lines are lines of that page;
  - the QA = the real Figma-vs-code measurement (15/15, cap.js) and the real pixel difference;
  - the live part = the page's own file input: a real file is chosen and placed on the canvas, locally.

Story:
 0.0-2.0   under the Figma frame: MCP reads the handoff (its order becomes a 4-step track) and the variables
 2.0-3.1   walks to the middle, sits, opens the laptop
 3.1-4.5   passo 1 · tokens: the colour variables leave the panel as pixels and become CSS custom properties
 4.5-5.7   passo 2 · components: Trilha/Passo and Botão/Upload leave the frame and land in the editor
 5.7-7.6   passo 3 · screen: the top bar, then the 320 px panel
 7.6-8.8   passo 4 · canvas: absolutely positioned, it never moves
 8.8-11.2  QA: Figma over code, the difference goes black, the measurements check in (15/15)
11.2-14.0  live: the editor opens in the browser, empty; "Escolher imagem"; the photo lands on the canvas
14.0-16.0  back: the editor dissolves into pixels, the robot walks back to Figma (last frame == first)

usage: python3 build_thumb.py CAPTURE_DIR OUT.mp4 [en]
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
HERE = os.path.dirname(os.path.abspath(__file__))
MED = os.path.join(HERE, 'page/f/Barlow-Medium.ttf')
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

TDB = hexc('1C8CFE'); TDO = hexc('F87737'); TDG = hexc('22D3A8')   # ThumbDrop blue / orange / success
TINK = hexc('0B0D14'); TLINE = hexc('2C3142'); TMUTE = hexc('7C8497'); TCARD = hexc('171A22')
EDITOR = (24, 22, 20); PREV = (238, 240, 241); CANVAS = (229, 231, 233)

# ------------------------------------------------------------------ real material (2x captures of 1440 x 900)
def LI(n):
    p = os.path.join(C, n)
    im = cv2.imread(p); assert im is not None, n; return im.astype(np.float32)
FIG = LI('figma.jpg')                 # Figma render of Desktop · Passo 1 (2880 x 1800)
PAGE = LI('page.png')                 # the coded editor, with the image
VAZIO = LI('vazio.png')               # the coded editor, empty (live part)
ESC = LI('escolhida.png')             # after the real file input
HAND = LI('handoff.png')              # Figma screenshot of the handoff frame (562 x 1024)
HCARD = HAND[522:690, 15:547]         # its "PARA O CLAUDE CODE · ordem de implementação sugerida" card
DIFF = np.clip(np.abs(FIG - PAGE).sum(2, keepdims=True) * .9, 0, 255).repeat(3, 2)

# ------------------------------------------------------------------ background: the editor's ink + the credits-pill glow
FLOOR = 1014
def make_bg():
    yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    img = np.empty((WH, WW, 3), np.float32); img[:] = TINK
    for cx, cy, col, k in ((.18, .35, TDB, .16), (.84, .40, TDO, .13)):
        r = np.sqrt(((xx - WW * cx) / (WW * .42)) ** 2 + ((yy - WH * cy) / (WH * .55)) ** 2)
        img += np.exp(-r * r * 1.6)[..., None] * np.float32(col) * k
    m = np.zeros((WH, WW), np.float32)                              # the floor: the dropzone's dashed line
    y = int((FLOOR + 6) * SS)
    for x in range(0, WW, int(14 * SS)):
        cv2.line(m, (x, y), (x + int(8 * SS), y), 1, int(2 * SS))
    img = img * (1 - .55 * m[..., None]) + np.float32(TLINE) * .55 * m[..., None] * 1.6
    fl = np.exp(-((yy - (FLOOR + 8) * SS) / (70 * SS)) ** 2)[..., None] * np.float32([26, 16, 10])
    img += fl
    img += np.random.default_rng(7).normal(0, 2.2, img.shape).astype(np.float32)
    return img
BG = make_bg()

# ------------------------------------------------------------------ layout (frame px)
WY, WHh = 66, 736
FWX, CWX, WWd = 78, 1092, 750
TB = 40
K = 0.28                                                        # css px -> frame px (1440 x 900 -> 403 x 252)
FX, FY = FWX + 200 + (550 - 1440 * K) / 2, 200
EDW = 330
PX, PY = CWX + EDW + (WWd - EDW - 1440 * K) / 2, FY
XA, XC, XP = FX + 720 * K, 960.0, PX + 720 * K
CANV = (FWX + 200, WY + TB, 550, WHh - TB)
PWW, PHH = int(round(1440 * K * SS)), int(round(900 * K * SS))
def S(im): return cv2.resize(im, (PWW, PHH), interpolation=cv2.INTER_AREA)
FIGS, PAGES, VAZS, ESCS, DIFFS = S(FIG), S(PAGE), S(VAZIO), S(ESC), S(DIFF)
def crop(im, x, y, w, h):                                       # css rect from a scaled screen
    f = K * SS
    return im[int(round(y * f)):int(round((y + h) * f)), int(round(x * f)):int(round((x + w) * f))]
HY = FY + 900 * K + 48                                          # handoff card on the canvas
HW = 1440 * K; HH = HW * HCARD.shape[0] / HCARD.shape[1]
HCS = cv2.resize(HCARD, (int(HW * SS), int(HH * SS)), interpolation=cv2.INTER_AREA)

# collection "ThumbDrop" (mode Dark): the colours the editor is built from
VARS = [('Brand/Orange', 'brand-orange', 'F87737'), ('Brand/Orange CTA', 'brand-orange-cta', 'B85829'),
        ('Brand/Blue', 'brand-blue', '1C8CFE'), ('Surface/Ink', 'surface-ink', '0B0D14'),
        ('Surface/Card', 'surface-card', '171A22'), ('Border/Line 2', 'border-line-2', '2C3142'),
        ('Text/Body', 'text-body', 'C7CDDB'), ('Text/Mute', 'text-mute', '7C8497'),
        ('Feedback/Yellow', 'feedback-yellow', 'FFD400')]
VAR_Y0 = WY + TB + 78
def var_row_y(i): return VAR_Y0 + i * 32
TK0 = 3.2
def tok_t(i): return TK0 + i * .12

LAYERS = ['Desktop · Passo 1 · Imagem', 'Editor/Top Bar', 'Corpo', 'Palco', 'Dropzone (estado vazio do canvas)',
          'Painel · Trilha guiada', 'Cabeçalho', 'Trilha', 'Trilha/Passo', 'Parada atual · Imagem', 'Botão/Upload', 'Rodapé']
LDEPTH = [0, 1, 1, 2, 3, 2, 3, 3, 4, 3, 4, 3]

# the handoff's order, as the product's own track (4 steps)
STEPS = [('Tokens', 'tokens primeiro' if not EN else 'tokens first', 3.1, 4.5),
         ('Componentes' if not EN else 'Components', 'Trilha/Passo · Botão', 4.5, 5.75),
         ('Telas' if not EN else 'Screens', 'barra · palco · painel' if not EN else 'bar · stage · panel', 5.75, 7.6),
         ('Canvas', 'position: absolute', 7.6, 8.8)]

# blocks: css rect on the screen, layers lit, real CSS lines of the coded page
BLK = [dict(rects=[(1168, 167, 224, 57), (1168, 499, 224, 40)], sel=(1168, 167, 224, 372), layers=[8, 10], t=4.55, code=[
            ('.passo--ativo {', 0), ('background: var(--tint-blue-10);', 1), ('outline: 1px solid var(--brand-blue);', 1), ('}', 0)]),
       dict(rects=[(0, 0, 1440, 88)], sel=(0, 0, 1440, 88), layers=[1], t=5.8, code=[
            ('.topbar {', 0), ('height: 88px;', 1), ('background: var(--surface-mirage);', 1), ('}', 0)]),
       dict(rects=[(1120, 88, 320, 812)], sel=(1120, 88, 320, 812), layers=[5], t=6.7, code=[
            ('.painel {', 0), ('width: var(--painel-largura);', 1), ('}', 0)]),
       dict(rects=[(48, 206, 1024, 576)], sel=(48, 206, 1024, 576), layers=[3, 4], t=7.65, code=[
            ('.canvas {', 0), ('position: absolute;', 1), ('left: 48px; top: 118px;', 1), ('}', 0)])]
for b in BLK:
    b['land'] = b['t'] + 1.0
PAGE_BG_T = BLK[1]['land']                                       # the page background exists once the screen starts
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
def window(img, x, y, w, h, title, body_col):
    soft_shadow(img, x * SS, y * SS, w * SS, h * SS, 14 * SS, .55)
    fill(img, x, y, w, h, body_col, 1, 14)
    fill(img, x, y, w, TB, (246, 245, 244), 1, 14); fill(img, x, y + 20, w, TB - 20, (246, 245, 244))
    fill(img, x, y + TB - 1, w, 1, (222, 220, 218))
    for i, c in enumerate([(94, 95, 255), (46, 189, 254), (64, 200, 40)]):
        cv2.circle(img, (int((x + 22 + i * 20) * SS), int((y + 20) * SS)), int(6 * SS), c, -1, cv2.LINE_AA)
    if title: put_text(img, title, x + w / 2, y + 9, 17, (120, 115, 112), 1, 'Barlow-SemiBold.ttf', 'c')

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


# ------------------------------------------------------------------ ThumbDrop: block material
f_ = K * SS
for b in BLK:
    b['fig'] = [crop(FIGS, *r) for r in b['rects']]
    b['site'] = [crop(PAGES, *r) for r in b['rects']]

def panel_mode(t):
    """1 = Variables, 0 = Layers"""
    return 1 - sm(seg(t, 4.3, 4.5)) + sm(seg(t, 14.9, 15.3))

def sel_box(cv_, X0, Y0, X1, Y1, k, badge=None, below=True):
    if k <= 0: return
    ov = cv_.copy()
    cv2.rectangle(ov, (int(X0), int(Y0)), (int(X1), int(Y1)), SEL, int(2 * SS))
    for hx, hy in [(X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1)]:
        cv2.rectangle(ov, (int(hx - 4 * SS), int(hy - 4 * SS)), (int(hx + 4 * SS), int(hy + 4 * SS)), (255, 255, 255), -1)
        cv2.rectangle(ov, (int(hx - 4 * SS), int(hy - 4 * SS)), (int(hx + 4 * SS), int(hy + 4 * SS)), SEL, int(1.2 * SS))
    cv_[:] = cv_ * (1 - k) + ov * k
    if badge:
        bw = text_w(badge, 14, 'Barlow-SemiBold.ttf') + 12
        bx = clamp((X0 + X1) / 2 / SS - bw / 2, 4, cv_.shape[1] / SS - bw - 4)
        by = Y1 / SS + 7 if below else Y0 / SS - 29
        fill(cv_, bx, by, bw, 22, SEL, k, 4)
        put_text(cv_, badge, bx + bw / 2, by + 2, 14, (255, 255, 255), k, 'Barlow-SemiBold.ttf', 'c')

def scan_line(cv_, x0, w, y, a, top=None):
    if a <= 0: return
    line = np.zeros(cv_.shape[:2], np.float32)
    cv2.line(line, (int(x0), int(y)), (int(x0 + w), int(y)), 1, int(2 * SS))
    line = cv2.GaussianBlur(line, (0, 0), 3 * SS)[..., None]
    cv_ += line * np.float32(TDB) * 1.5 * a
    if top is not None:
        above = np.zeros(cv_.shape[:2], np.float32)
        above[int(max(0, top)):int(max(0, y)), int(x0):int(x0 + w)] = 1
        cv_ += above[..., None] * np.float32(TDB) * .08 * a

def figma_window(img, t, var_lit, sels):
    window(img, FWX, WY, WWd, WHh, 'Thumbdrop_mockups', CANVAS)
    cx, cy, cw, ch = CANV
    cv_ = np.empty((int(ch * SS), int(cw * SS), 3), np.float32); cv_[:] = CANVAS
    ox, oy = (FX - cx) * SS, (FY - cy) * SS
    put_text(cv_, 'Desktop · Passo 1 · Imagem', FX - cx, FY - cy - 24, 14, (120, 120, 120), 1, 'Barlow-Regular.ttf')
    soft_shadow(cv_, ox, oy, PWW, PHH, 2, .05, .5)
    paste(cv_, ox, oy, FIGS, np.ones((PHH, PWW, 1), np.float32))
    hx, hy = (FX - cx) * SS, (HY - cy) * SS
    put_text(cv_, 'Handoff · ' + ('pronto para implementar'), FX - cx, HY - cy - 24, 14, (120, 120, 120), 1, 'Barlow-Regular.ttf')
    soft_shadow(cv_, hx, hy, HCS.shape[1], HCS.shape[0], 4 * SS, .05, .5)
    paste(cv_, hx, hy, HCS, np.ones(HCS.shape[:2] + (1,), np.float32))
    # MCP reads the handoff note: selected, a blue line runs down its order
    hk = sm(seg(t, .3, .45)) * (1 - sm(seg(t, 1.15, 1.3)))
    sel_box(cv_, hx, hy, hx + HCS.shape[1], hy + HCS.shape[0], hk)
    if .45 <= t <= 1.2:
        a = sm(seg(t, .45, .55)) * (1 - sm(seg(t, 1.05, 1.2)))
        scan_line(cv_, hx, HCS.shape[1], hy + HCS.shape[0] * sm(seg(t, .5, 1.1)), a, hy)
    # ... then the frame
    if 1.15 <= t <= 2.0:
        a = sm(seg(t, 1.15, 1.25)) * (1 - sm(seg(t, 1.85, 2.0)))
        scan_line(cv_, ox, PWW, oy + PHH * sm(seg(t, 1.2, 1.9)), a, oy)
    for (x, y, w, h), k, badge in sels:
        X0, Y0 = ox + x * K * SS, oy + y * K * SS
        sel_box(cv_, X0, Y0, X0 + w * K * SS, Y0 + h * K * SS, k, badge, below=(y + h) * K + 34 < 900 * K + 40)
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
        put_text(img, 'ThumbDrop  ·  Dark', FWX + 16, WY + TB + 42, 13, (140, 140, 140), a, 'Barlow-Regular.ttf')
        for i, (n, alias, hx_) in enumerate(VARS):
            ry = var_row_y(i)
            if var_lit[i] > 0: fill(img, FWX + 6, ry - 5, 188, 30, (255, 236, 214), var_lit[i] * a, 5)
            gone = sm(seg(t, tok_t(i), tok_t(i) + .08)) * (1 - sm(seg(t, 14.95, 15.3)))
            fill(img, FWX + 16, ry + 1, 16, 16, (205, 205, 205), a, 4)
            fill(img, FWX + 17, ry + 2, 14, 14, hexc(hx_), a * (1 - gone), 3)
            put_text(img, n, FWX + 42, ry - 1, 14, (50, 50, 50), a, MED)
    if pm < 1:
        a = 1 - pm
        put_text(img, 'Layers' if EN else 'Camadas', FWX + 16, WY + TB + 14, 15, (60, 60, 60), a)
        lit = {}
        for (r, k, _), li in zip(sels, [l for b in BLK for l in [b['layers']] * len(b['rects'])]):
            for l in li: lit[l] = max(lit.get(l, 0), k)
        for i, n in enumerate(LAYERS):
            ry = WY + TB + 46 + i * 30
            hi = lit.get(i, 0)
            if hi > 0: fill(img, FWX + 6, ry - 3, 188, 26, (255, 236, 214), hi * a, 5)
            nm = n
            while text_w(nm, 14, 'Barlow-Regular.ttf') > 176 - LDEPTH[i] * 12 and len(nm) > 4: nm = nm[:-2] + '…'
            put_text(img, nm, FWX + 18 + LDEPTH[i] * 12, ry, 14, (40, 40, 40) if i == 0 else (90, 90, 90), a,
                     'Barlow-SemiBold.ttf' if i == 0 else 'Barlow-Regular.ttf')

# ------------------------------------------------------------------ code (lines of build/motion/thumb_build/page/index.html)
CF = 12.5
def draw_code_line(img, x, y, s, ind, n, alpha):
    if alpha <= 0 or n <= 0: return
    s = s[:n]; fx = x + ind * 18
    if ind == 0 or ':' not in s:
        put_text(img, s, fx, y, CF, (122, 200, 245) if ind == 0 else (205, 214, 226), alpha, MONO); return
    p, v = s.split(':', 1)
    fx += put_text(img, p.strip() + ':', fx, y, CF, (226, 180, 140), alpha, MONO) + 7
    col = (128, 200, 140) if 'var(' in v else (205, 214, 226)
    put_text(img, v.strip(), fx, y, CF, col, alpha, MONO)

def typed(t, a, b, s): return int(len(s) * clamp((t - a) / (b - a))) if t > a else 0

LINES = [('/* 1 · tokens: collection "ThumbDrop" */', 0, 3.1, 3.3, 'c'), (':root {', 0, 3.25, 3.32, '')]
for i, (n, alias, hx) in enumerate(VARS):
    a0 = tok_t(i) + .32
    LINES.append(('--%s: #%s;' % (alias, hx.lower()), 1, a0, a0 + .2, ''))
LINES.append(('}', 0, tok_t(8) + .54, tok_t(8) + .58, ''))
CMT = {0: '/* 2 · base components */', 1: '/* 3 · the screen */', 3: '/* never moves (handoff, rule 4) */'}
for bi, b in enumerate(BLK):
    a0 = b['t'] + .38; tot = sum(len(s) for s, _ in b['code']); span = .42; acc = 0
    if bi in CMT: LINES.append((CMT[bi], 0, b['t'] + .2, b['t'] + .36, 'cgap'))
    first = bi not in CMT
    for s, ind in b['code']:
        st = a0 + acc / tot * span; en = a0 + (acc + len(s)) / tot * span
        LINES.append((s, ind, st, en, 'gap' if first else '')); acc += len(s); first = False

QA = [('QA · Figma × ' + ('code' if EN else 'código'), None),
      ('✓ .passo--ativo  224 × 57', 0), ('✓ #upload        224 × 40', 1), ('✓ #topbar       1440 × 88', 2),
      ('✓ #painel        320 × 812', 3), ('✓ #canvas       1024 × 576', 4),
      ('15/15 ' + ('values match Figma' if EN else 'medidas iguais ao Figma'), None)]
QA0 = 9.0
QR = {0: (1168, 167, 224, 57), 1: (1168, 499, 224, 40), 2: (0, 0, 1440, 88), 3: (1120, 88, 320, 812), 4: (48, 206, 1024, 576)}

def code_window(img, t, out_k):
    window(img, CWX, WY, WWd, WHh, '', PREV)
    fill(img, CWX + 135, WY + 8, 480, 24, (233, 231, 229), 1, 7)
    put_text(img, 'index.html', CWX + WWd / 2, WY + 10, 16, (60, 56, 54), 1, 'Barlow-SemiBold.ttf', 'c')
    fill(img, CWX, WY + TB, EDW, WHh - TB, EDITOR); fill(img, CWX, WY + WHh - 14, EDW, 14, EDITOR)
    ex, ey = CWX + 20, WY + TB + 16
    put_text(img, 'index.html', ex, ey, 14, MUTED, 1, MONO)
    fill(img, CWX, ey + 26, EDW, 1, (52, 48, 46))
    a_cmd = 1 - out_k
    for j, (cmd, a0, a1, ok) in enumerate([('get_design_context', .3, .6, 1.15), ('get_variable_defs', 1.2, 1.45, 1.75)]):
        if t > a0 - .05:
            yy = ey + 40 + j * 24
            put_text(img, 'MCP ›', ex, yy, CF, (254, 160, 92), a_cmd, MONOB)
            put_text(img, cmd[:typed(t, a0, a1, cmd)], ex + 52, yy, CF, CREAM, a_cmd, MONO)
            if t > ok: put_text(img, '✓', ex + 286, yy, 15, MINT, a_cmd * seg(t, ok, ok + .15), MONOB)
    top, bottom = ey + 100, WY + WHh - 30
    LH = 20
    ys = []; y = 0
    for s, ind, a0, a1, kind in LINES:
        if 'gap' in kind: y += 10
        ys.append(y); y += LH
    def target(tt):
        lst = max([i for i, l in enumerate(LINES) if tt > l[2]] or [-1])
        return max(0, (ys[lst] if lst >= 0 else 0) - (bottom - top - LH))
    scr = sum(target(t - k * .05) for k in range(6)) / 6
    a_css = (1 - sm(seg(t, 8.8, 9.0))) * (1 - out_k)
    for (s, ind, a0, a1, kind), yy in zip(LINES, ys):
        Y = top + yy - scr
        if Y < top - 2 or Y > bottom: continue
        n = len(s) if t >= a1 else (int(len(s) * (t - a0) / (a1 - a0)) if t > a0 else 0)
        if kind.startswith('c'): put_text(img, s[:n], ex, Y, CF, (120, 128, 140), a_css, MONO); continue
        draw_code_line(img, ex, Y, s, ind, n, a_css)
        if s.startswith('--') and n >= len(s):
            vi = [i for i, v in enumerate(VARS) if s.startswith('--%s:' % v[1])][0]
            fill(img, CWX + 4, Y + 2, 12, 12, (90, 86, 82), a_css, 3); fill(img, CWX + 5, Y + 3, 10, 10, hexc(VARS[vi][2]), a_css, 2)
    a_qa = sm(seg(t, 8.95, 9.1)) * (1 - sm(seg(t, 11.0, 11.2)))
    if a_qa > 0:
        for i, (s, _) in enumerate(QA):
            a0 = QA0 + .1 + i * .17
            n = typed(t, a0, a0 + .22, s)
            yy = top + i * 28 + (8 if i == len(QA) - 1 else 0)
            if i == 0: put_text(img, s[:n], ex, yy, CF, MUTED, a_qa, MONOB); continue
            if i == len(QA) - 1: put_text(img, s[:n], ex, yy, 15, MINT, a_qa, MONOB); continue
            if n > 0:
                put_text(img, s[:1], ex, yy, CF, MINT, a_qa, MONOB)
                put_text(img, s[1:n], ex + 12, yy, CF, (205, 214, 226), a_qa, MONO)

# ------------------------------------------------------------------ the handoff's order, drawn with the product's Trilha/Passo
TRX, TRY, TRW = PX, PY + 900 * K + 28, 1440 * K
TROW0 = [.7, .85, 1.0, 1.15]
def tint(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def track(img, t):
    A = 1 - sm(seg(t, 14.9, 15.3))
    ap = sm(seg(t, .55, .75)) * A
    if ap <= 0: return
    hh = 62 + 4 * 48
    fill(img, TRX, TRY, TRW, hh, TLINE, ap, 12); fill(img, TRX + 1, TRY + 1, TRW - 2, hh - 2, TCARD, ap, 11)
    put_text(img, 'FOR CLAUDE CODE' if EN else 'PARA O CLAUDE CODE', TRX + 16, TRY + 14, 12, TMUTE, ap, 'Barlow-Bold.ttf')
    cur = sum(1 for s in STEPS if t >= s[2])
    sub = (('Step %d of 4' if EN else 'Passo %d de 4') % cur) if 0 < cur and t < 14.6 else \
          ('suggested implementation order' if EN else 'ordem de implementação sugerida')
    put_text(img, sub, TRX + 16, TRY + 33, 14, TDB, ap, 'Barlow-Bold.ttf')
    for i, (nm, sb, a, b) in enumerate(STEPS):
        ra = sm(seg(t, TROW0[i], TROW0[i] + .18)) * A
        if ra <= 0: continue
        y = TRY + 62 + i * 48 + (1 - ra) * 8
        act = sm(seg(t, a, a + .15)) * (1 - sm(seg(t, b, b + .15)))
        don = sm(seg(t, b, b + .15)) * (1 - sm(seg(t, 14.6, 14.9)))
        x0, w = TRX + 12, TRW - 24
        if act > 0:
            fill(img, x0, y, w, 42, TDB, act * ra, 9)
            fill(img, x0 + 1, y + 1, w - 2, 40, tint(TCARD, TDB, .12), act * ra, 8)
        mx, my = x0 + 12, y + 9
        fill(img, mx, my, 24, 24, TLINE, ra, 12); fill(img, mx + 1, my + 1, 22, 22, TCARD, ra * (1 - max(act, don)), 11)
        if act > 0: fill(img, mx, my, 24, 24, TDB, act * ra, 12)
        if don > 0: fill(img, mx, my, 24, 24, TDG, don * ra, 12)
        put_text(img, str(i + 1), mx + 12, my + 3, 12, tint(TMUTE, (255, 255, 255), act), ra * (1 - don), 'Barlow-Bold.ttf', 'c')
        if don > 0: put_text(img, '✓', mx + 12, my + 2, 13, TINK, ra * don, MONOB, 'c')
        put_text(img, nm, x0 + 48, y + 3, 14, tint(tint(TMUTE, (255, 255, 255), act), hexc('C7CDDB'), don * (1 - act)), ra, 'Barlow-Bold.ttf')
        put_text(img, sb, x0 + 48, y + 22, 12, TMUTE, ra, 'Barlow-Bold.ttf' if 'absolute' not in sb else MONO)

# ------------------------------------------------------------------ the MCP path: the dropzone's dashed line, in blue
def dashed_path(img, P, a, draw=1.0):
    if a <= 0 or draw <= 0: return
    ov = np.zeros(img.shape[:2], np.float32)
    n = 140; pts = [bez(*P, k / n) for k in range(n + 1)]
    Ls = [0.0]
    for k in range(n): Ls.append(Ls[-1] + math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]))
    lim = Ls[-1] * draw
    for k in range(n):
        if Ls[k] > lim: break
        if (Ls[k] % 14) < 8:
            cv2.line(ov, (int(pts[k][0] * SS), int(pts[k][1] * SS)), (int(pts[k + 1][0] * SS), int(pts[k + 1][1] * SS)), 1, int(2.6 * SS), cv2.LINE_AA)
    if draw >= .98:
        (x1, y1), (x0, y0) = pts[-1], pts[-5]
        ang = math.atan2(y1 - y0, x1 - x0)
        for da in (2.6, -2.6):
            cv2.line(ov, (int(x1 * SS), int(y1 * SS)), (int((x1 + 14 * math.cos(ang + da)) * SS), int((y1 + 14 * math.sin(ang + da)) * SS)), 1, int(2.6 * SS), cv2.LINE_AA)
    glow = cv2.GaussianBlur(ov, (0, 0), 7 * SS)[..., None]
    img += glow * np.float32(TDB) * .45 * a
    ov = ov[..., None] * a
    img[:] = img * (1 - ov) + np.float32(tint(TDB, (255, 255, 255), .25)) * ov

# ------------------------------------------------------------------ robot
XA, XC, XP = FX + 720 * K, 960.0, PX + 720 * K
LAP = (XC, FLOOR - 40)
RX = [(0, XA), (2.0, XA), (2.85, XC), (8.95, XC), (9.8, XP), (14.4, XP), (15.85, XA), (16, XA)]
def robot_x(t):
    for a, b in zip(RX, RX[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            if a[1] == b[1]: return a[1], None
            e = sm(u) * .25 + u * .75
            steps = max(2, round(abs(b[1] - a[1]) / 70))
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
        look = (0, -.7 * sm(seg(t, .25, .5)) * (1 - sm(seg(t, 1.85, 2.0))))   # up at the handoff and the frame
        if .6 <= t <= 1.2: look = (.5, -.5)                                    # ... the track appearing on the right
    st['sit'] = sm(seg(t, 2.85, 3.05)) * (1 - sm(seg(t, 8.8, 8.95)))
    st['laptop'] = clamp(seg(t, 2.9, 3.2)) * (1 - seg(t, 8.7, 8.86))
    if TK0 + .2 <= t <= tok_t(8) + .58:
        st['type'] = (t - TK0) * 14; st['lglow'] = 1.0
    if TK0 - .05 <= t <= tok_t(8) + .3: look = (-.5, -.35)
    for b in BLK:
        if b['t'] + .36 <= t <= b['t'] + .84:
            st['type'] = (t - b['t']) * 14; st['lglow'] = 1.0
        if b['t'] + .08 <= t <= b['t'] + .38: look = (-.5, -.3)
        if b['t'] + .72 <= t <= b['t'] + 1.05: look = (.5, -.3)
    if 9.8 <= t <= 11.1:
        st['mag'] = sm(seg(t, 9.8, 10.05)) * (1 - sm(seg(t, 10.9, 11.1)))
        look = (0, -.7)
    if 11.1 <= t <= 14.4 and walk is None: look = (-.5, -.35)
    st['hop'] = seg(t, 13.35, 13.67) if 13.35 <= t <= 13.67 else 0
    for bt in (1.6, 6.3, 12.2):
        if bt <= t <= bt + .16: st['blink'] = math.sin(seg(t, bt, bt + .16) * math.pi)
    st['look'] = look
    return x, st

# ------------------------------------------------------------------ live: the editor opens in the browser, a real file goes on the canvas
BS = .8                                                         # 1440 x 900 css -> 1152 x 720 frame px
BX, BY = (OW - 1440 * BS) / 2, 150
LW, LH_ = int(1440 * BS * SS), int(900 * BS * SS)
PG_L = cv2.resize(PAGE, (LW, LH_), interpolation=cv2.INTER_AREA)
VZ_L = cv2.resize(VAZIO, (LW, LH_), interpolation=cv2.INTER_AREA)
ES_L = cv2.resize(ESC, (LW, LH_), interpolation=cv2.INTER_AREA)
CVR = [int(round(v * BS * SS)) for v in (48, 206, 1024, 576)]
UP = J['up']
def live_content(t):
    v = sm(seg(t, 11.5, 11.8))
    im = PG_L * (1 - v) + VZ_L * v if v < 1 else VZ_L.copy()
    e = seg(t, 12.8, 13.4)
    if t >= 13.4: return ES_L
    if e > 0:                                                   # the chosen photo drops onto the canvas and settles
        x, y, w, h = CVR
        s = 1 + .07 * max(0.0, 1 - out_back(e, 1.6))
        a = sm(clamp(e * 2.2))
        src = ES_L[y:y + h, x:x + w]
        ww, hh = int(w * s), int(h * s)
        big = cv2.resize(src, (ww, hh), interpolation=cv2.INTER_LINEAR)
        ox, oy = (ww - w) // 2, (hh - h) // 2
        reg = im[y:y + h, x:x + w]
        sh = np.zeros_like(reg[..., 0])
        reg *= 1 - .35 * a * (1 - e)
        reg[:] = reg * (1 - a) + big[oy:oy + h, ox:ox + w] * a
    return im

def cursor(img, x, y, a, press=0.0):
    if a <= 0: return
    s = 1.6 * (1 - .12 * press)
    P = np.float32([(0, 0), (0, 17), (4.5, 13), (7.6, 20), (10.2, 18.9), (7.2, 12.2), (12.4, 12.2)]) * s
    P = ((P + (x, y)) * SS).astype(np.int32)
    ov = img.copy()
    sh = P + int(2 * SS)
    cv2.fillPoly(ov, [sh], (0, 0, 0), cv2.LINE_AA)
    img[:] = img * (1 - .25 * a) + ov * .25 * a
    ov = img.copy()
    cv2.fillPoly(ov, [P], (255, 255, 255), cv2.LINE_AA)
    cv2.polylines(ov, [P], True, (20, 20, 20), int(1.3 * SS), cv2.LINE_AA)
    img[:] = img * (1 - a) + ov * a

def browser(img, t):
    g = sm(seg(t, 11.2, 11.75)) * (1 - sm(seg(t, 13.9, 14.4)))
    if g <= 0: return
    img *= (1 - .6 * g)
    x = lerp(PX, BX, g); y = lerp(PY, BY, g); w = lerp(1440 * K, 1440 * BS, g); h = w * 900 / 1440
    bh = 36 * g; r = 10 * g
    a = clamp(g * 4)
    soft_shadow(img, x * SS, (y - bh) * SS, w * SS, (h + bh) * SS, max(1, r * SS), .8 * g, a)
    fill(img, x, y - bh, w, h + bh, (246, 245, 244), a, max(1, r))
    if g > .3:
        k = clamp((g - .3) / .4)
        for i, c in enumerate([(94, 95, 255), (46, 189, 254), (64, 200, 40)]):
            cv2.circle(img, (int((x + 20 + i * 20) * SS), int((y - bh / 2) * SS)), int(6 * SS * k), c, -1, cv2.LINE_AA)
        put_text(img, 'ThumbDrop · Passo 1', x + w / 2, y - bh + 8, 16, (120, 115, 112), k, 'Barlow-SemiBold.ttf', 'c')
    c = live_content(t)
    cw, ch = max(2, int(w * SS)), max(2, int(h * SS))
    c = cv2.resize(c, (cw, ch), interpolation=cv2.INTER_AREA)
    m = np.ones((ch, cw, 1), np.float32)
    if r > 1:
        q = rrect(cw, ch, r * SS); m[ch // 2:] = q[ch // 2:]
    paste(img, x * SS, y * SS, c, m)
    # cursor: comes in, goes to "Escolher imagem", clicks
    ux, uy = BX + (UP[0] + UP[2] / 2) * BS, BY + (UP[1] + UP[3] / 2) * BS
    ca = sm(seg(t, 11.85, 12.05)) * (1 - sm(seg(t, 13.55, 13.8)))
    if ca > 0:
        u = sm(seg(t, 11.9, 12.55))
        p = bez((ux - 330, uy + 230), (ux - 120, uy + 210), (ux - 4, uy - 2), u)
        press = math.sin(math.pi * seg(t, 12.62, 12.78)) if 12.62 <= t <= 12.78 else 0
        touch(img, ux, uy, t - 12.66)
        cursor(img, p[0], p[1], ca, press)

# ------------------------------------------------------------------ camera
CAMK = [(0.0, 960, 540, 1.0), (0.35, 960, 540, 1.0), (1.1, 960, 520, 1.04), (2.0, 960, 520, 1.04),
        (2.85, 960, 545, 1.02), (8.95, 960, 545, 1.03), (9.8, 1180, 500, 1.15), (10.95, 1180, 500, 1.15),
        (11.7, 960, 530, 1.0), (12.25, 960, 530, 1.0), (12.75, 1000, 520, 1.08), (13.7, 1000, 520, 1.08),
        (14.35, 960, 540, 1.0), (16.0, 960, 540, 1.0)]

# ------------------------------------------------------------------ scene
def scene(t):
    img = BG.copy()
    var_lit = [sm(seg(t, 1.25 + i * .05, 1.35 + i * .05)) * (1 - sm(seg(t, 1.75, 1.9))) for i in range(len(VARS))]
    for i in range(len(VARS)):
        k = sm(seg(t, tok_t(i) - .06, tok_t(i))) * (1 - sm(seg(t, tok_t(i) + .2, tok_t(i) + .32)))
        var_lit[i] = max(var_lit[i], k)
    sels = []
    for b in BLK:
        k = sm(seg(t, b['t'], b['t'] + .14)) * (1 - sm(seg(t, b['t'] + .5, b['t'] + .68)))
        for r in b['rects']: sels.append((r, k, '%d × %d' % (r[2], r[3])))
    figma_window(img, t, var_lit, sels)
    out_k = sm(seg(t, 14.6, 15.1))
    code_window(img, t, out_k)
    # ---- preview: empty page -> the tokens give it its ink -> blocks land
    fill(img, PX - 1, PY - 1, 1440 * K + 2, 900 * K + 2, (214, 220, 226), 1)
    vp = np.empty((PHH, PWW, 3), np.float32)
    bgk = sm(seg(t, 4.15, 4.55)) * (1 - sm(seg(t, 15.0, 15.3)))
    vp[:] = tint((250, 250, 250), TINK, bgk)
    for i, b in enumerate(BLK):
        if t < b['land']: continue
        d0 = 14.5 + (3 - i) * .12
        dk = seg(t, d0, d0 + .3)
        if dk >= 1: continue
        settle = 1 - out_back(seg(t, b['land'], b['land'] + .25), 2.2) if t < b['land'] + .25 else 0
        for (x, y, w, h), im in zip(b['rects'], b['site']):
            c = pixelate(im, 1 + 22 * dk * dk)
            paste(vp, x * f_, (y * K + settle * 5) * SS, c, np.ones(c.shape[:2] + (1,), np.float32) * (1 - dk))
    onion = sm(seg(t, 8.95, 9.3)) * (1 - sm(seg(t, 9.85, 10.0)))
    dif = sm(seg(t, 9.3, 9.6)) * (1 - sm(seg(t, 10.5, 10.75)))
    if onion > 0 or dif > 0:
        mix = vp * (1 - onion) + (PAGES * .5 + FIGS * .5) * onion
        vp[:] = mix * (1 - dif) + DIFFS * dif
    paste(img, PX * SS, PY * SS, vp, np.ones(vp.shape[:2] + (1,), np.float32))
    for row, rect in QR.items():
        a0 = QA0 + .1 + (row + 1) * .17 + .12
        a = sm(seg(t, a0, a0 + .18)) * (1 - sm(seg(t, 10.85, 11.1)))
        if a <= 0: continue
        x, y, w, h = rect
        X0, Y0, X1, Y1 = PX + x * K, PY + y * K, PX + (x + w) * K, PY + (y + h) * K
        ov = img.copy()
        cv2.rectangle(ov, (int(X0 * SS), int(Y0 * SS)), (int(X1 * SS) - 1, int(Y1 * SS) - 1), MINT, int(1.6 * SS), cv2.LINE_AA)
        img[:] = img * (1 - a) + ov * a
    track(img, t)
    # ---- the MCP path: Figma -> laptop -> page
    pa = sm(seg(t, 3.0, 3.3)) * (1 - sm(seg(t, 8.65, 8.95)))
    if pa > 0:
        p0 = (XA - 60, WY + WHh + 14); p2 = (LAP[0] - 40, LAP[1] - 34); p1 = ((p0[0] + p2[0]) / 2 + 30, p2[1] + 36)
        q0 = (LAP[0] + 40, LAP[1] - 34); q2 = (XP + 60, WY + WHh + 14); q1 = ((q0[0] + q2[0]) / 2 - 30, q0[1] + 36)
        dashed_path(img, (p0, p1, p2), pa, sm(seg(t, 3.0, 3.45)))
        dashed_path(img, (q0, q1, q2), pa, sm(seg(t, 3.25, 3.7)))
        mx, my = bez(p0, p1, p2, .45)
        put_text(img, 'MCP', mx - 20, my + 12, 20, tint(TDB, (255, 255, 255), .35), pa, 'Barlow-Bold.ttf', 'c')
    # ---- live
    browser(img, t)
    # ---- robot
    x, st = robot_state(t)
    robot(img, x, t, st)
    # ---- tokens in flight
    for i, (n, alias, hx) in enumerate(VARS):
        u = seg(t, tok_t(i), tok_t(i) + .4)
        if 0 < u < 1:
            e = sm(u)
            src = (FWX + 24, var_row_y(i) + 9)
            p = bez(src, (src[0] + 300, src[1] - 120), LAP, e)
            sz = lerp(14, 22, out_back(seg(u, 0, .3))) * (1 - .55 * e)
            soft_shadow(img, (p[0] - sz / 2) * SS, (p[1] - sz / 2) * SS, sz * SS, sz * SS, 3 * SS, .5 * (1 - e))
            fill(img, p[0] - sz / 2, p[1] - sz / 2, sz, sz, hexc(hx), 1 - clamp((e - .88) / .12), 3)
    # ---- blocks in flight: Figma -> pixels -> laptop -> pixels -> page
    for b in BLK:
        for j, ((x, y, w, h), fim, sim) in enumerate(zip(b['rects'], b['fig'], b['site'])):
            dj = j * .06
            src = (FX + (x + w / 2) * K, FY + (y + h / 2) * K)
            dst = (PX + (x + w / 2) * K, PY + (y + h / 2) * K)
            u = seg(t, b['t'] + .14 + dj, b['t'] + .5 + dj)
            if 0 < u < 1:
                e = sm(u); lift = out_back(seg(t, b['t'] + .14 + dj, b['t'] + .26 + dj))
                p = bez(src, (LAP[0] - 60, src[1] - 30), LAP, e)
                s = lerp(1.0 + .06 * lift, min(.16, 60 / max(w * K, 1)) if w * K > 300 else .16, e ** 1.3)
                flying(img, fim, p[0], p[1], s, 1 + 28 * e * e, 1 - clamp((e - .85) / .15), .7 * (1 - e) + .2)
            u = seg(t, b['t'] + .66 + dj, b['land'] + dj * .5)
            if 0 < u < 1:
                e = sm(u)
                p = bez(LAP, (LAP[0] + 60, dst[1] - 30), dst, e)
                s = lerp(.16, 1.0, e ** .8)
                flying(img, sim, p[0], p[1], s, 1 + 28 * (1 - e) ** 2, clamp(e / .12), .6 * (1 - e) + .15)
    return img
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
