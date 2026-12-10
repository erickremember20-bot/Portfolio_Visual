"""Nega Nagô case · "O pedido viaja" (replaces 04-whatsapp). 12 s seamless loop, 1920x1080, 30 fps.

Every choice the client makes on neganago.com (real captures, cap.js) lifts out of its exact place on the screen,
parks in a column, and after the tap on "Finalizar e enviar no Zap" flies to the chat phone, folding in flight
into the exact line of the message the site writes (template of enviarZap() in the site's code). The template's
own lines type themselves; the bubble closes with the time and the delivered ticks. Loop: the bubble returns
into the send button and the site goes back to the product page.
Chat = generic messaging UI (no third-party logo). Demo data: Luana, fictitious address, PIX.
usage: python3 zap_nega.py CAPTURE_DIR OUT.mp4   (ONLY=t1,t2 renders QA stills)
"""
import cv2, numpy as np, json, os, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont

C = sys.argv[1]; OUT = sys.argv[2]
FPS, T = 30, 12.0
OW, OH = 1920, 1080
SS = 1.5
WW, WH = int(OW * SS), int(OH * SS)
J = json.load(open(os.path.join(C, 'j.json')))
D = 3                                                       # capture DPR

def L(n):
    im = cv2.imread(os.path.join(C, n + '.png')); assert im is not None, n
    return im.astype(np.float32)
PDP0, PDP1 = L('pdp0'), L('pdp1')
FPRE, FFULL = L('form_pre'), L('form_full')
VTOP, VBOT = L('view_top'), L('view_bottom')
if FPRE.shape[0] < FFULL.shape[0]:                          # the empty summary is a little shorter
    FPRE = np.vstack([FPRE, np.repeat(FPRE[-1:], FFULL.shape[0] - FPRE.shape[0], 0)])
FPRE = FPRE[:FFULL.shape[0]]
CH0, CH1 = L('chat_empty'), L('chat_full')
HDR_H = 64 * D
SMAX = (FFULL.shape[0] // D) - 780                          # max scroll of the form page (css px)

# ------------------------------------------------------------------ easing
def cl(x, a=0., b=1.): return max(a, min(b, x))
def sm(u): u = cl(u); return u * u * u * (u * (u * 6 - 15) + 10)
def seg(t, a, b): return cl((t - a) / (b - a))
def out_back(u, s=1.5): u = cl(u) - 1; return u * u * ((s + 1) * u + s) + 1
def lerp(a, b, u): return a + (b - a) * u
def lerpl(a, b, u): return math.exp(lerp(math.log(a), math.log(b), u))

TERRA = np.array([42, 96, 211], np.float32)                 # #d3602a (BGR)

# ------------------------------------------------------------------ drawing helpers (canvas px = world * SS)
_rr = {}
def rrect(w, h, r):
    key = (w, h, int(r))
    if key not in _rr:
        s = 4; m = np.zeros((h * s, w * s), np.uint8); R = max(1, min(int(r * s), h * s // 2, w * s // 2))
        cv2.rectangle(m, (R, 0), (w * s - R - 1, h * s - 1), 255, -1)
        cv2.rectangle(m, (0, R), (w * s - 1, h * s - R - 1), 255, -1)
        for cx, cy in [(R, R), (w * s - R - 1, R), (R, h * s - R - 1), (w * s - R - 1, h * s - R - 1)]:
            cv2.circle(m, (cx, cy), R, 255, -1, cv2.LINE_AA)
        if len(_rr) > 400: _rr.clear()
        _rr[key] = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    return _rr[key]

def paste(img, x, y, rgb, a):
    h, w = a.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    sx, sy = x0 - x, y0 - y
    aa = a[sy:sy + y1 - y0, sx:sx + x1 - x0]
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - aa) + rgb[sy:sy + y1 - y0, sx:sx + x1 - x0] * aa

def shadow(img, X, Y, W_, H_, r, lift, k=1.0):
    if k <= 0: return
    blur = (8 + 40 * lift) * SS; dy = (5 + 30 * lift) * SS; alpha = (.30 + .28 * lift) * k
    pad = int(blur * 3)
    m = np.zeros((H_ + 2 * pad, W_ + 2 * pad), np.float32)
    m[pad:pad + H_, pad:pad + W_] = rrect(W_, H_, r)[..., 0]
    m = cv2.GaussianBlur(m, (0, 0), blur)[..., None]
    X0, Y0 = int(X) - pad, int(Y + dy) - pad
    x0, y0, x1, y1 = max(0, X0), max(0, Y0), min(img.shape[1], X0 + m.shape[1]), min(img.shape[0], Y0 + m.shape[0])
    if x1 <= x0 or y1 <= y0: return
    img[y0:y1, x0:x1] *= (1 - alpha * m[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0])

def make_bg():
    yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    r = np.sqrt(((xx - WW * .5) / WW) ** 2 * 1.2 + ((yy - WH * .46) / WH) ** 2)
    c0 = np.array([24, 44, 88], np.float32); c1 = np.array([7, 12, 26], np.float32)
    u = np.clip(r * 1.5, 0, 1)[..., None]
    img = c0 * (1 - u) + c1 * u
    img += np.random.default_rng(11).normal(0, 2.0, img.shape).astype(np.float32)
    return img
BG = make_bg()

# ------------------------------------------------------------------ layout (world px, camera at rest)
SH = 860.0; SW = SH * 360 / 780; K = SW / 360               # world px per css px
LCX, RCX, CY = 560.0, 1360.0, 540.0
LX0, RX0, Y0 = LCX - SW / 2, RCX - SW / 2, CY - SH / 2
BEZ = 17

def phone(img, cx, content):
    sw_, sh_ = int(round(SW * SS)), int(round(SH * SS)); b = int(BEZ * SS); r = int(66 * SS)
    X, Y = (cx - SW / 2) * SS, Y0 * SS
    W_, H_ = sw_ + 2 * b, sh_ + 2 * b
    shadow(img, X - b, Y - b, W_, H_, r + b, .8)
    body = np.empty((H_, W_, 3), np.float32); body[:] = (50, 56, 64)
    paste(img, X - b, Y - b, body, rrect(W_, H_, r + b))
    body2 = np.empty((H_ - 6, W_ - 6, 3), np.float32); body2[:] = (14, 16, 19)
    paste(img, X - b + 3, Y - b + 3, body2, rrect(W_ - 6, H_ - 6, r + b - 3))
    scr = cv2.resize(content, (sw_, sh_), interpolation=cv2.INTER_AREA)
    paste(img, X, Y, scr, rrect(sw_, sh_, r))
    iw, ih = int(sw_ * .27), int(sw_ * .075)
    paste(img, X + (sw_ - iw) / 2, Y + sw_ * .035, np.zeros((ih, iw, 3), np.float32), rrect(iw, ih, ih // 2))

def touch(img, x, y, age):
    if age < 0 or age > .5: return
    a = min(1, age / .08) * (1 - max(0, (age - .18) / .32))
    r = (20 + 14 * min(1, age / .2)) * SS
    ov = img.copy(); cv2.circle(ov, (int(x * SS), int(y * SS)), int(r), (245, 245, 250), -1, cv2.LINE_AA)
    img[:] = img * (1 - .38 * a) + ov * .38 * a
    ov = img.copy(); cv2.circle(ov, (int(x * SS), int(y * SS)), int(r + 10 * SS * min(1, age / .3)), (240, 240, 245), int(2 * SS), cv2.LINE_AA)
    img[:] = img * (1 - .5 * a) + ov * .5 * a

# ------------------------------------------------------------------ timeline
T_OPT, T_HERO, T_OPTL, T_CONT = .75, .98, 1.18, 1.55
T_PUSH = (1.68, 2.05)
T_NAME, T_ADDR = 2.28, 2.62
S1 = (2.78, 3.30, 470)                                       # scroll to the calendar
T_DAYS, T_DAY = 3.38, 3.52
T_MANS, T_MAN = 3.72, 3.86
S2 = (3.98, 4.42, 1000)
T_PIXS, T_PIX = 4.50, 4.64
S3 = (4.76, 5.14, SMAX)
T_TOT, T_ZAP = 5.22, 5.48
FLY0, FLY_GAP, FLY_DUR = 6.05, .19, .95
T_BUB = (5.62, 6.0)
T_FT, T_TICK = 8.85, 9.2
T_BACK = (10.5, 11.1)                                      # bubble returns into the send button
T_VOLTAR, T_POP = 10.70, (10.82, 11.22)                      # back navigation on the site

def scroll(t):
    s = 0.0
    for a, b, v in (S1, S2, S3):
        if t >= a: s = lerp(s, v, sm(seg(t, a, b)))
    return s

# ------------------------------------------------------------------ left screen
def crop_page(img, x, y, w, h, pad=0):
    return img[int((y - pad) * D):int((y + h + pad) * D), int((x - pad) * D):int((x + w + pad) * D)]

def form_page(t):
    base = FPRE.copy()
    for key, ts in (('day', T_DAYS), ('manha', T_MANS), ('pix', T_PIXS)):
        u = sm(seg(t, ts + .04, ts + .16))
        if u > 0:
            x, y, w, h = J[key][:4]; p = 6
            y0, y1, x0, x1 = int((y - p) * D), int((y + h + p) * D), int((x - p) * D), int((x + w + p) * D)
            base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - u) + FFULL[y0:y1, x0:x1] * u
    u = sm(seg(t, T_PIXS + .04, T_PIXS + .3))                 # the summary fills in once everything is chosen
    if u > 0:
        y0 = int((J['pix'][1] + J['pix'][3] + 8) * D)
        base[y0:] = base[y0:] * (1 - u) + FFULL[y0:] * u
    return base

def form_view(t):
    s = scroll(t)
    pg = form_page(t)
    y = int(round(s * D)); v = pg[y:y + 780 * D].copy()
    if v.shape[0] < 780 * D: v = np.vstack([v, np.repeat(v[-1:], 780 * D - v.shape[0], 0)])
    v[:HDR_H] = VTOP[:HDR_H]
    f = sm(seg(t, S3[0] + .08, S3[1] - .02))                 # the sticky footer comes in as the page nears its end
    if f > 0:
        y0 = 590 * D; off = int(round((1 - f) * 190 * D))   # slides up from the bottom edge
        if off < 190 * D: v[y0 + off:] = VBOT[y0:780 * D - off]
    u = sm(seg(t, S3[1] - .01, S3[1] + .14))                 # at the end of the page: the real screen with the sticky footer
    if u > 0: v = v * (1 - u) + VBOT * u
    zp = seg(t, T_ZAP, T_ZAP + .1) * (1 - seg(t, T_ZAP + .16, T_ZAP + .34))
    if zp > 0:
        x, y_, w, h = J['zap'][:4]
        sl = v[int(y_ * D):int((y_ + h) * D), int(x * D):int((x + w) * D)]
        sl *= 1 - .16 * zp
    return v

def left_content(t):
    if t < T_PUSH[0] or t >= T_POP[1]:
        u = sm(seg(t, T_OPT + .03, T_OPT + .15)) if t < T_PUSH[0] else 0.0
        return PDP0 * (1 - u) + PDP1 * u
    if T_PUSH[1] <= t < T_POP[0]:
        return form_view(t)
    if t < T_PUSH[1]:                                        # push: product page out to the left, form in from the right
        u = sm(seg(t, *T_PUSH)); a, b = PDP1, form_view(t); sgn = 1
    else:                                                    # back: form out to the right, product page in from the left
        u = sm(seg(t, *T_POP)); a, b = form_view(t), PDP0; sgn = -1
    W = 1080; dx = int(round(u * W))
    out = np.empty_like(PDP0)
    if sgn > 0:
        out[:, :W - dx] = a[:, dx:] * (1 - .25 * u); out[:, W - dx:] = b[:, :dx]
    else:
        out[:, dx:] = a[:, :W - dx]; out[:, :dx] = b[:, W - dx:] * (1 - .25 * (1 - u))
    out[:HDR_H] = VTOP[:HDR_H]
    return out

def l2w(cx, cy):                                             # left screen css (viewport) -> world
    return LX0 + cx * K, Y0 + cy * K
def r2w(cx, cy):
    return RX0 + cx * K, Y0 + cy * K

# ------------------------------------------------------------------ chips (lifted components) and message lines
def mkchip(src, x, y, w, h, r):
    return dict(img=crop_page(src, x, y, w, h), w=w, h=h, r=r)
CH = {
    'hero': dict(mkchip(PDP1, 16, 78, 328, 186, 12), t=T_HERO, src='pdp', y=78, x=16),
    'opt': dict(mkchip(PDP1, *J['opt'][:4], 10), t=T_OPTL, src='pdp', x=J['opt'][0], y=J['opt'][1]),
    'name': dict(mkchip(FFULL, *J['name'][:4], 10), t=T_NAME, src='form', x=J['name'][0], y=J['name'][1]),
    'addr': dict(mkchip(FFULL, *J['addr'][:4], 10), t=T_ADDR, src='form', x=J['addr'][0], y=J['addr'][1]),
    'day': dict(mkchip(FFULL, *J['day'][:4], 8), t=T_DAY, src='form', x=J['day'][0], y=J['day'][1]),
    'manha': dict(mkchip(FFULL, *J['manha'][:4], 10), t=T_MAN, src='form', x=J['manha'][0], y=J['manha'][1]),
    'pix': dict(mkchip(FFULL, *J['pix'][:4], 10), t=T_PIX, src='form', x=J['pix'][0], y=J['pix'][1]),
    'tot': dict(mkchip(VBOT, 16, 632, 328, 38, 8), t=T_TOT, src='view', x=16, y=632),
}
ORDER = ['hero', 'opt', 'name', 'addr', 'day', 'manha', 'pix', 'tot']
PSCALE = {'hero': .52, 'opt': .56, 'name': .56, 'addr': .56, 'day': 1.0, 'manha': .74, 'pix': .74, 'tot': .56}
# parking column in the gap between the phones
yy = 0.0; GAP = 12
for k in ORDER: CH[k]['pw'] = CH[k]['w'] * K * PSCALE[k]; CH[k]['ph'] = CH[k]['h'] * K * PSCALE[k]; yy += CH[k]['ph'] + GAP
yy = CY - (yy - GAP) / 2 + 8
for k in ORDER: CH[k]['px'] = 960 - CH[k]['pw'] / 2; CH[k]['py'] = yy; yy += CH[k]['ph'] + GAP

LN = {l['id']: l for l in J['lines']}
BUBC = CH1[int((J['bubble'][1] + 6) * D), int((J['bubble'][0] + 6) * D)].copy()      # bubble colour
def line_img(ids, pad=3):
    ls = [LN[i] for i in ids]
    x = min(l['x'] for l in ls) - pad; y = min(l['y'] for l in ls) - 1
    w = max(l['x'] + l['w'] for l in ls) + pad - x; h = max(l['y'] + l['h'] for l in ls) + 1 - y
    return dict(img=crop_page(CH1, x, y, w, h), x=x, y=y, w=w, h=h)
DEST = {'hero': ['m_estilo'], 'opt': ['m_dur'], 'name': ['m_nome'], 'addr': ['m_local', 'm_end1', 'm_end2'],
        'day': ['m_dia'], 'manha': ['m_per'], 'pix': ['m_sinal'], 'tot': ['m_tot']}
for k in ORDER: CH[k]['line'] = line_img(DEST[k])
TYPED = [('m_g', 6.02, .55), ('m_h1', 6.30, .2), ('m_h2', 6.55, .2), ('m_nodia', 8.36, .3), ('m_fim', 8.5, .4)]
TL = {i: line_img([i]) for i, _, _ in TYPED}

# flights: launch order = message order of the destination
FL = sorted(ORDER, key=lambda k: LN[DEST[k][0]]['y'])
for i, k in enumerate(FL): CH[k]['f0'] = FLY0 + i * FLY_GAP

# blank bubble (text and footer erased) for the bubble that grows
bx, by, bw, bh = J['bubble']
BUB = crop_page(CH1, bx, by, bw, bh, pad=2).copy()
for l in J['lines'] + [dict(x=J['ft'][0], y=J['ft'][1], w=J['ft'][2], h=J['ft'][3])]:
    x0 = int((l['x'] - bx + 2 - 1) * D); y0 = int((l['y'] - by + 2) * D)
    BUB[y0:y0 + int(l['h'] * D), x0:x0 + int((l['w'] + 4) * D)] = BUBC
FT = crop_page(CH1, *J['ft'])
TK = crop_page(CH1, *J['tk'])
TKG = TK.copy(); g = TKG.mean(axis=2, keepdims=True); blueish = (TK[..., 0:1] - TK[..., 2:3]).clip(0, None) / 120
TKG = TK * (1 - blueish.clip(0, 1)) + np.concatenate([g * .0 + 150, g * .0 + 160, g * .0 + 150], 2) * blueish.clip(0, 1)

def bubble_k(t):
    grow = out_back(seg(t, *T_BUB), 1.2)
    back = sm(seg(t, *T_BACK))
    return grow * (1 - back)

def right_content(t):
    v = CH0.copy()
    k = bubble_k(t)
    if k <= 0.001: return v
    back = sm(seg(t, *T_BACK))
    # bubble anchored at its bottom-right corner (near the send button), scaling up
    w_, h_ = BUB.shape[1], BUB.shape[0]
    s = max(.02, k)
    bw_, bh_ = max(2, int(w_ * s)), max(2, int(h_ * s))
    ax, ay = (bx + bw + 2) * D, (by + bh + 2) * D
    if back > 0:                                             # returns towards the send button
        ax, ay = lerp(ax, (360 - 30) * D, back), lerp(ay, (780 - 32) * D, back)
    alpha = min(1, k * 1.6) * (1 - sm(seg(t, T_BACK[0], T_BACK[0] + .45)))
    canvas = BUB.copy()
    # lines that already landed (drawn inside the bubble texture so they scale with it)
    def put(li, a, reveal=1.0):
        if a <= 0: return
        x0 = int((li['x'] - bx + 2) * D); y0 = int((li['y'] - by + 2) * D)
        im = li['img']; hh, ww = im.shape[:2]
        m = np.ones((hh, ww, 1), np.float32) * a
        if reveal < 1:
            cut = int(ww * reveal); m[:, cut:] = 0
            fe = int(6 * D);
            if cut > 0: m[:, max(0, cut - fe):cut] *= np.linspace(1, 0, min(fe, cut))[None, :, None]
        reg = canvas[y0:y0 + hh, x0:x0 + ww]
        canvas[y0:y0 + hh, x0:x0 + ww] = reg * (1 - m[:reg.shape[0], :reg.shape[1]]) + im[:reg.shape[0], :reg.shape[1]] * m[:reg.shape[0], :reg.shape[1]]
    for i, t0, dur in TYPED:
        put(TL[i], 1.0 if t >= t0 else 0, seg(t, t0, t0 + dur))
    for k_ in ORDER:
        if t >= CH[k_]['f0'] + FLY_DUR: put(CH[k_]['line'], 1.0)
    if t >= T_FT:
        u = sm(seg(t, T_FT, T_FT + .2))
        put(dict(img=FT, x=J['ft'][0], y=J['ft'][1]), u)
        tk = TKG * (1 - sm(seg(t, T_TICK, T_TICK + .2))) + TK * sm(seg(t, T_TICK, T_TICK + .2))
        put(dict(img=tk, x=J['tk'][0], y=J['tk'][1]), u)
    sc = cv2.resize(canvas, (bw_, bh_), interpolation=cv2.INTER_AREA)
    m = rrect(bw_, bh_, 10 * D * s)
    sh = np.zeros_like(v)                                    # tiny drop shadow
    paste(v, ax - bw_, ay - bh_, sc, m * alpha)
    return v

# ------------------------------------------------------------------ chip state in world coordinates
def chip_screen_pos(c, t):
    """where the component sits on the left screen right now (world px), following the scroll"""
    if c['src'] == 'pdp': cy = c['y']
    elif c['src'] == 'form': cy = c['y'] - scroll(t)
    else: cy = c['y']
    return l2w(c['x'], cy)

def bez(p0, p1, p2, u):
    return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
            (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])

def draw_chip(img, im, x, y, w, h, r, lift, alpha=1.0):
    if alpha <= 0 or w < 2 or h < 2: return
    W_, H_ = max(2, int(round(w * SS))), max(2, int(round(h * SS)))
    shadow(img, x * SS, y * SS, W_, H_, r * SS, lift, alpha)
    c = cv2.resize(im, (W_, H_), interpolation=cv2.INTER_AREA if W_ < im.shape[1] else cv2.INTER_CUBIC)
    paste(img, x * SS, y * SS, c, rrect(W_, H_, r * SS) * alpha)

def trail(img, p0, p1, p2, u, alpha):
    if alpha <= 0 or u <= 0: return
    ov = np.zeros(img.shape[:2], np.float32)
    n = 60; pts = [bez(p0, p1, p2, u * i / n) for i in range(n + 1)]
    for i in range(n):
        if (i // 2) % 2: continue
        a = (i / n) ** 1.2
        cv2.line(ov, (int(pts[i][0] * SS), int(pts[i][1] * SS)), (int(pts[i + 1][0] * SS), int(pts[i + 1][1] * SS)), a, int(2.4 * SS), cv2.LINE_AA)
    ov = ov[..., None] * alpha
    img[:] = img * (1 - ov * .9) + TERRA * 1.15 * ov * .9

def chips(img, t, layer):
    for k in ORDER:
        c = CH[k]; t0 = c['t']
        if t < t0 or t >= c['f0'] + FLY_DUR: continue
        wx, wy = chip_screen_pos(c, t0 + .02)
        sw, sh_ = c['w'] * K, c['h'] * K
        if t < c['f0']:
            if layer != 'park': continue
            # rise in place, then glide to the parking slot
            u1 = seg(t, t0, t0 + .16); u2 = sm(seg(t, t0 + .14, t0 + .62))
            pop = 1 + .07 * out_back(u1, 2.2) * (1 - u2)
            x0, y0 = wx - (pop - 1) * sw / 2, wy - (pop - 1) * sh_ / 2
            w = lerpl(sw * pop, c['pw'], u2); h = lerpl(sh_ * pop, c['ph'], u2)
            p = bez((x0, y0), ((x0 + c['px']) / 2, min(y0, c['py']) - 60), (c['px'], c['py']), u2)
            lift = .25 + .75 * cl(u1 * 2) * (1 - .55 * u2)
            draw_chip(img, c['img'], p[0], p[1], w, h, c['r'] * w / sw, lift)
        else:
            if layer != 'fly': continue
            u = seg(t, c['f0'], c['f0'] + FLY_DUR); e = sm(u)
            li = c['line']
            dx, dy = r2w(li['x'], li['y'])
            dw, dh = li['w'] * K, li['h'] * K
            p0 = (c['px'] + c['pw'] / 2, c['py'] + c['ph'] / 2); p2 = (dx + dw / 2, dy + dh / 2)
            p1 = ((p0[0] + p2[0]) / 2, min(p0[1], p2[1]) - 170 - 30 * (ORDER.index(k) % 3))
            cx_, cy_ = bez(p0, p1, p2, e)
            m = sm(seg(u, .3, .78))                          # fold: component -> its line of text
            w = lerpl(c['pw'] * (1 + .12 * math.sin(math.pi * cl(u * 1.4))), dw, m)
            h = lerpl(c['ph'] * (1 + .12 * math.sin(math.pi * cl(u * 1.4))), dh, m)
            lift = .7 * (1 - sm(seg(u, .8, 1)))
            trail(img, p0, p1, p2, e, .55 * (1 - sm(seg(u, .82, 1))))
            r = lerp(c['r'] * c['pw'] / sw, 4, m)
            # uniform scale only (never squash): both share the interpolated height; quick dissolve, short overlap
            a_c = 1 - sm(seg(m, 0, .55)); a_l = sm(seg(m, .45, 1))
            if a_c > 0:
                cw_ = c['pw'] * h / c['ph']
                draw_chip(img, c['img'], cx_ - cw_ / 2, cy_ - h / 2, cw_, h, c['r'] * c['pw'] / sw * h / c['ph'], lift, a_c)
            if a_l > 0:
                lw_ = dw * h / dh
                draw_chip(img, li['img'], cx_ - lw_ / 2, cy_ - h / 2, lw_, h, r, lift * .6, a_l)

# ------------------------------------------------------------------ camera
# phones span x 346..1574 in world px; at zoom 1.12 these centres keep both phones >= 80 px inside the frame
CAMK = [(0.0, 790, 540, 1.12), (2.6, 800, 535, 1.13), (5.40, 790, 540, 1.12), (6.15, 960, 540, 1.0), (8.55, 960, 540, 1.0),
        (9.35, 1130, 540, 1.12), (10.3, 1130, 540, 1.12), (11.75, 790, 540, 1.12), (12.0, 790, 540, 1.12)]
def cam(t):
    for (t0, x0, y0, z0), (t1, x1, y1, z1) in zip(CAMK, CAMK[1:]):
        if t0 <= t <= t1:
            u = sm(seg(t, t0, t1)); return lerp(x0, x1, u), lerp(y0, y1, u), lerpl(z0, z1, u)
    return CAMK[-1][1:]
def camM(t):
    x, y, z = cam(t)
    s = z / SS
    return np.float32([[s, 0, OW / 2 - x * z], [0, s, OH / 2 - y * z]]), z

# ------------------------------------------------------------------ scene
def scene(t):
    img = BG.copy()
    phone(img, LCX, left_content(t))
    phone(img, RCX, right_content(t))
    chips(img, t, 'park')
    chips(img, t, 'fly')
    # taps (left screen css positions)
    for tt, (cx, cy) in [(T_OPT, (180, J['opt'][1] + 36)), (T_CONT, (180, J['cont'][1] + 25)),
                         (T_DAYS, (J['day'][0] + 21, J['day'][1] - 470 + 19)),
                         (T_MANS, (96, J['manha'][1] - 470 + 24)), (T_PIXS, (96, J['pix'][1] - 1000 + 36)),
                         (T_ZAP, (180, J['zap'][1] + 25)), (T_VOLTAR, (40, 31))]:
        x, y = l2w(cx, cy); touch(img, x, y, t - tt)
    return img

def frame(t):
    t = t % T
    img = scene(t)
    Mt, z = camM(t)
    a = cam(t); b = cam(t + 1 / FPS)
    speed = abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(math.log(a[2]) - math.log(b[2])) * 900
    if speed > 1.2:
        acc = np.zeros((OH, OW, 3), np.float32)
        DS_ = np.linspace(-.11, .11, 7)
        for d in DS_:
            M_, _ = camM(t + d / FPS)
            acc += cv2.warpAffine(img, M_, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        out = acc / len(DS_)
    else:
        out = cv2.warpAffine(img, Mt, (OW, OH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    if z > 1.1:
        bl = cv2.GaussianBlur(out, (0, 0), 1.0); out = out + (out - bl) * .3 * min(1, (z - 1.1) / .2)
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    only = os.environ.get('ONLY')
    if only:
        for s in only.split(','):
            cv2.imwrite(OUT.replace('.mp4', '_%s.png' % s), frame(float(s)))
        sys.exit()
    N = int(T * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (OW, OH),
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow',
                          '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
