"""Nega Nagô case: "A documentação" (the documentation). 17 s seamless loop, 1920x1080, 30 fps.

The camera reads the real documentation pages built in Nega_Nago_Final, page "08 · Documentação (portfólio)"
(real component instances, rules copied from the components' own descriptions in the file):
  00 Capa -> 01 Mapa (the braid thread links the four families, the cards rise) -> 02 Estados (a spotlight walks
  Default, Hover, Pressed, Disabled) -> 03 Anatomia (the terracotta beads come in one by one; the camera goes to the
  border drawn inside) -> 04 Correto e incorreto (green and red rings; push-in on 160 x 48 vs 164 x 52) ->
  05 Do token ao código (the published CSS types itself, the custom properties pop) -> pull back to the whole
  documentation -> back to the cover (last frame == first).

Inputs: 2x exports of the six frames, plus "base" exports with the animated layers hidden (mapa_base, anat_base,
tok_nocode). usage: python3 doc_nega.py EXPORT_DIR OUT.mp4 [ONLY=t1,t2 for QA stills]
"""
import cv2, numpy as np, sys, os, math, subprocess

D = sys.argv[1]; OUT = sys.argv[2]
ONLY = [float(x) for x in os.environ.get('ONLY', '').split(',') if x]
FPS, T = 30, 20.55
OW, OH = 1920, 1080
SS = 1.5
W, H = int(OW * SS), int(OH * SS)
PITCH = 1840                     # world units between page origins (page = 1600 x 1000 units, exports at 2 px/unit)
BG = np.float32([214, 223, 234])  # BGR of #EADFD6, the canvas around the pages

def L(n):
    im = cv2.imread(os.path.join(D, n + '.png')); assert im is not None, n
    return im.astype(np.float32)
PAGES = ['capa', 'mapa', 'estados', 'anat', 'cor', 'tok']
FULL = {k: L(k) for k in PAGES}
BASE = {'mapa': L('mapa_base'), 'anat': L('anat_base'), 'tok': L('tok_nocode')}
CREAM = np.float32([241, 248, 255])  # #FFF8F1 BGR

# ------------------------------------------------------------------ easing
def cl(x): return max(0.0, min(1.0, x))
def ss(x): x = cl(x); return x * x * x * (x * (x * 6 - 15) + 10)
def out_back(x, k=1.7): x = cl(x); x -= 1; return 1 + x * x * ((k + 1) * x + k)
def out_cubic(x): x = cl(x); return 1 - (1 - x) ** 3

# ------------------------------------------------------------------ page compositing (page px = 2 x units)
def rrect_mask(w, h, r):
    m = np.zeros((h, w), np.float32)
    cv2.rectangle(m, (r, 0), (w - r, h), 1, -1); cv2.rectangle(m, (0, r), (w, h - r), 1, -1)
    for cx, cy in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)):
        cv2.circle(m, (cx, cy), r, 1, -1, cv2.LINE_AA)
    return m

def paste(dst, src, mask, x, y, s=1.0, a=1.0, cx=None, cy=None):
    """Paste src (with 0-1 mask) into dst at page px (x, y), scaled by s about (cx, cy) in src coords."""
    if a <= 0.002 or s <= 0.01: return
    h, w = src.shape[:2]
    if cx is None: cx, cy = w / 2, h / 2
    if abs(s - 1) > 1e-3:
        M = np.float32([[s, 0, (1 - s) * cx], [0, s, (1 - s) * cy]])
        pad = int(max(w, h) * max(0, s - 1)) + 4
        M[:, 2] += pad
        src = cv2.warpAffine(src, M, (w + 2 * pad, h + 2 * pad), flags=cv2.INTER_LINEAR, borderValue=0)
        mask = cv2.warpAffine(mask, M, (w + 2 * pad, h + 2 * pad), flags=cv2.INTER_LINEAR, borderValue=0)
        x -= pad; y -= pad; h, w = src.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    m = (mask[y0 - y:y1 - y, x0 - x:x1 - x] * a)[..., None]
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - m) + src[y0 - y:y1 - y, x0 - x:x1 - x] * m

def shadow(dst, x, y, w, h, r, lift, k=1.0):
    """Soft shadow under a lifted card; grows with lift (0..1)."""
    if lift <= 0.01: return
    pad = 80
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    m[pad:pad + h, pad:pad + w] = rrect_mask(w, h, r)
    m = cv2.GaussianBlur(m, (0, 0), 10 + 26 * lift)
    sh = np.zeros(m.shape + (3,), np.float32); sh[:] = (12, 2, 41)
    paste(dst, sh, m, x - pad, y - pad + 18 * lift, a=0.22 * lift * k)

def region(img, x, y, w, h): return img[y:y + h, x:x + w].copy()

def diffmask(a, b, x, y, w, h, grow=3):
    d = np.abs(region(a, x, y, w, h) - region(b, x, y, w, h)).sum(2)
    m = (d > 18).astype(np.float32)
    m = cv2.dilate(m, np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8))
    return cv2.GaussianBlur(m, (0, 0), 1.2)

def U(v): return int(round(v * 2))   # units -> page px

# 01 Mapa
MAPA_COLS = [(96 + i * 352, 330, 332, 520) for i in range(4)]
T_MAPA = 2.4
def page_mapa(t):
    if t < T_MAPA: return BASE['mapa']
    im = BASE['mapa'].copy(); F = FULL['mapa']
    # braid thread: wipe left -> right
    p = ss((t - T_MAPA) / 0.9)
    x0, x1 = U(90), U(1510)
    xe = int(x0 + (x1 - x0) * p)
    if xe > x0:
        im[U(282):U(298), x0:xe] = F[U(282):U(298), x0:xe]
    for i, (x, y, w, h) in enumerate(MAPA_COLS):
        tb = T_MAPA + 0.18 + i * 0.22
        cx = x + 166
        # bead + stem pop
        bx, by, bw, bh = U(cx - 16), U(274), U(32), U(62)
        src = region(F, bx, by, bw, bh); mk = diffmask(F, BASE['mapa'], bx, by, bw, bh)
        e = (t - tb) / 0.35
        paste(im, src, mk, bx, by, s=out_back(e), a=cl(e * 3), cx=bw / 2, cy=U(16))
        # card rises from 40 units below
        tc = tb + 0.12; e = (t - tc) / 0.62
        if e <= 0: continue
        lift = 1 - out_cubic(e)
        X, Y, Wd, Ht = U(x), U(y), U(w), U(h)
        shadow(im, X, Y, Wd, Ht, U(20), 0.35 + 0.65 * lift, k=cl(e * 2) * (0.3 + 0.7 * lift))
        paste(im, region(F, X, Y, Wd, Ht), rrect_mask(Wd, Ht, U(20)), X, Y + U(46) * lift, s=1 + 0.03 * lift, a=cl(e * 2.2))
    return im

# 02 Estados: spotlight walks the four columns
EST_COLS = [(86 + i * 360, 362, 348, 440) for i in range(4)]
T_EST = 7.5; STEP = 0.5
def page_estados(t):
    F = FULL['estados']
    if t < T_EST - 0.3 or t > T_EST + 4 * STEP + 0.4: return F
    im = F.copy()
    k = (t - T_EST) / STEP
    on = cl((t - (T_EST - 0.3)) / 0.3) * cl(((T_EST + 4 * STEP + 0.4) - t) / 0.3)   # overall dim envelope
    for i, (x, y, w, h) in enumerate(EST_COLS):
        act = cl(1 - abs(k - i - 0.5) * 1.6) if 0 <= k + 0.3 else 0
        act = ss(act)
        X, Y, Wd, Ht = U(x), U(y), U(w), U(h)
        dim = on * (1 - act) * 0.62
        if dim > 0:
            im[Y:Y + Ht, X:X + Wd] = im[Y:Y + Ht, X:X + Wd] * (1 - dim) + CREAM * dim
        if act > 0.02:
            m = rrect_mask(Wd, Ht, U(18)); m = cv2.GaussianBlur(m, (0, 0), 3)
            src = region(F, X, Y, Wd, Ht)
            im[Y:Y + Ht, X:X + Wd] = im[Y:Y + Ht, X:X + Wd] * (1 - m[..., None]) + CREAM * m[..., None]
            shadow(im, X + U(10), Y + U(10), Wd - U(20), Ht - U(20), U(18), act * 0.8)
            paste(im, src, m, X, Y - U(8) * act, s=1 + 0.035 * act, a=1)
    return im

# 03 Anatomia: beads (pins) come in, legend columns rise
PINS = [  # line box (units), direction, bead box, legend column x
    ((410, 318, 14, 142), 'up', (392, 276, 48, 48), 96),
    ((632, 318, 14, 145), 'up', (614, 276, 48, 48), 448),
    ((1139, 318, 14, 175), 'up', (1121, 276, 48, 48), 800),
    ((1284, 520, 104, 16), 'right', (1380, 504, 48, 48), 1152)]
T_ANAT = 10.6
def page_anat(t):
    B = BASE['anat']; F = FULL['anat']
    if t < T_ANAT: return B
    im = B.copy()
    for i, ((lx, ly, lw, lh), d, (bx, by, bw, bh), gx) in enumerate(PINS):
        t0 = T_ANAT + i * 0.36
        p = ss((t - t0) / 0.32)
        X, Y, Wd, Ht = U(lx), U(ly), U(lw), U(lh)
        if p > 0:
            src = region(F, X, Y, Wd, Ht); mk = diffmask(F, B, X, Y, Wd, Ht, 2)
            g = np.zeros_like(mk)
            if d == 'up':
                cut = int(Ht * (1 - p)); g[cut:] = 1
            else:
                g[:, :int(Wd * p)] = 1
            paste(im, src, mk * g, X, Y)
        e = (t - t0 - 0.22) / 0.4
        BX, BY, BW, BH = U(bx), U(by), U(bw), U(bh)
        paste(im, region(F, BX, BY, BW, BH), diffmask(F, B, BX, BY, BW, BH, 2), BX, BY, s=out_back(e, 2.2), a=cl(e * 3))
        # legend column
        e2 = (t - t0 - 0.3) / 0.5
        if e2 > 0:
            GX, GY, GW, GH = U(gx), U(790), U(330), U(120)
            paste(im, region(F, GX, GY, GW, GH), diffmask(F, B, GX, GY, GW, GH, 2), GX, GY + U(18) * (1 - out_cubic(e2)), a=cl(e2 * 1.6))
    return im

# 04 Correto e incorreto: rings
CARDS = [((560, 270, 460, 300), True, 14.55), ((1060, 270, 460, 300), False, 14.8),
         ((560, 630, 460, 300), True, 15.55), ((1060, 630, 460, 300), False, 15.8)]
COR_END = 17.0
def ring(im, x, y, w, h, col, a, grow):
    pad = U(30)
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    cv2.rectangle(m, (pad - grow, pad - grow), (pad + w + grow, pad + h + grow), 1, U(4), cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 6)
    c = np.zeros(m.shape + (3,), np.float32); c[:] = col
    paste(im, c, np.clip(m * 1.6, 0, 1), x - pad, y - pad, a=a)
def page_cor(t):
    F = FULL['cor']
    if t < 14.4 or t > COR_END: return F
    im = F.copy()
    for (x, y, w, h), ok, t0 in CARDS:
        e = (t - t0)
        if e <= 0: continue
        X, Y, Wd, Ht = U(x), U(y), U(w), U(h)
        a = cl(e / 0.25) * (0.55 + 0.45 * math.exp(-e * 3)) * cl((COR_END - t) / 0.4)
        if not ok:   # short shake, then settle
            dx = U(7) * math.sin(e * 44) * math.exp(-e * 7) if e < 0.6 else 0
            if abs(dx) > 0.5:
                src = region(F, X, Y, Wd, Ht); m = rrect_mask(Wd, Ht, U(16))
                im[Y:Y + Ht, X:X + Wd] = CREAM
                paste(im, src, m, X + dx, Y)
        ring(im, X, Y, Wd, Ht, (4, 148, 45) if ok else (15, 32, 107), a, int(U(6) * math.exp(-e * 2)))
    return im

# 05 Token -> code: the CSS types itself, the custom properties pop
T_TOK = 17.35
CODE_LINES = [(740, 344 + 40 * i, w, 31) for i, w in enumerate((389, 475, 677, 15))]
def page_tok(t):
    B = BASE['tok']; F = FULL['tok']
    if t < T_TOK: return B
    im = B.copy()
    tt = T_TOK
    for (x, y, w, h) in CODE_LINES:
        dur = 0.05 + w / 2600
        p = cl((t - tt) / dur)
        X, Y, Wd, Ht = U(x), U(y - 4), U(w), U(h + 8)
        xe = int(Wd * p)
        if xe > 0: im[Y:Y + Ht, X:X + xe] = F[Y:Y + Ht, X:X + xe]
        if 0 < p < 1 or (p >= 1 and (t - tt - dur) < 0.12 and w == 15):
            cv2.rectangle(im, (X + xe + 4, Y + 6), (X + xe + 10, Y + Ht - 6), (211, 234, 255), -1)
        tt += dur + 0.05
    for i in range(7):
        x = 96 + i * 200
        e = (t - (T_TOK + 0.3 + i * 0.08)) / 0.4
        X, Y, Wd, Ht = U(x - 6), U(694), U(196), U(170)
        paste(im, region(F, X, Y, Wd, Ht), diffmask(F, B, X, Y, Wd, Ht, 2), X, Y, s=0.6 + 0.4 * out_back(e), a=cl(e * 3),
              cx=Wd / 2, cy=U(54))
    return im

DYN = {'mapa': page_mapa, 'estados': page_estados, 'anat': page_anat, 'cor': page_cor, 'tok': page_tok}

# ------------------------------------------------------------------ mip levels for clean down-scaling
def mips(im):
    lv = [im]
    while lv[-1].shape[1] > 400: lv.append(cv2.pyrDown(lv[-1]))
    return lv
STATIC_MIPS = {}
def page_img(k, t, s):
    """Image for page k at time t and the level whose scale is closest above s (px per page px)."""
    if k in DYN:
        im = DYN[k](t)
        if im is FULL.get(k) or im is BASE.get(k):
            key = (k, id(im))
            if key not in STATIC_MIPS: STATIC_MIPS[key] = mips(im)
            lv = STATIC_MIPS[key]
        else:
            lv = [im]
            while s * (2 ** len(lv)) < 0.55 and lv[-1].shape[1] > 400: lv.append(cv2.pyrDown(lv[-1]))
    else:
        key = (k, 'full')
        if key not in STATIC_MIPS: STATIC_MIPS[key] = mips(FULL[k])
        lv = STATIC_MIPS[key]
    n = 0
    while n + 1 < len(lv) and s * (2 ** (n + 1)) <= 0.9: n += 1
    return lv[n], 2 ** n

# page shadow sprite (units 0.25)
SH = np.zeros((1000 // 4 + 80, 1600 // 4 + 80), np.float32)
SH[40:40 + 250, 40:40 + 400] = 1
SH = cv2.GaussianBlur(SH, (0, 0), 9)

GRAIN = np.random.default_rng(3).normal(0, 2.0, (H, W, 1)).astype(np.float32)

# ------------------------------------------------------------------ camera (world units; z = output px per unit)
def P(i): return i * PITCH + 800
OV = (5 * PITCH + 1600) / 2
def Q(i, x, y, z): return (P(i) - 800 + x, y, z)
KEYS = [(0.0,) + Q(0, 800, 500, 0.96), (1.3,) + Q(0, 800, 500, 0.985),
        (2.3,) + Q(1, 800, 540, 1.12), (3.55,) + Q(1, 800, 545, 1.14),           # thread, beads, cards rise
        (4.45,) + Q(1, 560, 600, 1.75), (4.95,) + Q(1, 575, 600, 1.75),         # Ações + Seleção up close
        (5.75,) + Q(1, 1050, 600, 1.75), (6.2,) + Q(1, 1060, 600, 1.75),        # Entrada + Estrutura
        (7.15,) + Q(2, 800, 560, 1.2),
        (7.7,) + Q(2, 540, 580, 1.85), (9.3,) + Q(2, 1060, 580, 1.85),          # camera walks with the spotlight
        (10.35,) + Q(3, 800, 540, 1.12), (12.25,) + Q(3, 800, 545, 1.14),       # beads
        (12.95,) + Q(3, 1330, 528, 2.35), (13.55,) + Q(3, 1335, 528, 2.4),      # the border drawn inside
        (14.4,) + Q(4, 800, 560, 1.12), (15.05,) + Q(4, 800, 565, 1.14),
        (15.6,) + Q(4, 1040, 690, 1.74), (16.4,) + Q(4, 1044, 688, 1.77),        # 160 x 48 vs 164 x 52
        (17.2,) + Q(5, 800, 560, 1.2), (18.7,) + Q(5, 800, 565, 1.22),         # the CSS types itself
        (19.3, OV, 500, 0.172), (19.5, OV, 500, 0.172),                        # the whole documentation
        (20.55,) + Q(0, 800, 500, 0.96)]
def cam(t):
    for (t0, x0, y0, z0), (t1, x1, y1, z1) in zip(KEYS, KEYS[1:]):
        if t0 <= t <= t1:
            e = ss((t - t0) / (t1 - t0)) if t1 > t0 else 1
            lz = math.log(z0) + (math.log(z1) - math.log(z0)) * e
            z = math.exp(lz)
            # keep the motion even on screen when zoom changes a lot: interpolate position in "zoom-weighted" space
            if abs(math.log(z1 / z0)) > 0.4:
                wgt = (1 / z - 1 / z0) / (1 / z1 - 1 / z0) if abs(1 / z1 - 1 / z0) > 1e-9 else e
                wgt = cl(wgt)
            else:
                wgt = e
            return x0 + (x1 - x0) * wgt, y0 + (y1 - y0) * wgt, z
    return KEYS[-1][1:]

def render(t):
    cx, cy, z = cam(t)
    zs = z * SS
    img = np.empty((H, W, 3), np.float32); img[:] = BG
    left, top = cx - W / zs / 2, cy - H / zs / 2
    for i, k in enumerate(PAGES):
        px = i * PITCH
        sx0 = (px - left) * zs; sy0 = (0 - top) * zs
        if sx0 > W or sx0 + 1600 * zs < 0: continue
        # shadow
        M = np.float32([[zs * 4, 0, sx0 - 40 * zs * 4 + 10 * zs], [0, zs * 4, sy0 - 40 * zs * 4 + 22 * zs]])
        shm = cv2.warpAffine(SH, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)[..., None]
        img = img * (1 - 0.20 * shm) + np.float32([40, 30, 60]) * 0.20 * shm
        s = zs / 2
        im, f = page_img(k, t, s)
        sc = s * f
        M = np.float32([[sc, 0, sx0], [0, sc, sy0]])
        flag = cv2.INTER_LANCZOS4 if sc > 1.05 else cv2.INTER_LINEAR
        cv2.warpAffine(im, M, (W, H), dst=img, flags=flag, borderMode=cv2.BORDER_TRANSPARENT)
    img += GRAIN * 0.5
    return img, z

def frame(t):
    # short motion blur only while the camera moves
    c0 = cam(t); c1 = cam(min(T, t + 1 / FPS))
    v = math.hypot((c1[0] - c0[0]) * c0[2], (c1[1] - c0[1]) * c0[2]) + abs(math.log(c1[2] / c0[2])) * 900
    if v > 40:
        acc = None
        for o in (-0.15, -0.075, 0, 0.075, 0.15):
            im, z = render((t + o / FPS) % T)
            acc = im if acc is None else acc + im
        img = acc / 5
    else:
        img, z = render(t)
    out = cv2.resize(np.clip(img, 0, 255), (OW, OH), interpolation=cv2.INTER_AREA)
    if z > 1.2:
        bl = cv2.GaussianBlur(out, (0, 0), 1.0)
        out = out + (out - bl) * min(0.5, (z - 1.2) * 0.4)
    return np.clip(out, 0, 255).astype(np.uint8)

if ONLY:
    for t in ONLY:
        cv2.imwrite(OUT.replace('.mp4', '_%05.2f.png' % t), frame(t))
    sys.exit()

N = int(round(T * FPS))
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (OW, OH),
                      '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
                      '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(N):
    p.stdin.write(frame(n / FPS).tobytes())
    if n % 60 == 0: print(n, '/', N, flush=True)
p.stdin.close(); p.wait()
print('done', OUT)
