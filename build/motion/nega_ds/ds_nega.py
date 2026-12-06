"""Nega Nagô case, design system section: "Do token à tela" (from token to screen). 12 s seamless loop.

Story (real captures of neganago.com, DPR 3, see cap.js):
 0.0-1.5  product page on a frontal phone; camera moves in on the Chanel option (component `opt`)
 1.5-4.4  the option lifts off and fans out into its real states: Default / Hover / Selecionado,
          with the real tokens behind them (--selecionado, --borda-sel)
 4.4-6.4  tap: Selecionado flies back into its slot; the camera follows the consequence:
          the button leaves Disabled and the total appears
 6.4-9.0  the button lifts off and fans out into Disabled / Default / Hover / Pressed, each with its token
 9.0-10.8 three real screens side by side; one --terracota light pulse runs through every place the token is used
10.8-12.0 back to one phone; a terracota light wipe resets the screen (last frame == first frame)

usage: python3 ds_nega.py CAPTURE_DIR OUT.mp4 [en]
"""
import cv2, numpy as np, sys, math, subprocess, json, os
from PIL import Image, ImageDraw, ImageFont

C = sys.argv[1]; OUT = sys.argv[2]; EN = len(sys.argv) > 3 and sys.argv[3] == 'en'
FPS, T = 30, 12.0
OW, OH = 1920, 1080
SS = 1.5
WW, WH = int(OW * SS), int(OH * SS)
J = json.load(open(os.path.join(C, 'j.json')))
FONT = '/root/.fonts/'

def L(n): im = cv2.imread(os.path.join(C, n + '.png')); assert im is not None, n; return im.astype(np.float32)
def M(n): return cv2.imread(os.path.join(C, n + '_m.png'), 0).astype(np.float32) / 255

SCR = {n: L(n) for n in ['pdp0', 'pdp1', 'home', 'form']}
MASK = {n: M(n) for n in ['pdp1', 'home', 'form']}
# intermediate screen: option already selected, bottom bar not updated yet (bar starts at css y ~ 660)
cut = int(655 * 3)
SCR['pdpB'] = np.concatenate([SCR['pdp1'][:cut], SCR['pdp0'][cut:]], 0)
P = 12                                                    # 4 css px of padding in the clips (DPR 3)
CARD = {n: L(n)[P:-P, P:-P] for n in ['opt_default', 'opt_hover', 'opt_selected',
                                       'btn_disabled', 'btn_default', 'btn_hover', 'btn_pressed']}

# ------------------------------------------------------------------ easing
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def sm(u): u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10)
def seg(t, a, b): return clamp((t - a) / (b - a))
def out_back(u, s=1.35):
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1
def lerp(a, b, u): return a + (b - a) * u

# ------------------------------------------------------------------ colours (BGR)
TERRA = np.array([42, 96, 211], np.float32)        # #d3602a
CREAM = (231, 238, 248)
MUTED = (165, 185, 205)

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
    """alpha-paste rgb (h,w,3) with alpha a (h,w,1) at float position (x,y), clipped to the frame"""
    h, w = a.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    sx, sy = x0 - x, y0 - y
    aa = a[sy:sy + y1 - y0, sx:sx + x1 - x0]
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - aa) + rgb[sy:sy + y1 - y0, sx:sx + x1 - x0] * aa

def soft_shadow(img, x, y, w, h, r, lift, k=1.0):
    """shadow that grows with height: offset, blur and spread increase with lift (0..1)"""
    if k <= 0: return
    blur = (10 + 46 * lift) * SS; dy = (6 + 34 * lift) * SS; alpha = (.28 + .30 * lift) * k
    pad = int(blur * 3)
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    m[pad:pad + h, pad:pad + w] = rrect(w, h, r)[..., 0]
    m = cv2.GaussianBlur(m, (0, 0), blur)[..., None]
    X, Y = int(x) - pad, int(y + dy) - pad
    x0, y0, x1, y1 = max(0, X), max(0, Y), min(img.shape[1], X + m.shape[1]), min(img.shape[0], Y + m.shape[0])
    if x1 <= x0 or y1 <= y0: return
    mm = m[y0 - Y:y1 - Y, x0 - X:x1 - X]
    img[y0:y1, x0:x1] *= (1 - alpha * mm)

_txt = {}
def text(s, size, color, font='BarlowCondensed-SemiBold.ttf', track=0):
    key = (s, size, color, font)
    if key not in _txt:
        f = ImageFont.truetype(FONT + font, int(size * SS))
        bb = f.getbbox(s); w = bb[2] + int(track * len(s) * SS) + 8; h = int(size * SS * 1.4)
        im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
        if track:
            xx = 0
            for ch in s:
                d.text((xx, 0), ch, font=f, fill=255); xx += f.getlength(ch) + track * SS
        else:
            d.text((0, 0), s, font=f, fill=255)
        a = np.asarray(im, np.float32)[..., None] / 255
        rgb = np.empty((h, w, 3), np.float32); rgb[:] = color
        _txt[key] = (rgb, a)
    return _txt[key]

def put_text(img, s, x, y, size, color, alpha=1.0, font='BarlowCondensed-SemiBold.ttf', anchor='l', track=0):
    if alpha <= 0: return 0
    rgb, a = text(s, size, color, font, track)
    w = a.shape[1]
    X = x * SS - (w if anchor == 'r' else w / 2 if anchor == 'c' else 0)
    paste(img, X, y * SS, rgb, a * alpha)
    return w / SS

def hexbgr(h): h = h.lstrip('#'); return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

def token_tag(img, name, hexv, x, y, alpha, anchor='l'):
    """real CSS token: colour swatch + name + value"""
    if alpha <= 0: return
    s = 22
    tw = text(name, 21, CREAM, 'Barlow-SemiBold.ttf', .4)[1].shape[1] / SS
    vw = text(hexv.upper(), 21, MUTED, 'Barlow-Regular.ttf')[1].shape[1] / SS
    total = s + 10 + tw + 8 + vw
    x0 = x - total if anchor == 'r' else x
    sw = np.empty((int(s * SS), int(s * SS), 3), np.float32); sw[:] = hexbgr(hexv)
    m = rrect(int(s * SS), int(s * SS), 5 * SS)
    paste(img, x0 * SS, (y + 3) * SS, sw, m * alpha)
    put_text(img, name, x0 + s + 10, y, 21, CREAM, alpha, 'Barlow-SemiBold.ttf', track=.4)
    put_text(img, hexv.upper(), x0 + s + 10 + tw + 8, y, 21, MUTED, alpha, 'Barlow-Regular.ttf')

# ------------------------------------------------------------------ background (warm dark brown, as in the case page)
def make_bg():
    yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    r = np.sqrt(((xx - WW * .5) / WW) ** 2 * 1.3 + ((yy - WH * .44) / WH) ** 2)
    c0 = np.array([22, 40, 82], np.float32)      # #522816 warm centre
    c1 = np.array([7, 12, 26], np.float32)       # #1a0c07 edge
    u = np.clip(r * 1.55, 0, 1)[..., None]
    img = c0 * (1 - u) + c1 * u
    rng = np.random.default_rng(7)
    img += rng.normal(0, 2.2, img.shape).astype(np.float32)
    return img
BG = make_bg()

# ------------------------------------------------------------------ phone sprite
BEZ = 18
def phone(img, cx, cy, sh, content, glow=None, glow_k=0.0, sw=None):
    """frontal phone, screen height sh (frame px), centred at (cx,cy). content: 1080x2340 capture."""
    sh_ = int(round(sh * SS)); sw_ = int(round(sh_ * 360 / 780)); b = int(BEZ * SS * sh / 880)
    r = int(70 * SS * sh / 880)
    X = cx * SS - sw_ / 2; Y = cy * SS - sh_ / 2
    W_, H_ = sw_ + 2 * b, sh_ + 2 * b
    soft_shadow(img, X - b, Y - b, W_, H_, r + b, .75)
    outer = rrect(W_, H_, r + b)
    body = np.empty((H_, W_, 3), np.float32); body[:] = (52, 58, 66)
    paste(img, X - b, Y - b, body, outer)
    inner = rrect(W_ - 6, H_ - 6, r + b - 3)
    body2 = np.empty((H_ - 6, W_ - 6, 3), np.float32); body2[:] = (14, 16, 19)
    paste(img, X - b + 3, Y - b + 3, body2, inner)
    scr = cv2.resize(content, (sw_, sh_), interpolation=cv2.INTER_AREA)
    if glow is not None and glow_k > 0:
        g = cv2.resize(glow, (sw_, sh_), interpolation=cv2.INTER_AREA)[..., None]
        scr = scr + g * (np.array([88, 150, 250], np.float32) - scr) * .55 * glow_k
        scr = scr + cv2.GaussianBlur(g, (0, 0), 6 * SS)[..., None] * (np.array([88, 150, 250], np.float32) - scr).clip(0, None) * .5 * glow_k
    paste(img, X, Y, scr, rrect(sw_, sh_, r))
    # dynamic island
    iw, ih = int(sw_ * .27), int(sw_ * .075)
    isl = np.zeros((ih, iw, 3), np.float32)
    paste(img, X + (sw_ - iw) / 2, Y + sw_ * .035, isl, rrect(iw, ih, ih // 2))
    return X, Y, sw_ / 360.0                   # screen origin (world px at SS) and px per css

def glow_outside(img, X, Y, sw_, sh_, glow, k):
    """terracota bloom that spills out of the screen around the token pixels"""
    if k <= 0: return
    g = cv2.resize(glow, (int(sw_), int(sh_)), interpolation=cv2.INTER_AREA)
    pad = int(40 * SS)
    big = np.zeros((g.shape[0] + 2 * pad, g.shape[1] + 2 * pad), np.float32)
    big[pad:-pad, pad:-pad] = g
    b = cv2.GaussianBlur(big, (0, 0), 16 * SS)[..., None]
    x0, y0 = int(X) - pad, int(Y) - pad
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(img.shape[1], x0 + big.shape[1]), min(img.shape[0], y0 + big.shape[0])
    img[ya:yb, xa:xb] += b[ya - y0:yb - y0, xa - x0:xb - x0] * TERRA * 1.6 * k

# ------------------------------------------------------------------ lifted card
def card(img, name, x, y, w, h, r, lift, alpha=1.0, name2=None, mix=0.0, ring=0.0):
    """component image at (x,y) frame px, size w x h; lift 0..1 drives shadow; mix crossfades to name2"""
    if alpha <= 0: return
    X, Y, W_, H_ = x * SS, y * SS, max(2, int(round(w * SS))), max(2, int(round(h * SS)))
    soft_shadow(img, X, Y, W_, H_, r * SS, lift, alpha)
    c = cv2.resize(CARD[name], (W_, H_), interpolation=cv2.INTER_AREA)
    if name2 and mix > 0:
        c = c * (1 - mix) + cv2.resize(CARD[name2], (W_, H_), interpolation=cv2.INTER_AREA) * mix
    m = rrect(W_, H_, r * SS)
    if ring > 0:                                  # terracota selection glow around the card
        pad = int(30 * SS)
        big = np.zeros((H_ + 2 * pad, W_ + 2 * pad), np.float32); big[pad:-pad, pad:-pad] = m[..., 0]
        b = cv2.GaussianBlur(big, (0, 0), 12 * SS)[..., None]
        x0, y0 = int(X) - pad, int(Y) - pad
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(img.shape[1], x0 + big.shape[1]), min(img.shape[0], y0 + big.shape[0])
        img[ya:yb, xa:xb] += b[ya - y0:yb - y0, xa - x0:xb - x0] * TERRA * 1.2 * ring * alpha
    paste(img, X, Y, c, m * alpha)

def touch(img, x, y, age):
    if age < 0 or age > .5: return
    a = min(1, age / .08) * (1 - max(0, (age - .18) / .32))
    r = (22 + 16 * min(1, age / .2)) * SS
    ov = img.copy()
    cv2.circle(ov, (int(x * SS), int(y * SS)), int(r), (245, 245, 250), -1, cv2.LINE_AA)
    img[:] = img * (1 - .4 * a) + ov * .4 * a
    ov = img.copy()
    cv2.circle(ov, (int(x * SS), int(y * SS)), int(r + 10 * SS * min(1, age / .3)), (240, 240, 245), int(2 * SS), cv2.LINE_AA)
    img[:] = img * (1 - .5 * a) + ov * .5 * a

# ------------------------------------------------------------------ layout (frame px)
SH = 880.0                                    # phone screen height at rest
PX, PY = 960, 540
K0 = (SH * 360 / 780) / 360                   # frame px per css at rest
SX0, SY0 = PX - SH * 360 / 780 / 2, PY - SH / 2
def css2f(cx, cy, sx=SX0, sy=SY0, k=K0): return sx + cx * k, sy + cy * k
ox, oy, ow, oh, orad = J['opt'][0], J['opt'][1], J['opt'][2], J['opt'][3], J['opt'][4]
bx, by, bw, bh = J['btn'][0], J['btn'][1], J['btn'][2], J['btn'][3]
OPT0 = (*css2f(ox, oy), ow * K0, oh * K0)
BTN0 = (*css2f(bx, by), bw * K0, bh * K0)
G = 1.32                                      # lifted scale
OW_, OH_ = ow * K0 * G, oh * K0 * G
BW_, BH_ = bw * K0 * G, bh * K0 * G
SHIFT = 215                                   # the phone steps aside to make room for the states
LCX = 960 + SHIFT - (SH * 360 / 780) / 2 - BEZ - 118 - OW_ / 2   # left column centre (option states)
RCX = 960 - SHIFT + (SH * 360 / 780) / 2 + BEZ + 118 + BW_ / 2   # right column centre (button states)
OSLOT = [250, 482, 714]                       # card tops
BSLOT = [232, 410, 588, 766]
def shift(t):
    return SHIFT * sm(seg(t, 1.85, 2.75)) * (1 - sm(seg(t, 4.6, 5.3))) - SHIFT * sm(seg(t, 6.55, 7.35)) * (1 - sm(seg(t, 8.35, 8.95)))

if EN:
    OL = ['Default', 'Hover', 'Selected']; BL = ['Disabled', 'Default', 'Hover', 'Pressed']
else:
    OL = ['Default', 'Hover', 'Selecionado']; BL = ['Disabled', 'Default', 'Hover', 'Pressed']
TOK = J['tok']

# ------------------------------------------------------------------ camera
CAMK = [(0.0, 960, 540, 1.0), (0.7, 960, 540, 1.03),
        (1.45, 960, OPT0[1] + OPT0[3] / 2, 1.45), (1.75, 960, OPT0[1] + OPT0[3] / 2, 1.45),
        (2.7, 960, 540, 1.0), (4.25, 960, 540, 1.0), (4.6, 780, 600, 1.08), (5.15, 900, 560, 1.03),
        (5.85, 960, 720, 1.5), (6.35, 960, 720, 1.5),
        (7.2, 960, 540, 1.0), (12.0, 960, 540, 1.0)]
def cam(t):
    t = clamp(t, 0, T)
    for a, b in zip(CAMK, CAMK[1:]):
        if a[0] <= t <= b[0]:
            u = sm((t - a[0]) / (b[0] - a[0]))
            z = math.exp(lerp(math.log(a[3]), math.log(b[3]), u))
            return lerp(a[1], b[1], u), lerp(a[2], b[2], u), z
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
    # ---- which screen is on the main phone
    if t < 5.25: scr = SCR['pdp0']
    elif t < 6.0: scr = SCR['pdpB']
    elif t < 6.25:
        u = sm(seg(t, 6.0, 6.25)); scr = SCR['pdpB'] * (1 - u) + SCR['pdp1'] * u
    else: scr = SCR['pdp1']
    # final light wipe back to the first screen (loop)
    wipe = seg(t, 11.15, 11.75)
    if wipe > 0:
        yl = int(sm(wipe) * 2340)
        scr = scr.copy(); scr[:yl] = SCR['pdp0'][:yl]
        if wipe < 1:
            band = np.exp(-((np.arange(2340) - yl) / 22.0) ** 2)[:, None, None].astype(np.float32)
            scr = scr + band * (np.array([160, 205, 255], np.float32) - scr) * .85
    # ---- token chapter layout (three phones)
    tri = sm(seg(t, 8.9, 9.6)) * (1 - sm(seg(t, 10.75, 11.4)))
    sc = lerp(1.0, .8, tri)
    sh = SH * sc
    cy_main = lerp(540, 590, tri)
    side_in = sm(seg(t, 9.0, 9.75)) * (1 - sm(seg(t, 10.7, 11.3)))
    pulse = lambda t0: math.sin(math.pi * seg(t, t0, t0 + .75)) if t0 <= t <= t0 + .75 else 0.0
    if side_in > 0:
        for name, cxs, t0 in [('home', 505, 9.85), ('form', 1415, 10.13)]:
            off = (1 - side_in) * (760 if cxs > 960 else -760)
            X, Y, k = phone(img, cxs + off, cy_main, sh, SCR[name], MASK[name], pulse(t0))
            glow_outside(img, X, Y, sh * SS * 360 / 780, sh * SS, MASK[name], pulse(t0) * .6)
    hide_opt = 1.62 <= t < 5.28
    hide_btn = 6.5 <= t < 8.75
    content = scr
    if hide_opt or hide_btn:                     # the lifted component leaves an empty slot (page background)
        content = scr.copy()
        bgc = content[int(oy * 3 - 30), 40].copy()
        if hide_opt: content[int(oy * 3) - 2:int((oy + oh) * 3) + 2, int(ox * 3) - 2:int((ox + ow) * 3) + 2] = bgc
        if hide_btn:
            bgb = content[int(by * 3) - 12, 40].copy()
            content[int(by * 3) - 2:int((by + bh) * 3) + 2, int(bx * 3) - 2:int((bx + bw) * 3) + 2] = bgb
    sx = shift(t)
    X, Y, k = phone(img, 960 + sx, cy_main, sh, content, MASK['pdp1'] if t > 9 else None, pulse(9.99))
    if t > 9: glow_outside(img, X, Y, sh * SS * 360 / 780, sh * SS, MASK['pdp1'], pulse(9.99) * .6)
    # token header
    th = sm(seg(t, 9.35, 9.8)) * (1 - sm(seg(t, 10.7, 11.05)))
    if th > 0:
        y0 = 92 - 14 * (1 - th)
        d = int(38 * SS); cxp = 960 - 150
        sw = np.empty((d, d, 3), np.float32); sw[:] = hexbgr(TOK['--terracota'])
        paste(img, (cxp - 20) * SS, (y0 + 6) * SS, sw, rrect(d, d, d / 2) * th)
        put_text(img, '--terracota', cxp + 32, y0, 38, CREAM, th, 'Barlow-SemiBold.ttf', track=.6)
        put_text(img, TOK['--terracota'].upper(), cxp + 236, y0 + 6, 32, MUTED, th, 'Barlow-Regular.ttf')
    # ---- option card: lift, fan into states, tap, fly back
    if 1.55 <= t < 5.4:
        lift = out_back(seg(t, 1.55, 2.1))
        x0, y0, w0, h0 = OPT0; x0 += shift(t)
        g = lerp(1, G, lift)
        # in-place lift (grows around its centre)
        cxl, cyl = x0 + w0 / 2, y0 + h0 / 2
        # travel to the left column (middle slot)
        tr = sm(seg(t, 2.1, 2.85))
        tx, ty = lerp(cxl, LCX, tr), lerp(cyl, OSLOT[1] + OH_ / 2, tr) - 26 * math.sin(math.pi * tr)
        fan = out_back(seg(t, 2.85, 3.45), 1.2)
        back = sm(seg(t, 4.55, 5.3))
        for i, (nm, lab) in enumerate(zip(['opt_default', 'opt_hover', 'opt_selected'], OL)):
            fy = OSLOT[i] + OH_ / 2
            cxi = tx; cyi = lerp(ty, fy, fan) if i != 1 else ty
            alpha = 1.0 if i == 1 else clamp(fan * 1.6)
            mix = sm(seg(t, 2.95 + .1 * i, 3.4 + .1 * i))
            ring = 0.0
            if i == 2:
                ring = .8 * math.sin(math.pi * seg(t, 4.3, 4.9)) + (.35 * back)
                # fly back into its slot on the phone
                cxi = lerp(cxi, cxl, back); cyi = lerp(cyi, cyl, back) - 30 * math.sin(math.pi * back)
                gg = lerp(G, 1.0, back)
            else:
                gg = G
                alpha *= 1 - sm(seg(t, 4.55, 4.95))
                cyi += -16 * sm(seg(t, 4.55, 4.95))           # exit drift
            gi = lerp(1, gg, lift) if t < 2.1 else gg
            w, h = ow * K0 * gi, oh * K0 * gi
            li = (1 - back) if i == 2 else 1.0
            card(img, 'opt_default', cxi - w / 2, cyi - h / 2, w, h, orad * K0 * gi, lift * li, alpha,
                 nm, mix if i else 0.0, ring)
            # label above the card
            la = sm(seg(t, 3.25 + .08 * i, 3.6 + .08 * i)) * (1 - sm(seg(t, 4.45, 4.75)))
            put_text(img, lab.upper(), LCX - OW_ / 2, OSLOT[i] - 42, 26, CREAM if i == 2 else MUTED, la, track=1.5)
        ta = sm(seg(t, 3.55, 3.95)) * (1 - sm(seg(t, 4.45, 4.75)))
        token_tag(img, '--selecionado', TOK['--selecionado'], LCX - OW_ / 2, OSLOT[1] + OH_ + 16, ta)
        token_tag(img, '--selecionado', TOK['--selecionado'], LCX - OW_ / 2, OSLOT[2] + OH_ + 16, ta)
        token_tag(img, '--borda-sel', TOK['--borda-sel'], LCX - OW_ / 2, OSLOT[2] + OH_ + 50, ta)
        touch(img, LCX + 40, OSLOT[2] + OH_ / 2, t - 4.32)
    # selection pulse on landing
    if 5.28 <= t < 5.9:
        x0, y0, w0, h0 = OPT0
        u = seg(t, 5.28, 5.9)
        card_ring = math.sin(math.pi * u) * .55
        pad = int(30 * SS); W_, H_ = int(w0 * SS), int(h0 * SS)
        m = rrect(W_, H_, orad * K0 * SS)[..., 0]
        big = np.zeros((H_ + 2 * pad, W_ + 2 * pad), np.float32); big[pad:-pad, pad:-pad] = m
        b = cv2.GaussianBlur(big, (0, 0), 12 * SS)[..., None] - np.pad(m, pad)[..., None]
        X0, Y0 = int(x0 * SS) - pad, int(y0 * SS) - pad
        img[Y0:Y0 + b.shape[0], X0:X0 + b.shape[1]] += np.clip(b, 0, 1) * TERRA * 1.4 * card_ring
    # bottom bar glint when the button turns on
    if 6.0 <= t < 6.5:
        u = seg(t, 6.0, 6.5)
        x0, y0, w0, h0 = BTN0
        gx = lerp(x0 - 60, x0 + w0 + 60, sm(u))
        yy, xx = np.mgrid[int(y0 * SS):int((y0 + h0) * SS), int(x0 * SS):int((x0 + w0) * SS)].astype(np.float32)
        band = np.exp(-((xx - gx * SS - (yy - y0 * SS) * .35) / (26 * SS)) ** 2)[..., None]
        m = rrect(xx.shape[1], xx.shape[0], h0 * SS / 2)
        reg = img[int(y0 * SS):int((y0 + h0) * SS), int(x0 * SS):int((x0 + w0) * SS)]
        reg += band * m * 120 * math.sin(math.pi * u)
    # ---- button: lift, fan into its four states, collapse back
    if 6.45 <= t < 8.85:
        lift = out_back(seg(t, 6.45, 6.95))
        x0, y0, w0, h0 = BTN0; x0 += shift(t)
        cxl, cyl = x0 + w0 / 2, y0 + h0 / 2
        tr = sm(seg(t, 6.85, 7.55))
        tx, ty = lerp(cxl, RCX, tr), lerp(cyl, BSLOT[1] + BH_ / 2, tr) - 30 * math.sin(math.pi * tr)
        fan = out_back(seg(t, 7.5, 8.05), 1.2) * (1 - sm(seg(t, 8.3, 8.55)))
        back = sm(seg(t, 8.45, 8.85))
        for i, (nm, lab, tk) in enumerate(zip(['btn_disabled', 'btn_default', 'btn_hover', 'btn_pressed'], BL,
                                              ['--pressed', '--terracota', '--terracota-h', '--terracota-p'])):
            fy = BSLOT[i] + BH_ / 2
            cxi = tx; cyi = lerp(ty, fy, fan) if i != 1 else ty
            alpha = 1.0 if i == 1 else clamp(fan * 1.6)
            if i == 1:
                cxi = lerp(cxi, cxl, back); cyi = lerp(cyi, cyl, back)
            gg = lerp(G, 1.0, back) if i == 1 else G
            gi = lerp(1, gg, lift) if t < 6.85 else gg
            w, h = bw * K0 * gi, bh * K0 * gi
            mix = sm(seg(t, 7.6 + .08 * i, 8.0 + .08 * i)) * (1 - sm(seg(t, 8.2, 8.45)))
            card(img, 'btn_default', cxi - w / 2, cyi - h / 2, w, h, h / 2, lift * ((1 - back) if i == 1 else 1), alpha,
                 nm, mix if i != 1 else 0.0)
            la = sm(seg(t, 7.85 + .07 * i, 8.15 + .07 * i)) * (1 - sm(seg(t, 8.2, 8.4)))
            put_text(img, lab.upper(), RCX - BW_ / 2, BSLOT[i] - 42, 26, MUTED, la, track=1.5)
            token_tag(img, tk, TOK[tk], RCX + BW_ / 2, BSLOT[i] - 41, la, 'r')
    return img

# ------------------------------------------------------------------ render
def frame(t):
    img = scene(t)
    Mt, z = camM(t)
    # motion blur (shutter ~0.3 frame) only while the camera moves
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
    if z > 1.15:                                   # light sharpening when the zoom goes up
        bl = cv2.GaussianBlur(out, (0, 0), 1.0); out = out + (out - bl) * .35 * min(1, (z - 1.15) / .3)
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    only = os.environ.get('ONLY')
    if only:                                       # QA: render selected times to PNG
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
