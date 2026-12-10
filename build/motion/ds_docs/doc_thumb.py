"""ThumbDrop case: "A documentação" (the documentation). Seamless loop, 1920x1080, 30 fps.

The camera reads the real documentation pages built in Thumbdrop_mockups, page "08 · Documentação (portfólio)"
(real component instances; rules copied from the components' descriptions and the file's handoff frames).
Its own motion language (principle 9): the pages are stops of the product's Trilha. A blue dashed line, the
product's "you are here" colour, runs along the top of the world from one page's Atual marker to the next, the
camera follows its head, and every arrival pulses the Focus/Ring token around the Atual stop.
  00 Capa -> 01 Mapa (each column receives its colour from its bar) -> 02 Estados (a focus ring walks the trilha;
  each Padrão button lifts and lands in the Desabilitado column, losing its orange) -> 03 Anatomia (markers,
  guides and legend come in together) -> 04 Correto e incorreto (the second orange lights up and is flagged) ->
  05 Um modo, duas escalas (a blue blade switches the panel to Mobile mode: wider, smaller text; the Mobile
  column of the token table fills in) -> pull back to the whole documentation (the trilha line resets) -> cover.

Inputs: 2x exports of the six frames + anat_base (markers, guides, legend, ghost hidden) and tok_base (Mobile
values hidden). usage: python3 doc_thumb.py EXPORT_DIR OUT.mp4 [ONLY=t1,t2 for QA stills]
"""
import cv2, numpy as np, sys, os, math, subprocess

D = sys.argv[1]; OUT = sys.argv[2]
ONLY = [float(x) for x in os.environ.get('ONLY', '').split(',') if x]
FPS = 30
OW, OH = 1920, 1080
SS = 1.5
W, H = int(OW * SS), int(OH * SS)
PITCH = 1840
BG = np.float32([13, 8, 6])          # canvas around the pages, a step darker than Surface/Ink (#0B0D14)
CARD = np.float32([34, 26, 23])      # Surface/Card #171A22 (BGR)
BLUE = (254, 140, 28)                # Brand/Blue #1C8CFE
RING = (255, 178, 92)                # Focus/Ring #5CB2FF
GREEN = (168, 211, 34)               # Feedback/Success #22D3A8
RED = (109, 77, 255)                 # Feedback/Danger #FF4D6D

def L(n):
    im = cv2.imread(os.path.join(D, n + '.png')); assert im is not None, n
    return im.astype(np.float32)
PAGES = ['capa', 'mapa', 'estados', 'anat', 'cor', 'tok']
FULL = {k: L(k) for k in PAGES}
BASE = {'anat': L('anat_base'), 'tok': L('tok_base')}

def cl(x): return max(0.0, min(1.0, x))
def ss(x): x = cl(x); return x * x * x * (x * (x * 6 - 15) + 10)
def out_back(x, k=1.7): x = cl(x); x -= 1; return 1 + x * x * ((k + 1) * x + k)
def out_cubic(x): x = cl(x); return 1 - (1 - x) ** 3
def U(v): return int(round(v * 2))

def rrect_mask(w, h, r):
    m = np.zeros((h, w), np.float32)
    cv2.rectangle(m, (r, 0), (w - r, h), 1, -1); cv2.rectangle(m, (0, r), (w, h - r), 1, -1)
    for cx, cy in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)):
        cv2.circle(m, (cx, cy), r, 1, -1, cv2.LINE_AA)
    return m

def paste(dst, src, mask, x, y, s=1.0, a=1.0, cx=None, cy=None):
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
    if lift <= 0.01: return
    pad = 80
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    m[pad:pad + h, pad:pad + w] = rrect_mask(w, h, r)
    m = cv2.GaussianBlur(m, (0, 0), 10 + 26 * lift)
    sh = np.zeros(m.shape + (3,), np.float32)
    paste(dst, sh, m, x - pad, y - pad + 18 * lift, a=0.55 * lift * k)

def region(img, x, y, w, h): return img[y:y + h, x:x + w].copy()

def diffmask(a, b, x, y, w, h, grow=3):
    d = np.abs(region(a, x, y, w, h) - region(b, x, y, w, h)).sum(2)
    m = (d > 18).astype(np.float32)
    m = cv2.dilate(m, np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8))
    return cv2.GaussianBlur(m, (0, 0), 1.2)

def ring_px(im, x, y, w, h, r, col, a, grow, th=4):
    """Glowing rounded-rect outline in page px."""
    if a <= 0.01: return
    pad = 60
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    g = int(grow)
    outer = np.zeros_like(m); inner = np.zeros_like(m)
    outer[pad - g - th:pad + h + g + th, pad - g - th:pad + w + g + th] = rrect_mask(w + 2 * (g + th), h + 2 * (g + th), r + g + th)
    inner[pad - g:pad + h + g, pad - g:pad + w + g] = rrect_mask(w + 2 * g, h + 2 * g, r + g)
    m = np.clip(outer - inner, 0, 1)
    glow = cv2.GaussianBlur(m, (0, 0), 8)
    c = np.zeros(m.shape + (3,), np.float32); c[:] = col
    paste(im, c, np.clip(m + glow * 0.9, 0, 1), x - pad, y - pad, a=a)

# ------------------------------------------------------------------ timeline
T_CAPA_END = 1.5
TR = [(1.5, 2.55), (5.45, 6.45), (9.75, 10.75), (13.75, 14.75), (17.55, 18.55)]   # transitions page i -> i+1
ARRIVE = [t1 for _, t1 in TR]
T = 24.0

# 01 Mapa: each column receives its colour from its bar
MAPA = [(96 + i * 360, 399, 336, 502) for i in range(4)]
T_MAPA = 2.75
def page_mapa(t):
    F = FULL['mapa']
    if t > T_MAPA + 3 * 0.42 + 0.8: return F
    im = F.copy()
    for i, (x, y, w, h) in enumerate(MAPA):
        X, Y, Wd, Ht = U(x), U(y), U(w), U(h)
        src = region(F, X, Y, Wd, Ht)
        g = cv2.cvtColor(src.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
        grey = CARD + (g - g.min()) * 0.45            # flat, colourless card
        p = (t - (T_MAPA + i * 0.42)) / 0.75
        e = out_cubic(p)
        yy = np.arange(Ht, dtype=np.float32)[:, None]
        edge = e * (Ht + U(60))
        m = np.clip((edge - yy) / U(60), 0, 1)[..., None] if p > 0 else np.zeros((Ht, 1, 1), np.float32)
        im[Y:Y + Ht, X:X + Wd] = grey * (1 - m) + src * m
        if 0 < p < 1:   # light at the colour front
            band = np.exp(-((yy - edge + U(30)) / U(18)) ** 2)[..., None] * (1 - p) * 0.5
            im[Y:Y + Ht, X:X + Wd] += band * 120
    return im

# 02 Estados: a focus ring walks the trilha, then each Padrão button lifts into the Desabilitado column
EST_L = [(128, 479 + k * 125, 403, 85) for k in range(3)]
EST_P = [(892, 511, 288, 49), (892, 599, 288, 52), (892, 687, 288, 49)]
T_RING = 6.85; T_DRAIN = 8.35
def page_estados(t):
    F = FULL['estados']
    if t < 6.0 or t > T_DRAIN + 2 * 0.3 + 1.0: return F
    im = F.copy()
    # the Desabilitado slots are empty until each lifted button lands
    for k, (x, y, w, h) in enumerate(EST_P):
        land = T_DRAIN + k * 0.3 + 0.62
        if t < land:
            X, Y, Wd, Ht = U(x + 300), U(y - 2), U(w), U(h + 4)
            im[Y:Y + Ht, X:X + Wd] = CARD
    # focus ring on the trilha rows
    for k, (x, y, w, h) in enumerate(EST_L):
        t0 = T_RING + k * 0.42
        a = cl((t - t0) / 0.12) * cl((t0 + 0.5 - t) / 0.15)
        ring_px(im, U(x), U(y), U(w), U(h), U(13), RING, a * 0.95, U(5), th=4)
    # lift and drain
    for k, (x, y, w, h) in enumerate(EST_P):
        t0 = T_DRAIN + k * 0.3
        p = (t - t0) / 0.62
        if p <= 0 or p > 1.25: continue
        X, Y, Wd, Ht = U(x), U(y), U(w), U(h)
        src = region(F, X, Y, Wd, Ht); dis = region(F, X + U(300), Y, Wd, Ht)
        e = ss(p); lift = math.sin(cl(p) * math.pi)
        drain = ss((p - 0.25) / 0.7)
        img = src * (1 - drain) + dis * drain
        m = rrect_mask(Wd, Ht, U(10))
        if p <= 1:
            shadow(im, X + U(300) * e, Y - U(14) * lift, Wd, Ht, U(10), 0.8 * lift)
            paste(im, img, m, X + U(300) * e, Y - U(14) * lift, s=1 + 0.06 * lift)
        else:
            paste(im, dis, m, X + U(300), Y)
    return im

# 03 Anatomia: markers pop, guides draw, legend rows rise
PINS = [  # guide (x, y, w, h, dir), marker box, legend row (y, h)
    ((152, 618, 124, 4, 'r'), (128, 596), (345, 112)),
    ((562, 380, 4, 92, 'd'), (540, 356), (469, 112)),
    ((152, 748, 124, 4, 'r'), (128, 726), (593, 112)),
    ((298, 380, 4, 92, 'd'), (276, 356), (717, 112)),
    ((648, 778, 82, 4, 'l'), (704, 756), (841, 72))]
T_ANAT = 11.0; DP = 0.42
def page_anat(t):
    B = BASE['anat']; F = FULL['anat']
    if t < T_ANAT: return B
    if t > T_ANAT + 5 * DP + 0.9: return F
    im = B.copy()
    for i, ((gx, gy, gw, gh, d), (mx, my), (ly, lh)) in enumerate(PINS):
        t0 = T_ANAT + i * DP
        e = (t - t0) / 0.4
        MX, MY = U(mx - 4), U(my - 4)
        paste(im, region(F, MX, MY, U(56), U(56)), diffmask(F, B, MX, MY, U(56), U(56), 2), MX, MY, s=out_back(e, 2.2), a=cl(e * 3))
        p = ss((t - t0 - 0.15) / 0.35)
        if p > 0:
            X, Y, Wd, Ht = U(gx - 4), U(gy - 4), U(gw + 8), U(gh + 8)
            mk = diffmask(F, B, X, Y, Wd, Ht, 2); g = np.zeros_like(mk)
            if d == 'r': g[:, :int(Wd * p)] = 1
            elif d == 'l': g[:, int(Wd * (1 - p)):] = 1
            else: g[:int(Ht * p)] = 1
            paste(im, region(F, X, Y, Wd, Ht), mk * g, X, Y)
        if i == 3:   # the Marca slot (dashed, off by default) appears with its marker
            q = cl((t - t0 - 0.35) / 0.3)
            X, Y = U(250), U(468)
            paste(im, region(F, X, Y, U(100), U(100)), diffmask(F, B, X, Y, U(100), U(100), 2), X, Y, a=q)
        e2 = (t - t0 - 0.1) / 0.5
        if e2 > 0:
            X, Y, Wd, Ht = U(896), U(ly - 6), U(620), U(lh + 8)
            paste(im, region(F, X, Y, Wd, Ht), diffmask(F, B, X, Y, Wd, Ht, 2), X, Y + U(16) * (1 - out_cubic(e2)), a=cl(e2 * 1.8))
    return im

# 04 Correto e incorreto
T_A = 15.05; T_B = 16.55
def page_cor(t):
    F = FULL['cor']
    if t < 14.6 or t > 17.8: return F
    im = F.copy()
    # row A, incorrect: Baixar is still neutral until it lights up
    if t < T_A + 0.45:
        X, Y, Wd, Ht = U(1088), U(444), U(150), U(40)
        im[Y:Y + Ht, X:X + Wd] = region(F, U(584), Y, Wd, Ht)
    else:
        f = math.exp(-(t - T_A - 0.45) * 6) * 0.6        # flash as it lights up
        X, Y, Wd, Ht = U(1088), U(444), U(147), U(40)
        im[Y:Y + Ht, X:X + Wd] += f * 120
    def flag(x, y, ok, t0):
        e = t - t0
        if e <= 0: return
        a = cl(e / 0.2) * (0.5 + 0.5 * math.exp(-e * 3)) * cl((17.8 - t) / 0.35)
        ring_px(im, U(x), U(y), U(440), U(270), U(16), GREEN if ok else RED, a, U(4) * math.exp(-e * 2.5), th=3)
    flag(560, 340, True, T_A - 0.25)
    flag(1064, 340, False, T_A + 0.55)
    flag(560, 650, True, T_B)
    flag(1064, 650, False, T_B + 0.3)
    # row B, incorrect: the translucent button flickers, never reads as a clear state
    e = t - (T_B + 0.3)
    if 0 < e < 0.9:
        X, Y, Wd, Ht = U(1088), U(762), U(392), U(49)
        k = 0.55 * abs(math.sin(e * 10)) * math.exp(-e * 2.5)
        im[Y:Y + Ht, X:X + Wd] = im[Y:Y + Ht, X:X + Wd] * (1 - k) + CARD * k
    return im

# 05 Um modo, duas escalas
DP_ = (96, 410, 320, 293); MP_ = (464, 410, 390, 284)
T_MODE = 18.95; T_ROWS = 20.25
MOB = [(1396, 400 + 48 * k, 48, 32) for k in range(6)]
def page_tok(t):
    B = BASE['tok']; F = FULL['tok']
    im = (B if t < T_ROWS + 6 * 0.16 + 0.4 else F).copy()
    # the Mobile panel: first a copy of the Desktop one, then a blue blade switches the mode
    X, Y, Wd, Ht = U(MP_[0] - 30), U(MP_[1] - 10), U(MP_[2] + 60), U(MP_[3] + 60)
    real = region(F, X, Y, Wd, Ht)
    dX, dY = U(DP_[0] - 30), U(DP_[1] - 10)
    dpan = region(F, dX, dY, U(DP_[2] + 60), U(DP_[3] + 60))
    before = np.empty_like(real); before[:] = F[U(960), U(40)]          # page ink
    hh, ww = min(Ht, dpan.shape[0]), min(Wd, dpan.shape[1])
    before[:hh, :ww] = dpan[:hh, :ww]
    p = ss((t - T_MODE) / 0.75)
    xs = int(Wd * p)
    cur = before.copy()
    if xs > 0: cur[:, :xs] = real[:, :xs]
    if 0 < p < 1:
        xx = np.arange(Wd, dtype=np.float32)[None, :]
        blade = np.exp(-((xx - xs) / U(10)) ** 2)[..., None]
        cur = cur + blade * np.float32(RING) * 0.9
    im[Y:Y + Ht, X:X + Wd] = cur
    # Mobile column of the table fills in, row by row
    for k, (x, y, w, h) in enumerate(MOB):
        e = (t - (T_ROWS + k * 0.16)) / 0.3
        if e <= 0 or t >= T_ROWS + 6 * 0.16 + 0.4: continue
        Xc, Yc, Wc, Hc = U(x), U(y), U(w), U(h)
        paste(im, region(F, Xc, Yc, Wc, Hc), diffmask(F, B, Xc, Yc, Wc, Hc, 2), Xc, Yc + U(8) * (1 - out_cubic(e)), a=cl(e * 2))
    return im

DYN = {'mapa': page_mapa, 'estados': page_estados, 'anat': page_anat, 'cor': page_cor, 'tok': page_tok}

def mips(im):
    lv = [im]
    while lv[-1].shape[1] > 400: lv.append(cv2.pyrDown(lv[-1]))
    return lv
STATIC_MIPS = {}
def page_img(k, t, s):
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

SH = np.zeros((1000 // 4 + 80, 1600 // 4 + 80), np.float32)
SH[40:40 + 250, 40:40 + 400] = 1
SH = cv2.GaussianBlur(SH, (0, 0), 10)
GRAIN = np.random.default_rng(5).normal(0, 2.0, (H, W, 1)).astype(np.float32)

# ambient light on the canvas (world-space, two soft blue pools)
def ambient(left, top, zs):
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    wx = left + xx / zs; wy = top + yy / zs
    a = np.zeros_like(wx)
    for cx, cy, r in ((2600, 1400, 2400), (7600, -300, 2600)):
        a += np.exp(-(((wx - cx) ** 2 + (wy - cy) ** 2) / (r * r)))
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.float32(BLUE) * 0.06 * a

# ------------------------------------------------------------------ the trilha line (world units)
def marker(i): return (1040, 187) if i == 0 else (i * PITCH + 936, 56)
TOPY = 24
def path(i):
    (x0, y0), (x1, y1) = marker(i), marker(i + 1)
    return [(x0, y0), (x0, TOPY), (x1, TOPY), (x1, y1)]
def plen(pts): return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
def cut(pts, d):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if d <= l:
            f = d / l if l else 1; out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); return out, out[-1]
        d -= l; out.append(b)
    return out, out[-1]
T_RESET = (21.75, 22.6)
def line_state(t):
    """List of (polyline, head or None) in world units."""
    segs = []
    for i, (t0, t1) in enumerate(TR):
        pts = path(i)
        if t >= t1: segs.append((pts, None))
        elif t > t0:
            d = plen(pts) * ss((t - t0) / (t1 - t0)); segs.append((cut(pts, d)[0], cut(pts, d)[1]))
    return segs
def line_alpha(t): return 1 - ss((t - T_RESET[0]) / (T_RESET[1] - T_RESET[0]))

def draw_line(img, t, left, top, zs):
    a = line_alpha(t)
    if a <= 0.01: return img
    lay = np.zeros((H, W), np.float32); head = np.zeros((H, W), np.float32)
    th = max(1, int(round(3 * zs)))
    for pts, hd in line_state(t):
        sp = [((x - left) * zs, (y - top) * zs) for x, y in pts]
        # dashes 12 / 9 units, indexed along the whole polyline (stable while it grows)
        acc = 0.0
        for (ax, ay), (bx, by) in zip(sp, sp[1:]):
            l = math.hypot(bx - ax, by - ay)
            if l < 1e-3: continue
            P_ = 21 * zs
            k0 = int(acc // P_); k1 = int((acc + l) // P_) + 1
            for k in range(k0, k1 + 1):
                d0 = max(0.0, k * P_ - acc); d1 = min(l, k * P_ + 12 * zs - acc)
                if d1 <= d0: continue
                p0 = (ax + (bx - ax) * d0 / l, ay + (by - ay) * d0 / l); p1 = (ax + (bx - ax) * d1 / l, ay + (by - ay) * d1 / l)
                cv2.line(lay, (int(p0[0] * 4), int(p0[1] * 4)), (int(p1[0] * 4), int(p1[1] * 4)), 1.0, th, cv2.LINE_AA, 2)
            acc += l
        if hd is not None:
            hx, hy = (hd[0] - left) * zs, (hd[1] - top) * zs
            cv2.circle(head, (int(hx * 4), int(hy * 4)), int(9 * zs * 4), 1.0, -1, cv2.LINE_AA, 2)
    glow = cv2.GaussianBlur(lay + head, (0, 0), 6 * zs + 2)
    col_line = np.float32(BLUE); col_ring = np.float32(RING)
    m = np.clip(lay, 0, 1)[..., None] * 0.95 * a
    img = img * (1 - m) + col_line * m
    img = img + (glow[..., None] * col_ring * 0.55 + head[..., None] * 255 * 0.9) * a
    return img

def arrival_rings(img, t, left, top, zs):
    for i, ta in enumerate(ARRIVE):
        e = t - ta
        if e < -0.05 or e > 0.9: continue
        a = cl((e + 0.05) / 0.1) * math.exp(-max(0, e) * 3.2)
        g = 3 + 10 * out_cubic(e / 0.9)
        x, y = (i + 1) * PITCH + 912 - g, 56 - g
        w, h = 288 + 2 * g, 61 + 2 * g
        X, Y, Wd, Ht = int((x - left) * zs), int((y - top) * zs), int(w * zs), int(h * zs)
        if X > W or Y > H or X + Wd < 0 or Y + Ht < 0: continue
        r = int((10 + g) * zs)
        m = np.zeros((H, W), np.float32)
        cv2.rectangle(m, (X + r, Y), (X + Wd - r, Y + Ht), 1, -1); cv2.rectangle(m, (X, Y + r), (X + Wd, Y + Ht - r), 1, -1)
        for cx, cy in ((X + r, Y + r), (X + Wd - r, Y + r), (X + r, Y + Ht - r), (X + Wd - r, Y + Ht - r)):
            cv2.circle(m, (cx, cy), r, 1, -1, cv2.LINE_AA)
        k = max(1, int(2.5 * zs))
        edge = m - cv2.erode(m, np.ones((2 * k + 1, 2 * k + 1), np.uint8))
        glow = cv2.GaussianBlur(edge, (0, 0), 5 * zs + 1)
        img = img + (edge * 0.9 + glow * 0.8)[..., None] * np.float32(RING) * a
    return img

# ------------------------------------------------------------------ camera
def Q(i, x, y, z): return (i * PITCH + x, y, z)
OV = (5 * PITCH + 1600) / 2
KEYS = [(0.0,) + Q(0, 800, 500, 0.96), (1.5,) + Q(0, 800, 500, 0.985),
        (2.55,) + Q(1, 800, 500, 0.96),                                         # follow the line to Mapa
        (3.05,) + Q(1, 800, 560, 1.12), (4.4,) + Q(1, 800, 565, 1.14),          # colours flow in
        (5.0,) + Q(1, 804, 572, 1.33), (5.45,) + Q(1, 806, 572, 1.34),          # the four roles, readable
        (6.45,) + Q(2, 800, 500, 0.96),
        (6.8,) + Q(2, 438, 648, 2.2), (8.0,) + Q(2, 438, 649, 2.21),            # focus ring walks the trilha
        (8.4,) + Q(2, 1200, 628, 2.43), (9.4,) + Q(2, 1200, 629, 2.44),         # orange drains into Desabilitado
        (10.75,) + Q(3, 800, 500, 0.96),
        (11.1,) + Q(3, 800, 545, 1.08), (13.1,) + Q(3, 800, 550, 1.1),          # markers + legend
        (13.75,) + Q(3, 800, 548, 1.06),
        (14.75,) + Q(4, 800, 500, 0.96),
        (15.0,) + Q(4, 1032, 590, 1.95), (16.2,) + Q(4, 1032, 591, 1.96),       # the second orange
        (16.5,) + Q(4, 1032, 722, 1.95), (17.35,) + Q(4, 1032, 723, 1.96),      # translucent disabled
        (18.55,) + Q(5, 800, 500, 0.96),
        (18.9,) + Q(5, 475, 525, 2.3), (19.9,) + Q(5, 475, 526, 2.32),          # the mode switch
        (20.3,) + Q(5, 1226, 520, 2.6), (21.4,) + Q(5, 1226, 521, 2.62),        # Mobile column fills in
        (22.1, OV, 500, 0.172), (22.65, OV, 500, 0.172),                        # the whole documentation
        (T,) + Q(0, 800, 500, 0.96)]
def cam(t):
    for (t0, x0, y0, z0), (t1, x1, y1, z1) in zip(KEYS, KEYS[1:]):
        if t0 <= t <= t1:
            e = ss((t - t0) / (t1 - t0)) if t1 > t0 else 1
            z = math.exp(math.log(z0) + (math.log(z1) - math.log(z0)) * e)
            if abs(math.log(z1 / z0)) > 0.4 and abs(1 / z1 - 1 / z0) > 1e-9:
                wgt = cl((1 / z - 1 / z0) / (1 / z1 - 1 / z0))
            else:
                wgt = e
            return x0 + (x1 - x0) * wgt, y0 + (y1 - y0) * wgt, z
    return KEYS[-1][1:]

def render(t):
    cx, cy, z = cam(t)
    zs = z * SS
    img = np.empty((H, W, 3), np.float32); img[:] = BG
    left, top = cx - W / zs / 2, cy - H / zs / 2
    img += ambient(left, top, zs)
    for i, k in enumerate(PAGES):
        px = i * PITCH
        sx0 = (px - left) * zs; sy0 = (0 - top) * zs
        if sx0 > W or sx0 + 1600 * zs < 0: continue
        M = np.float32([[zs * 4, 0, sx0 - 40 * zs * 4 + 0 * zs], [0, zs * 4, sy0 - 40 * zs * 4 + 26 * zs]])
        shm = cv2.warpAffine(SH, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)[..., None]
        img = img * (1 - 0.6 * shm)
        s = zs / 2
        im, f = page_img(k, t, s)
        sc = s * f
        M = np.float32([[sc, 0, sx0], [0, sc, sy0]])
        flag = cv2.INTER_LANCZOS4 if sc > 1.05 else cv2.INTER_LINEAR
        cv2.warpAffine(im, M, (W, H), dst=img, flags=flag, borderMode=cv2.BORDER_TRANSPARENT)
        # hairline page edge (Border/Line)
        x0, y0, x1, y1 = int(sx0), int(sy0), int(sx0 + 1600 * zs), int(sy0 + 1000 * zs)
        cv2.rectangle(img, (x0, y0), (x1, y1), (54, 40, 37), max(1, int(1.5 * zs)), cv2.LINE_AA)
    img = draw_line(img, t, left, top, zs)
    img = arrival_rings(img, t, left, top, zs)
    img += GRAIN * 0.6
    return img, z

def frame(t):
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
