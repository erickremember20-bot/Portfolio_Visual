"""ThumbDrop case, "4 estados": one canvas, four states. 16 s seamless loop.

Real editor screens (step1..step4, 2880x1800 captures). The canvas stays in place; the side panel changes per step.
Every step: the camera goes to the panel, the step becomes a check, the next step lifts off the track and the panel
slides to its state; then the camera goes to the canvas, where the step's effect happens:
  1 -> 2  AI ring on the art-direction card "Dramático", a light blade reveals the filtered canvas
  2 -> 3  the editor's own before/after slider sweeps to the titled canvas; a glint runs over each title line
  3 -> 4  the frame (logo, blue line, timer) draws itself on; then "Baixar PNG"
  end     the window splits into the four real states side by side, then collapses back to step 1 (loop)

usage: python3 quatro_estados.py SCREENS_DIR OUT.mp4
"""
import cv2, numpy as np, sys, math, subprocess, os

A = sys.argv[1]; OUT = sys.argv[2]
FPS, T = 30, 16.0
OW, OH = 1920, 1080
SS = 1.5
WW, WH = int(OW * SS), int(OH * SS)
Q = .8                                   # working scale of the screens (2880 -> 2304)
SW, SH_ = int(2880 * Q), int(1800 * Q)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def sm(u): u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10)
def seg(t, a, b): return clamp((t - a) / (b - a))
def lerp(a, b, u): return a + (b - a) * u
def out_back(u, s=1.4):
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1
def q(*v): return [int(round(x * Q)) for x in v]

S = [cv2.resize(cv2.imread(os.path.join(A, 'step%d.jpg' % i)), (SW, SH_), interpolation=cv2.INTER_AREA).astype(np.float32)
     for i in range(1, 5)]
PX = int(2241 * Q); HY = int(175 * Q)                     # panel left edge, header bottom
CX0, CY0, CX1, CY1 = q(96, 412, 2144, 1564)               # canvas rect

# step 2 without its own slider handle (we draw ours while it sweeps)
s2 = S[1].copy()
hm = np.zeros(s2.shape[:2], np.uint8)
hx, hy, hr = q(957, 984, 46)
cv2.line(hm, (hx, CY0), (hx, CY1), 255, 7)
cv2.circle(hm, (hx, hy), hr + 4, 255, -1)
S2CLEAN = cv2.inpaint(s2.astype(np.uint8), hm, 5, cv2.INPAINT_TELEA).astype(np.float32)

# title glyphs on step 3 (white + yellow), for the glint
c3 = S[2].astype(int); b, g, r = c3[..., 0], c3[..., 1], c3[..., 2]
TXT = (((b > 200) & (g > 200) & (r > 200)) | ((r > 200) & (g > 170) & (b < 110))).astype(np.float32)
TXT[:CY0 + int(500 * Q)] = 0; TXT[:, CX0 + int(1450 * Q):] = 0; TXT[CY1:] = 0
TXT = cv2.GaussianBlur(TXT, (0, 0), 1.0)
LINES = [q(980, 1150), q(1150, 1340), q(1340, 1540)]      # y bands of BYD / SONG PRO / FLEX DM-I (screen px)

# frame overlay pixels (step 4 minus step 3) and their drawing order along the path
d4 = np.abs(S[3] - S[2]).sum(2)
FRM = np.clip((d4 - 30) / 60, 0, 1).astype(np.float32)
FRM[:HY] = 0; FRM[:, PX - 4:] = 0
yy, xx = np.mgrid[0:SH_, 0:SW].astype(np.float32)
LOGO = (xx < q(300)[0]) & (yy < q(620)[0])
TIMER = (xx > q(1800)[0]) & (yy > q(1380)[0])
top_y = q(560)[0]
x_start, x_end = q(300)[0], q(2120)[0]
P = np.where(yy < top_y, (xx - x_start) / (x_end - x_start) * .6, .6 + (yy - top_y) / (q(1380)[0] - top_y) * .4)
P = np.clip(P, 0, 1).astype(np.float32)

# active track item and buttons per step (screen px, measured on the captures)
ITEM = [q(2330, 327, 2787, 450), q(2330, 408, 2787, 531), q(2319, 495, 2805, 621), q(2330, 600, 2787, 723)]
BTN = [q(2337, 1656, 2781, 1749), q(2337, 1527, 2781, 1629), q(2337, 1659, 2781, 1758), q(2337, 1608, 2781, 1704)]
DRAM = q(2319, 798, 2550, 972)

# ------------------------------------------------------------------ window placement (frame px)
WX, WY, WWd, WHd = 192, 60, 1536, 960
K = WWd / SW                                               # frame px per working px
def s2f(x, y): return WX + x * K, WY + y * K

CYAN = np.array([255, 205, 60], np.float32)               # BGR
VIOL = np.array([245, 90, 160], np.float32)
ORNG = np.array([40, 110, 240], np.float32)

# ------------------------------------------------------------------ helpers
_rr = {}
def rrect(w, h, r):
    key = (w, h, int(r))
    if key not in _rr:
        ss = 4; m = np.zeros((h * ss, w * ss), np.uint8); R = max(1, min(int(r * ss), h * ss // 2, w * ss // 2))
        cv2.rectangle(m, (R, 0), (w * ss - R - 1, h * ss - 1), 255, -1)
        cv2.rectangle(m, (0, R), (w * ss - 1, h * ss - R - 1), 255, -1)
        for cx, cy in [(R, R), (w * ss - R - 1, R), (R, h * ss - R - 1), (w * ss - R - 1, h * ss - R - 1)]:
            cv2.circle(m, (cx, cy), R, 255, -1, cv2.LINE_AA)
        if len(_rr) > 200: _rr.clear()
        _rr[key] = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    return _rr[key]

def paste(img, x, y, rgb, a):
    h, w = a.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    aa = a[y0 - y:y1 - y, x0 - x:x1 - x]
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - aa) + rgb[y0 - y:y1 - y, x0 - x:x1 - x] * aa

def soft_shadow(img, x, y, w, h, r, lift, k=1.0):
    blur = (10 + 40 * lift) * SS; dy = (6 + 30 * lift) * SS; alpha = (.25 + .3 * lift) * k
    pad = int(blur * 3)
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); m[pad:pad + h, pad:pad + w] = rrect(w, h, r)[..., 0]
    m = cv2.GaussianBlur(m, (0, 0), blur)[..., None]
    X, Y = int(x) - pad, int(y + dy) - pad
    x0, y0, x1, y1 = max(0, X), max(0, Y), min(img.shape[1], X + m.shape[1]), min(img.shape[0], Y + m.shape[0])
    if x1 > x0 and y1 > y0: img[y0:y1, x0:x1] *= (1 - alpha * m[y0 - Y:y1 - Y, x0 - X:x1 - X])

def star(m, x, y, rad, a=1.0):
    p = []
    for k in range(8):
        ang = k * math.pi / 4 - math.pi / 2; rr = rad if k % 2 == 0 else rad * .28
        p.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    cv2.fillPoly(m, [np.int32(np.array(p) * 4)], a, cv2.LINE_AA, shift=2)

def grad_ring(img, x0, y0, x1, y1, t, alpha, thick=5, rad=14):
    """animated cyan->violet gradient ring with bloom (AI acting)"""
    if alpha <= 0: return
    pad = 50
    X0, Y0 = x0 - pad, y0 - pad; w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    m = np.zeros((h, w), np.float32)
    rr = rrect(x1 - x0 + 2 * thick, y1 - y0 + 2 * thick, rad + thick)[..., 0] - np.pad(rrect(x1 - x0, y1 - y0, rad)[..., 0], thick)
    m[pad - thick:pad - thick + rr.shape[0], pad - thick:pad - thick + rr.shape[1]] = np.clip(rr, 0, 1)
    yy_, xx_ = np.mgrid[0:h, 0:w].astype(np.float32)
    ang = (np.arctan2(yy_ - h / 2, xx_ - w / 2) + t * 5) % (2 * math.pi)
    k = (np.sin(ang) * .5 + .5)[..., None]
    col = CYAN * k + VIOL * (1 - k)
    gl = cv2.GaussianBlur(m, (0, 0), 9)[..., None]
    sub = img[Y0:Y0 + h, X0:X0 + w]
    sub[:] = sub * (1 - m[..., None] * alpha) + col * m[..., None] * alpha + col * gl * 1.3 * alpha

def touch(img, x, y, age, sc):
    if age < 0 or age > .5: return
    a = min(1, age / .08) * (1 - max(0, (age - .18) / .32))
    rad = (18 + 12 * min(1, age / .2)) * sc
    ov = img.copy(); cv2.circle(ov, (int(x), int(y)), int(rad), (250, 250, 250), -1, cv2.LINE_AA)
    img[:] = img * (1 - .38 * a) + ov * .38 * a
    ov = img.copy(); cv2.circle(ov, (int(x), int(y)), int(rad + 8 * sc * min(1, age / .3)), (245, 245, 245), max(2, int(1.5 * sc)), cv2.LINE_AA)
    img[:] = img * (1 - .5 * a) + ov * .5 * a

# ------------------------------------------------------------------ background (cool light grey, as in the case)
def make_bg():
    yy_, xx_ = np.mgrid[0:WH, 0:WW].astype(np.float32)
    r = np.sqrt(((xx_ - WW * .5) / WW) ** 2 * 1.2 + ((yy_ - WH * .45) / WH) ** 2)
    c0 = np.array([196, 190, 186], np.float32); c1 = np.array([152, 146, 141], np.float32)
    u = np.clip(r * 1.5, 0, 1)[..., None]
    img = c0 * (1 - u) + c1 * u
    img += np.random.default_rng(5).normal(0, 2.0, img.shape).astype(np.float32)
    return img
BG = make_bg()

# ------------------------------------------------------------------ the editor window at time t (working px)
def panel_state(t):
    for i, tt in enumerate([1.55, 5.65, 9.7]):
        if t < tt: return i, None
        if t < tt + .5: return i, seg(t, tt, tt + .5)
    return 3, None

def editor(t):
    img = np.empty_like(S[0])
    # ---- left area (canvas side): its own state machine
    if t < 3.6: left = S[0]
    elif t < 4.5:                                          # light blade, 1 -> 2
        u = sm(seg(t, 3.6, 4.5)); bx = lerp(CX0 - 80, CX1 + 80, u)
        left = S[0].copy()
        left[:, :max(0, int(bx))] = S[1][:, :max(0, int(bx))]
        band = np.exp(-((np.arange(SW, dtype=np.float32) - bx) / 26) ** 2)[None, :, None]
        reg = (slice(CY0, CY1), slice(CX0, CX1))
        col = (CYAN * .5 + np.array([255, 255, 255], np.float32) * .5)
        left[reg] = left[reg] + band[:, CX0:CX1] * (col - left[reg]) * .85
    elif t < 6.7: left = S[1]
    elif t < 7.5:                                          # slider sweep, 2 -> 3
        u = sm(seg(t, 6.7, 7.5)); lx = int(lerp(CX1, CX0, u))
        left = S2CLEAN.copy()
        left[CY0:, lx:PX] = S[2][CY0:, lx:PX]
        left[:CY0] = S[1][:CY0]
        if CX0 < lx < CX1:
            cv2.line(left, (lx, CY0), (lx, CY1), (250, 250, 250), 3, cv2.LINE_AA)
            sh = left.copy(); cv2.circle(sh, (lx, hy + 6), hr, (0, 0, 0), -1, cv2.LINE_AA)
            left[:] = left * .8 + sh * .2
            cv2.circle(left, (lx, hy), hr, (250, 250, 250), -1, cv2.LINE_AA)
    elif t < 11.0: left = S[2]
    elif t < 12.0:                                         # the frame draws itself, 3 -> 4
        u = seg(t, 11.0, 12.0)
        logo = out_back(seg(t, 11.0, 11.35))
        prog = sm(seg(t, 11.15, 11.8))
        tim = out_back(seg(t, 11.7, 12.0))
        a = np.where(LOGO, clamp(logo * 1.2), np.where(TIMER, clamp(tim * 1.2), (P <= prog * 1.02).astype(np.float32)))
        a = (a * FRM)[..., None]
        left = S[2] * (1 - a) + S[3] * a
        # outside the canvas (timer guide chip) just crossfades
        left[CY1:] = S[2][CY1:] * (1 - u) + S[3][CY1:] * u
        # light at the drawing tip
        if 0 < prog < 1:
            tip = np.exp(-((P - prog) / .012) ** 2) * FRM
            left = left + cv2.GaussianBlur(tip, (0, 0), 6)[..., None] * CYAN * 1.6
    else: left = S[3]
    img[:] = left
    # glint over the title lines (step 3)
    for i, (y0, y1) in enumerate(LINES):
        a0 = 8.0 + .28 * i
        u = seg(t, a0, a0 + .55)
        if 0 < u < 1:
            gx = lerp(CX0 - 200, CX0 + int(1500 * Q), sm(u))
            yy_, xx_ = np.mgrid[y0:y1, CX0:PX].astype(np.float32)
            band = np.exp(-((xx_ - gx - (yy_ - y0) * .5) / 40) ** 2)
            img[y0:y1, CX0:PX] += (band * TXT[y0:y1, CX0:PX])[..., None] * 150
    # ---- right area (panel)
    i, u = panel_state(t)
    if u is None:
        img[HY:, PX:] = S[i][HY:, PX:]
    else:
        old, new = S[i][HY:, PX:], S[i + 1][HY:, PX:]
        uo, un = sm(seg(u, 0, .5)), sm(seg(u, .3, 1))
        h = old.shape[0]; d = int(40 * Q * 1.6)
        pan = np.empty_like(old); pan[:] = S[i][HY + 4, PX + 300]   # panel background
        oy = int(-d * uo); ny = int(d * (1 - un))
        o = old[max(0, -oy):h - max(0, oy)]
        pan[max(0, oy):max(0, oy) + o.shape[0]] = pan[max(0, oy):max(0, oy) + o.shape[0]] * uo + o * (1 - uo)
        n = new[:h - ny]
        pan[ny:] = pan[ny:] * (1 - un) + n * un
        img[HY:, PX:] = pan
    return img

# ------------------------------------------------------------------ camera
def F(x, y): return s2f(x, y)
PAN_C = (1262, 600)
CAN_C = (790, 590)
TIT_C = (650, 735)
BAI_C = (1320, 742)
CAMK = [(0.0, 960, 540, 1.0), (0.6, 960, 540, 1.0), (1.3, *PAN_C, 1.45), (2.9, *PAN_C, 1.45),
        (3.75, *CAN_C, 1.18), (5.0, *CAN_C, 1.18), (5.6, *PAN_C, 1.45), (6.35, *PAN_C, 1.45),
        (7.0, *CAN_C, 1.18), (7.5, *CAN_C, 1.18), (8.0, *TIT_C, 1.6), (8.85, *TIT_C, 1.6),
        (9.5, *PAN_C, 1.45), (10.6, *PAN_C, 1.45), (11.2, *CAN_C, 1.18), (12.0, *CAN_C, 1.18),
        (12.5, *BAI_C, 1.6), (13.05, *BAI_C, 1.6), (13.75, 960, 540, 1.0), (16.0, 960, 540, 1.0)]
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
GRID = [(594, 304), (1326, 304), (594, 736), (1326, 736)]
GS = .45
def window(img, content, cx, cy, sc, lift=.6, alpha=1.0):
    w, h = int(WWd * sc * SS), int(WHd * sc * SS)
    X, Y = cx * SS - w / 2, cy * SS - h / 2
    soft_shadow(img, X, Y, w, h, 16 * sc * SS, lift, alpha)
    c = cv2.resize(content, (w, h), interpolation=cv2.INTER_AREA)
    paste(img, X, Y, c, rrect(w, h, 16 * sc * SS) * alpha)

def scene(t):
    img = BG.copy()
    split = sm(seg(t, 13.4, 14.2)); merge = sm(seg(t, 14.9, 15.8))
    if split > 0:
        # four real states side by side; the live window (step 4) becomes the last cell
        if merge == 0:
            for k in [2, 1, 0]:
                g = GRID[k]
                window(img, S[k], lerp(960, g[0], split), lerp(540, g[1], split), lerp(1, GS, split), .5)
            window(img, S[3], lerp(960, GRID[3][0], split), lerp(540, GRID[3][1], split), lerp(1, GS, split), .6)
        else:
            # the other three slide behind step 1 while it grows back into the editor
            for k in [3, 2, 1]:
                g = GRID[k]; mm = sm(seg(merge, 0, .75))
                window(img, S[k], lerp(g[0], 960, mm), lerp(g[1], 540, mm), lerp(GS, GS * .85, mm), .5, 1 - sm(seg(merge, .35, .8)))
            g = GRID[0]
            window(img, S[0], lerp(g[0], 960, merge), lerp(g[1], 540, merge), lerp(GS, 1, merge), lerp(.5, .6, merge))
        return img
    ed = editor(t)
    # overlays drawn in working px on the editor image
    ov = ed
    # track item lifts when its step becomes active
    for i, t0 in [(1, 1.85), (2, 5.95), (3, 10.0)]:
        u = seg(t, t0, t0 + .7)
        if 0 < u < 1:
            x0, y0, x1, y1 = ITEM[i]
            crop = S[i][y0:y1, x0:x1].copy()
            bump = math.sin(math.pi * u) ** .8
            sc = 1 + .14 * bump * (1 if u < .5 else 1) + .03 * (out_back(seg(u, 0, .5)) - 1)
            w, h = int((x1 - x0) * sc), int((y1 - y0) * sc)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 6 * bump
            soft_shadow(ov, cx - w / 2, cy - h / 2, w, h, 10, bump * .8)
            paste(ov, cx - w / 2, cy - h / 2, cv2.resize(crop, (w, h), interpolation=cv2.INTER_CUBIC), rrect(w, h, 10))
    # AI acting on the art direction card
    ra = sm(seg(t, 2.55, 2.8)) * (1 - sm(seg(t, 3.7, 4.1)))
    if ra > 0:
        x0, y0, x1, y1 = DRAM
        grad_ring(ov, x0, y0, x1, y1, t, ra)
        m = np.zeros(ov.shape[:2], np.float32)
        for k, (dx, dy, rad, ph) in enumerate([(-14, -10, 18, 0), (x1 - x0 + 16, 20, 13, 1.7), (x1 - x0 - 30, y1 - y0 + 14, 15, 3.1)]):
            a = ra * (.6 + .4 * math.sin(t * 7 + ph))
            star(m, x0 + dx, y0 + dy, rad * (0.9 + .2 * math.sin(t * 5 + ph)), a)
        g = cv2.GaussianBlur(m, (0, 0), 5)
        ov += (m[..., None] * 255 + g[..., None] * (CYAN * .5 + VIOL * .5) * 1.6)
    # sparkles riding the blade
    if 3.6 <= t < 4.5:
        u = sm(seg(t, 3.6, 4.5)); bx = lerp(CX0 - 80, CX1 + 80, u)
        m = np.zeros(ov.shape[:2], np.float32)
        for k, fy in enumerate([.22, .5, .78]):
            star(m, bx + 10 * math.sin(t * 9 + k), lerp(CY0, CY1, fy), 16 + 4 * math.sin(t * 6 + k * 2), .9)
        ov += cv2.GaussianBlur(m, (0, 0), 4)[..., None] * (CYAN * .5 + VIOL * .5) * 1.5 + m[..., None] * 200
    # taps on the real controls
    def tap(rect, t0):
        x0, y0, x1, y1 = rect; touch(ov, (x0 + x1) / 2 + 40, (y0 + y1) / 2, t - t0, 1.6)
    tap(BTN[0], 1.4); tap(DRAM, 2.5); tap(BTN[1], 3.05); tap(BTN[2], 9.55); tap(BTN[3], 12.6)
    # the download button glows on press
    gl = math.sin(math.pi * seg(t, 12.6, 13.2))
    if gl > 0:
        x0, y0, x1, y1 = BTN[3]
        m = np.zeros(ov.shape[:2], np.float32); m[y0:y1, x0:x1] = 1
        ov += cv2.GaussianBlur(m, (0, 0), 18)[..., None] * ORNG * 1.2 * gl
    window(img, np.clip(ov, 0, 255), 960, 540, 1.0)
    return img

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
    if z > 1.15:
        bl = cv2.GaussianBlur(out, (0, 0), 1.0); out = out + (out - bl) * .35 * min(1, (z - 1.15) / .3)
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    only = os.environ.get('ONLY')
    if only:
        for s in only.split(','): cv2.imwrite(OUT.replace('.mp4', '_%s.png' % s), frame(float(s)))
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (OW, OH),
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                          '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
