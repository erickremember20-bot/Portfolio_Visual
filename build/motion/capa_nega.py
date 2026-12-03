"""Nega Nagô home cover, 'AAA' version: big frontal phone, real site screens,
components lifting off the screen, camera following the action. Loops seamlessly."""
import cv2, numpy as np, os, sys, math, subprocess
from front import Phone, rrect_mask, blend
from warp import touch

OUT = sys.argv[1] if len(sys.argv) > 1 else 'capa_nega.mp4'
FPS, T = 30, 9.0
OW, OH = 1920, 1080
SS = 1.5
CW, CH = int(OW * SS), int(OH * SS)
VW, VH = 360, 780                       # css viewport of the captures (DPR 3)

def L(f):
    im = cv2.imread(f)
    assert im is not None, f
    return im

cf = lambda n: L('cf/%s.png' % n)
WA = sorted(os.listdir('cwe'))
wa = {n: L('cwe/' + n) for n in WA}
S = {n: cf(n) for n in ['h0', 'p0', 'p1', 'fd', 'fm', 'fp']}
FS1 = [cf('fs1_%d' % i) for i in range(19)]
FS2 = [cf('fs2_%d' % i) for i in range(15)]
FS3 = [cf('fs3_%d' % i) for i in range(19)]

# ---------------------------------------------------------------- easing
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def sm(u): u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10)
def out_back(u, s=1.25):
    u = clamp(u); u -= 1
    return u * u * ((s + 1) * u + s) + 1
def seg(t, a, b): return clamp((t - a) / (b - a))

# ---------------------------------------------------------------- background (brand orange)
def make_bg():
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    r = np.sqrt(((xx - CW * .5) / CW) ** 2 * 1.2 + ((yy - CH * .46) / CH) ** 2)
    c0 = np.array([48, 100, 222], np.float32)   # BGR warm centre
    c1 = np.array([22, 50, 140], np.float32)    # deep edge
    k = np.clip(r / .75, 0, 1)[..., None] ** 1.4
    img = c0 * (1 - k) + c1 * k
    img += np.random.default_rng(7).normal(0, 1.4, img.shape).astype(np.float32)
    return img

# phone: screen 880 out-px tall, centred
SH = 900 * SS
SW = SH * VW / VH
PH = Phone(int(CW / 2 - SW / 2), int(CH / 2 - SH / 2), int(SW), int(SH), bezel=int(14 * SS), radius=int(54 * SS))
K = PH.sw / VW                            # canvas px per css

BASE = make_bg()
PH.draw_body(BASE)

# ---------------------------------------------------------------- screen content (capture res)
def push(a, b, u, back=False):
    """app-style push transition from a to b."""
    u = sm(u)
    w = a.shape[1]
    o = np.zeros_like(a, dtype=np.float32)
    if back:
        u2 = 1 - u
        a, b = b, a
    else:
        u2 = u
    ox = int(-.28 * w * u2); nx = int(w * (1 - u2))
    A = a.astype(np.float32) * (1 - .25 * u2)
    o[:] = 0
    if ox < 0: o[:, :w + ox] = A[:, -ox:]
    else: o[:] = A
    if nx < w:
        o[:, nx:] = b[:, :w - nx]
        if nx > 0:
            sh = np.linspace(.0, .25, min(40, nx))[::-1]
            o[:, nx - len(sh):nx] *= (1 - sh)[None, :, None]
    return o.clip(0, 255).astype(np.uint8)

def frames(seq, u):
    return seq[int(round(clamp(u) * (len(seq) - 1)))]

def wa_frame(c, s):
    best = min(WA, key=lambda n: abs(float(n[2:7]) - c) + abs(float(n[8:13]) - s))
    return wa[best]

TAPS = [  # (time, css x, css y)
    (0.55, 66, 400), (1.55, 180, 340), (3.35, 227, 365), (4.60, 96, 229),
    (4.90, 96, 472), (6.15, 180, 695), (7.02, 344, 740)]

def content(t):
    if t < 0.95: c = S['h0']
    elif t < 1.35: c = push(S['h0'], S['p0'], seg(t, .95, 1.35))
    elif t < 1.62: c = S['p0']
    elif t < 2.75: c = S['p1']
    elif t < 3.15: c = push(S['p1'], FS1[-1], seg(t, 2.75, 3.15))
    elif t < 3.42: c = FS1[-1]
    elif t < 4.10: c = S['fd']
    elif t < 4.45: c = frames(FS2, sm(seg(t, 4.10, 4.45)))
    elif t < 4.67: c = FS2[-1]
    elif t < 4.97: c = S['fm']
    elif t < 5.60: c = S['fp']
    elif t < 5.95: c = frames(FS3, sm(seg(t, 5.60, 5.95)))
    elif t < 6.30: c = FS3[-1]
    elif t < 6.65: c = push(FS3[-1], wa_frame(0, 0), seg(t, 6.30, 6.65))
    elif t < 7.05: c = wa_frame(sm(seg(t, 6.70, 7.00)), 0)
    elif t < 8.40: c = wa_frame(1, sm(seg(t, 7.05, 7.40)))
    elif t < 8.85: c = push(wa_frame(1, 1), S['h0'], seg(t, 8.40, 8.85), back=True)
    else: c = S['h0']
    c = c.copy()
    # button press on "Finalizar e enviar no Zap"
    if 6.10 < t < 6.35:
        a = 1 - abs((t - 6.20) / .12)
        if a > 0:
            y0, y1 = 668 * 3, 722 * 3
            c[y0:y1] = (c[y0:y1].astype(np.float32) * (1 - .18 * a)).astype(np.uint8)
    for tt, x, y in TAPS:
        c = touch(c, x, y, t - tt, 3)
    return c

# ---------------------------------------------------------------- lifted components
CROPS = {  # name: (frame, css rect x,y,w,h, radius css)
    'box':    (S['h0'], (12, 322, 112, 162), 12),
    'chanel': (S['p1'], (14, 303, 332, 76), 10),
    'total':  (S['p1'], (12, 614, 338, 72), 10),
    'cal':    (S['fd'], (13, 172, 333, 316), 12),
    'per':    (S['fm'], (14, 202, 332, 54), 10),
    'pix':    (S['fp'], (14, 434, 332, 76), 10),
    'msg':    (wa_frame(1, 1), (48, 372, 304, 328), 12),
}
def crop(name):
    im, (x, y, w, h), r = CROPS[name]
    return im[y * 3:(y + h) * 3, x * 3:(x + w) * 3], (x, y, w, h), r

# (name, t_in, t_out, target centre in OUT px, target width OUT px)
LIFTS = [
    ('box',    0.62, 1.55, (420, 520), 340),
    ('chanel', 1.68, 2.80, (1520, 450), 640),
    ('total',  1.92, 2.80, (1497, 655), 650),
    ('cal',    3.48, 4.25, (420, 540), 660),
    ('per',    4.72, 5.65, (1510, 465), 630),
    ('pix',    5.00, 5.65, (1510, 610), 630),
    ('msg',    7.45, 8.35, (1490, 540), 600),
]
PREP = {}
def prep(name):
    if name not in PREP:
        c, rect, r = crop(name)
        if name in ('box', 'total'):   # give these a card with padding
            p = 18 if name == 'box' else 36
            c = cv2.copyMakeBorder(c, p, p, p, p, cv2.BORDER_CONSTANT, value=tuple(int(v) for v in c[2, c.shape[1] // 2]))
            rect = (rect[0] - p / 3, rect[1] - p / 3, rect[2] + 2 * p / 3, rect[3] + 2 * p / 3)
        PREP[name] = (c, rect, r)
    return PREP[name]

def draw_card(img, im, cx, cy, w, radius_css, css_w, lift, alpha):
    h = w * im.shape[0] / im.shape[1]
    w, h = int(round(w)), int(round(h))
    if w < 8 or alpha <= 0.01: return
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    r = max(4, int(radius_css * w / css_w))
    # shadow
    pad = int(60 * SS)
    sx0, sy0 = max(0, x0 - pad), max(0, y0 - pad)
    sx1, sy1 = min(CW, x0 + w + pad), min(CH, y0 + h + pad + int(40 * SS))
    if sx1 > sx0 and sy1 > sy0:
        m = np.zeros((sy1 - sy0, sx1 - sx0), np.float32)
        dy = int((6 + 26 * lift) * SS)
        mm = rrect_mask(w, h, r)[..., 0]
        ys, xs = y0 - sy0 + dy, x0 - sx0
        ya, xa = max(0, ys), max(0, xs)
        yb, xb = min(m.shape[0], ys + h), min(m.shape[1], xs + w)
        if yb > ya and xb > xa:
            m[ya:yb, xa:xb] = mm[ya - ys:yb - ys, xa - xs:xb - xs]
        m = cv2.GaussianBlur(m, (0, 0), (8 + 26 * lift) * SS)[..., None]
        img[sy0:sy1, sx0:sx1] *= (1 - (.25 + .30 * lift) * alpha * m)
    c = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA if w < im.shape[1] else cv2.INTER_CUBIC).astype(np.float32)
    mask = rrect_mask(w, h, r) * alpha
    xa, ya = max(0, x0), max(0, y0)
    xb, yb = min(CW, x0 + w), min(CH, y0 + h)
    if xb <= xa or yb <= ya: return
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - mask[ya - y0:yb - y0, xa - x0:xb - x0]) + \
        c[ya - y0:yb - y0, xa - x0:xb - x0] * mask[ya - y0:yb - y0, xa - x0:xb - x0]
    # thin light rim for separation from the orange
    if lift > .3:
        ring = np.zeros((h, w), np.uint8)
        cv2.rectangle(ring, (0, 0), (w - 1, h - 1), 255, 1)

def lifts(img, t):
    for name, ti, to, (tx, ty), tw in LIFTS:
        if t < ti or t > to + .4: continue
        im, (x, y, w, h), r = prep(name)
        sx, sy = PH.x + (x + w / 2) * K, PH.y + (y + h / 2) * K
        sw = w * K
        u = out_back(seg(t, ti, ti + .55), 1.15)
        ul = sm(seg(t, ti, ti + .45))
        cx = sx + (tx * SS - sx) * u
        cy = sy + (ty * SS - sy) * u
        cw = sw + (tw * SS - sw) * u
        alpha = min(1, seg(t, ti, ti + .08) * 1.0)
        if t > to:  # exit: drift down, shrink a touch, fade
            v = sm(seg(t, to, to + .32))
            cy += 30 * SS * v; cw *= 1 - .06 * v; alpha *= 1 - v
        draw_card(img, im, cx, cy, cw, r, w, ul, alpha)

# ---------------------------------------------------------------- camera
CAM = [(0.00, 960, 540, 1.000), (0.50, 960, 540, 1.015),
       (0.95, 840, 540, 1.060), (1.45, 830, 540, 1.060),
       (1.95, 1090, 540, 1.060), (2.70, 1100, 540, 1.060),
       (3.60, 830, 540, 1.060), (4.20, 840, 540, 1.060),
       (4.95, 1090, 540, 1.060), (5.60, 1090, 540, 1.060),
       (6.20, 960, 560, 1.070),                               # close on the green button
       (6.80, 960, 540, 1.040),
       (7.60, 1100, 540, 1.060), (8.30, 1100, 540, 1.060),
       (8.85, 960, 540, 1.000), (9.00, 960, 540, 1.000)]
def cam(t):
    for a, b in zip(CAM, CAM[1:]):
        if a[0] <= t <= b[0]:
            u = sm((t - a[0]) / (b[0] - a[0]))
            return (a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u,
                    math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u))
    return CAM[-1][1:]

def render(t):
    img = BASE.copy()
    PH.draw_screen(img, content(t))
    lifts(img, t)
    cx, cy, z = cam(t)
    hw, hh = OW / 2 / z, OH / 2 / z
    cx = min(max(cx, hw), OW - hw); cy = min(max(cy, hh), OH - hh)
    s = z / SS
    M = np.float32([[s, 0, OW / 2 - s * cx * SS], [0, s, OH / 2 - s * cy * SS]])
    return cv2.warpAffine(img.clip(0, 255).astype(np.uint8), M, (OW, OH), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)

if __name__ == '__main__':
    only = os.environ.get('AT')
    if only:
        for tt in only.split(','):
            cv2.imwrite('../nc/at_%s.png' % tt, render(float(tt)))
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (OW, OH),
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                          '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    N = int(T * FPS)
    for i in range(N):
        p.stdin.write(render(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print(OUT, N)
