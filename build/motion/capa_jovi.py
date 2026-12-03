"""JOVI Y21 home cover, AAA version: agent -> design system -> every format.
Language: a node pipeline with energy pulses (different from ThumbDrop and Nega Nagô).
0.0-2.2  Claude Code terminal: the request and the skill's checks are typed
2.2-3.4  terminal docks left, a pulse runs to the design-system node (real components inside)
3.4-7.2  pulses leave the DS node and each output arrives: Story on a phone, the site takeover
         (top + side edges glowing), Google Display sizes
7.2-8.7  all 30 real pieces burst out of the DS node into a wall
8.7-10   the wall collapses back into the terminal: "30 peças em 11 min 9 s", then the empty
         prompt again (= frame 0) for a seamless loop."""
import cv2, numpy as np, math, subprocess, sys, os, glob
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else 'capa_jovi.mp4'
W, H, FPS, T = 1920, 1080, 30, 10.0
A = '/home/user/Portfolio_Visual/assets/cases/jovi/'
P = A + 'pecas/'
def L(f): im = cv2.imread(f); assert im is not None, f; return im.astype(np.float32)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def sm(u): u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10)
def seg(t, a, b): return clamp((t - a) / (b - a))
def out_back(u, s=1.3):
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1
def lerp(a, b, u): return a + (b - a) * u

BLUE = np.array([235, 80, 20], np.float32)       # JOVI / Magalu electric blue (BGR)
WHITE = np.array([255, 255, 255], np.float32)

# ---------------------------------------------------------------- background (lilac, like the KV)
def make_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    top = np.array([228, 152, 176], np.float32); bot = np.array([196, 108, 138], np.float32)
    y = (yy / H)[..., None]
    img = top * (1 - y) + bot * y
    r = np.sqrt(((xx - W * .45) / W) ** 2 + ((yy - H * .4) / H) ** 2)
    img *= (1 + .10 * np.clip(1 - r * 1.8, 0, 1))[..., None]
    img += np.random.default_rng(5).normal(0, 1.3, img.shape).astype(np.float32)
    return img
BG = make_bg()

# ---------------------------------------------------------------- cards
_rr = {}
def rrect(w, h, r):
    k = (w, h, r)
    if k not in _rr:
        m = np.zeros((h * 4, w * 4), np.uint8); r4 = r * 4
        cv2.rectangle(m, (r4, 0), (w * 4 - r4, h * 4), 255, -1); cv2.rectangle(m, (0, r4), (w * 4, h * 4 - r4), 255, -1)
        for cx, cy in [(r, r), (w - r, r), (r, h - r), (w - r, h - r)]:
            cv2.circle(m, (cx * 4, cy * 4), r4, 255, -1, cv2.LINE_AA)
        _rr[k] = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return _rr[k]

def place(tex, cx, cy, w, rx=0., ry=0., rz=0., radius=12):
    """perspective-projected placement -> (warped tex, mask) restricted to a bbox"""
    th, tw = tex.shape[:2]
    h = w * th / tw
    Pt = np.float32([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]])
    a, b, c = map(math.radians, (rx, ry, rz))
    Rx = np.float32([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.float32([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.float32([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    Q = Pt @ (Rz @ Ry @ Rx).T
    d = 2400.
    dst = np.float32([[cx + q[0] * d / (d + q[2]), cy + q[1] * d / (d + q[2])] for q in Q])
    x0, y0 = np.floor(dst.min(0)).astype(int) - 2; x1, y1 = np.ceil(dst.max(0)).astype(int) + 2
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0: return None
    Mp = cv2.getPerspectiveTransform(np.float32([[0, 0], [tw, 0], [tw, th], [0, th]]), dst - np.float32([x0, y0]))
    rr = max(1, int(radius * tw / max(w, 1)))
    wt = cv2.warpPerspective(tex, Mp, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    wm = cv2.warpPerspective(rrect(tw, th, min(rr, min(tw, th) // 2)), Mp, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    return (x0, y0, x1, y1, wt, wm)

def card(img, tex, cx, cy, w, rx=0., ry=0., rz=0., alpha=1., shadow=.45, radius=12, glow=0.):
    p = place(tex, cx, cy, w, rx, ry, rz, radius)
    if p is None or alpha <= 0.01: return
    x0, y0, x1, y1, wt, wm = p
    wm = wm * alpha
    if shadow > 0:
        pad = 60
        X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad + 20), min(W, x1 + pad), min(H, y1 + pad + 30)
        m = np.zeros((Y1 - Y0, X1 - X0), np.float32)
        oy = 24
        ya, xa = y0 - Y0 + oy, x0 - X0
        hh, ww = min(wm.shape[0], m.shape[0] - ya), min(wm.shape[1], m.shape[1] - xa)
        if hh > 0 and ww > 0 and ya >= 0: m[ya:ya + hh, xa:xa + ww] = wm[:hh, :ww]
        m = cv2.GaussianBlur(m, (0, 0), 22)
        img[Y0:Y1, X0:X1] *= (1 - shadow * m[..., None])
    if glow > 0:
        pad = 50
        X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
        m = np.zeros((Y1 - Y0, X1 - X0), np.float32)
        m[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = wm
        g = cv2.GaussianBlur(m, (0, 0), 18)[..., None]
        img[Y0:Y1, X0:X1] += g * BLUE * glow
    reg = img[y0:y1, x0:x1]
    img[y0:y1, x0:x1] = reg * (1 - wm[..., None]) + wt * wm[..., None]

def glow_line(img, pts, color, width, strength, sigma):
    m = np.zeros((H, W), np.float32)
    cv2.polylines(m, [np.int32(np.array(pts) * 4)], False, 1.0, width, cv2.LINE_AA, shift=2)
    g = cv2.GaussianBlur(m, (0, 0), sigma)
    img += g[..., None] * color * strength
    return m

# ---------------------------------------------------------------- terminal texture (Claude Code)
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FT = ImageFont.truetype(MONO, 30); FTs = ImageFont.truetype(SANS, 22)
TW_, TH_ = 1200, 560
LINES = [('›', 'desdobrar o KV da JOVI Y21 nos formatos da campanha', (235, 235, 240)),
         ('✓', 'arquivo, fontes e assets verificados', (150, 220, 160)),
         ('✓', 'design system: componentes · variáveis · estilos', (150, 220, 160)),
         ('→', '15 formatos × 2 copies', (255, 200, 120))]
FINAL = ('✓', '30 peças em 11 min 9 s', (150, 220, 160))
def term_tex(t, final=0.0):
    im = Image.new('RGB', (TW_, TH_), (30, 26, 34))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, TW_, 58], fill=(44, 38, 50))
    for i, c in enumerate([(95, 95, 255), (90, 190, 250), (90, 200, 120)]):
        d.ellipse([24 + i * 30, 20, 42 + i * 30, 38], fill=c[::-1])
    d.text((TW_ / 2, 29), 'Claude Code  ·  skill de desdobramento', font=FTs, fill=(190, 182, 200), anchor='mm')
    y = 100
    # typing schedule (seconds): line0 types 0.25-1.0, the checks pop at 1.2, 1.45, 1.7
    shown = []
    if final <= 0:
        n0 = int(len(LINES[0][1]) * seg(t, .25, 1.0))
        shown.append((LINES[0][0], LINES[0][1][:n0], LINES[0][2]))
        for k, tt in [(1, 1.2), (2, 1.45), (3, 1.7)]:
            if t >= tt: shown.append(LINES[k])
    else:
        for k in range(4): shown.append(LINES[k])
        n = int(len(FINAL[1]) * seg(final, 0, .6))
        if final > 0: shown.append((FINAL[0], FINAL[1][:n], FINAL[2]))
    for sym, txt, col in shown:
        d.text((44, y), sym, font=FT, fill=col[::-1] if False else col)
        d.text((88, y), txt, font=FT, fill=(225, 222, 232) if sym != '›' else (245, 245, 250))
        y += 62
    # cursor
    if (int(t * 2.4) % 2 == 0):
        if final <= 0 and t < .25 or (final <= 0 and t < 1.0):
            last = shown[0][1] if shown else ''
            cx = 88 + d.textlength(last, font=FT) + 4
            d.rectangle([cx, 104, cx + 16, 136], fill=(235, 235, 240))
    a = np.array(im)[:, :, ::-1].astype(np.float32)
    return a
def term_empty(t):
    im = term_tex(0.0)
    return im

# ---------------------------------------------------------------- design-system node (real components)
KV = L(P + 'kv.png')
TOPO = L(P + 'topo.png')
lock = TOPO[18:62, 455:640]                # JOVI | Magalu lockup (from the top banner)
cta = KV[0, 0:1].copy()                    # placeholder, replaced below
def find_cta():
    """the blue CTA button of the KV: largest saturated-blue blob"""
    k = KV.astype(np.uint8)
    hsv = cv2.cvtColor(k, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] > 105) & (hsv[..., 0] < 130) & (hsv[..., 1] > 150) & (hsv[..., 2] > 120)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    i = 1 + np.argmax([s[2] * s[3] * (s[2] > 3 * s[3]) for s in st[1:]])
    x, y, w, h = st[i][:4]
    return KV[y - 4:y + h + 4, x - 6:x + w + 6]
cta = find_cta()
def ds_tex():
    w, h = 520, 520
    im = np.zeros((h, w, 3), np.float32); im[:] = (34, 28, 36)
    pil = Image.fromarray(np.zeros((h, w, 3), np.uint8))
    # three component slots, light surface
    for i in range(3):
        y = 70 + i * 140
        cv2.rectangle(im, (40, y), (480, y + 112), (250, 246, 248), -1, cv2.LINE_AA)
    def put(src, cx, cy, maxw, maxh):
        s = min(maxw / src.shape[1], maxh / src.shape[0])
        r = cv2.resize(src, (int(src.shape[1] * s), int(src.shape[0] * s)), interpolation=cv2.INTER_AREA)
        y0, x0 = int(cy - r.shape[0] / 2), int(cx - r.shape[1] / 2)
        im[y0:y0 + r.shape[0], x0:x0 + r.shape[1]] = r
    put(lock, 260, 126, 380, 80)
    put(cta, 260, 266, 380, 74)
    tx = Image.fromarray(np.uint8(im[..., ::-1].clip(0, 255)))
    d = ImageDraw.Draw(tx)
    fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 54)
    d.text((88, 406), 'Aa', font=fb, fill=(20, 20, 24))
    d.text((190, 392), 'Mais bateria.', font=ImageFont.truetype(SANS, 28), fill=(40, 40, 46))
    d.text((190, 428), 'Mais Black Friday.', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28), fill=(20, 20, 24))
    d.text((40, 24), 'design system', font=ImageFont.truetype(SANS, 24), fill=(190, 182, 200))
    return np.array(tx)[:, :, ::-1].astype(np.float32)
DS = ds_tex()

# ---------------------------------------------------------------- outputs
def phone_tex(screen, sw=360):
    sh = int(sw * 16 / 9); b = 16; r = 52
    tw, th = sw + 2 * b, sh + 2 * b
    t = np.zeros((th, tw, 3), np.float32); t[:] = (26, 24, 28)
    s = cv2.resize(screen, (sw, sh), interpolation=cv2.INTER_AREA)
    m = rrect(sw, sh, r - b)[..., None]
    t[b:b + sh, b:b + sw] = t[b:b + sh, b:b + sw] * (1 - m) + s * m
    iw, ih = int(sw * .28), int(sw * .08)
    cv2.rectangle(t, (tw // 2 - iw // 2 + ih // 2, b + 14), (tw // 2 + iw // 2 - ih // 2, b + 14 + ih), (0, 0, 0), -1)
    cv2.circle(t, (tw // 2 - iw // 2 + ih // 2, b + 14 + ih // 2), ih // 2, (0, 0, 0), -1, cv2.LINE_AA)
    cv2.circle(t, (tw // 2 + iw // 2 - ih // 2, b + 14 + ih // 2), ih // 2, (0, 0, 0), -1, cv2.LINE_AA)
    return t, r
PHONE, PHR = phone_tex(L(P + 'mA_story.png'))
ENV = L(A + '07-envelopamento.png')[191:1146, 96:1786].copy()       # desktop takeover, real page
_c = ENV[268:, 215:]
ENV[268:, 215:] = cv2.GaussianBlur(_c, (0, 0), 40) * .3 + np.float32([236, 232, 238]) * .7
# edges of the takeover inside ENV (texture px): top banner and left side skin
EDGE_TOP = (47, 0, 1690, 268)
EDGE_LAT = (47, 268, 215, 955)
DISP = [L(P + n + '.png') for n in ['dA_300x250', 'dA_728x90', 'dA_160x600', 'dB_300x600', 'dA_970x250', 'dB_336x280']]

ALL30 = sorted(glob.glob(P + 'd[AB]_*.png')) + sorted(glob.glob(P + 'm[AB]_*.png')) + sorted(glob.glob(P + 'p[AB]_*.png'))
assert len(ALL30) == 30, len(ALL30)
PIECES = [L(f) for f in ALL30]
# justified wall layout
def wall_layout():
    """rows of equal height; very wide banners are capped in width; rows centred."""
    rowh, gap, maxw, avail = 138, 18, 430, W - 200
    def widths(i):
        h, w = PIECES[i].shape[:2]
        s = rowh / h
        if w * s > maxw: s = maxw / w
        return w * s
    def pack(order):
        rows, row, x = [], [], 0
        for i in order:
            w = widths(i)
            if row and x + gap + w > avail:
                rows.append(row); row, x = [], 0
            x += (gap if row else 0) + w; row.append(i)
        rows.append(row)
        ws = [sum(widths(i) for i in r) + gap * (len(r) - 1) for r in rows]
        return len(rows), np.std(ws) + 3 * (avail - min(ws))
    rng = np.random.default_rng(3); best = None
    for _ in range(4000):
        o = list(rng.permutation(30))
        sc = pack(o)
        if best is None or sc < best[0]: best = (sc, o)
    order = best[1]
    items = []
    for i in order:
        h, w = PIECES[i].shape[:2]
        s = rowh / h
        if w * s > maxw: s = maxw / w
        items.append((i, w * s, h * s))
    rows, row, x = [], [], 0
    for it in items:
        if row and x + gap + it[1] > avail:
            rows.append(row); row, x = [], 0
        x += (gap if row else 0) + it[1]; row.append(it)
    rows.append(row)
    total = len(rows) * rowh + (len(rows) - 1) * gap
    y = (H - total) / 2 + rowh / 2
    out = {}
    for r in rows:
        rw = sum(it[1] for it in r) + gap * (len(r) - 1)
        x = (W - rw) / 2
        for i, w, h in r:
            out[i] = (x + w / 2, y, w); x += w + gap
        y += rowh + gap
    return out
WALL = wall_layout()

# ---------------------------------------------------------------- scene graph
TERM_C = (960, 540, 1080)        # centre & width when full
TERM_L = (320, 560, 460)         # docked left
DS_C = (770, 560, 300)
OUT_C = (1390, 560)
def bez(p0, p1, p2, u):
    return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
            (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
def pulse(img, p0, p1, p2, t, t0, dur, path_alpha=1.0):
    """dotted guide + travelling energy dot with trail"""
    pts = [bez(p0, p1, p2, k / 60) for k in range(61)]
    if path_alpha > 0:
        m = np.zeros((H, W), np.float32)
        for k in range(0, 60, 2):
            cv2.circle(m, (int(pts[k][0] * 4), int(pts[k][1] * 4)), 8, 1.0, -1, cv2.LINE_AA, shift=2)
        img[:] = img * (1 - .55 * path_alpha * m[..., None]) + np.array([250, 240, 250], np.float32) * .55 * path_alpha * m[..., None]
    u = seg(t, t0, t0 + dur)
    if 0 < u < 1:
        ue = sm(u)
        tr = [bez(p0, p1, p2, clamp(ue - k * .012)) for k in range(14)]
        glow_line(img, tr, BLUE, 10, 1.6, 10)
        glow_line(img, tr[:6], WHITE, 6, .9, 3)
        hx, hy = tr[0]
        m = np.zeros((H, W), np.float32); cv2.circle(m, (int(hx), int(hy)), 9, 1, -1, cv2.LINE_AA)
        img += cv2.GaussianBlur(m, (0, 0), 14)[..., None] * BLUE * 2.2
        img[:] = img * (1 - m[..., None]) + WHITE * m[..., None]
    if 1 <= seg(t, t0, t0 + dur + .25) < 1.0 or 0 <= t - (t0 + dur) < .3:
        a = 1 - (t - t0 - dur) / .3
        if 0 < a <= 1:
            m = np.zeros((H, W), np.float32)
            cv2.circle(m, (int(p2[0]), int(p2[1])), int(20 + 60 * (1 - a)), 1, 3, cv2.LINE_AA)
            img += cv2.GaussianBlur(m, (0, 0), 4)[..., None] * BLUE * 1.4 * a

def term_state(t):
    """(cx, cy, w, alpha)"""
    if t < 2.2: return TERM_C + (1.,)
    if t < 8.8:
        u = sm(seg(t, 2.2, 2.75))
        return (lerp(TERM_C[0], TERM_L[0], u), lerp(TERM_C[1], TERM_L[1], u), lerp(TERM_C[2], TERM_L[2], u),
                1 - sm(seg(t, 3.65, 3.95)) + sm(seg(t, 6.1, 6.45))) if t < 7.2 else (TERM_L[0], TERM_L[1], TERM_L[2], 1 - sm(seg(t, 7.2, 7.5)))
    u = sm(seg(t, 8.8, 9.3))
    return (lerp(TERM_L[0], TERM_C[0], u), lerp(TERM_L[1], TERM_C[1], u), lerp(TERM_L[2], TERM_C[2], u), sm(seg(t, 8.8, 9.0)))

# ---------------------------------------------------------------- camera
CAM = [(0.0, 960, 540, 1.12), (1.9, 960, 540, 1.16), (2.8, 960, 545, 1.0),
       (3.5, 960, 545, 1.0), (3.9, 1120, 560, 1.08), (4.6, 1130, 560, 1.08),
       (5.0, 1180, 510, 1.08), (5.9, 1175, 512, 1.08),          # close on the takeover edges
       (6.4, 980, 545, 1.02), (7.1, 980, 545, 1.02),
       (7.6, 960, 540, 1.0), (8.6, 960, 540, 1.03),
       (9.3, 960, 540, 1.12), (10.0, 960, 540, 1.12)]
def cam(t):
    for a, b in zip(CAM, CAM[1:]):
        if a[0] <= t <= b[0]:
            u = sm((t - a[0]) / (b[0] - a[0]))
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, math.exp(lerp(math.log(a[3]), math.log(b[3]), u))
    return CAM[-1][1:]

def render(t):
    img = BG.copy()
    # ---- terminal
    tcx, tcy, tw, ta = term_state(t)
    final = seg(t, 9.0, 9.9) if t >= 8.8 else 0
    if t >= 9.92: final = 0          # clear to the empty prompt = frame 0
    tt = t if t < 8.8 else (0.0 if t >= 9.92 else 2.2)
    if t < 9.6:
        tex = term_tex(tt, final)
    else:
        u = sm(seg(t, 9.6, 9.9))
        full = term_tex(2.2, 1.0); empty = term_tex(0.0)
        tex = full * (1 - u) + empty * u
    def draw_term():
        if ta > 0:
            card(img, tex, tcx, tcy, tw, alpha=ta, shadow=.5, radius=22)
    if t < 8.75: draw_term()
    # KV attachment drops into the request
    if .1 < t < 2.4:
        u = out_back(seg(t, .1, .55), 1.4)
        fade = 1 - sm(seg(t, 2.1, 2.4))
        card(img, KV, lerp(1560, 1330, u), lerp(250, 300, u), 300, rz=lerp(-8, 3, u), alpha=min(1, seg(t, .1, .2) * 2) * fade, shadow=.35, radius=10)
    # ---- design system node
    if 2.5 < t < 7.6:
        u = out_back(seg(t, 2.95, 3.4), 1.3)
        a = seg(t, 2.95, 3.05) * (1 - sm(seg(t, 7.3, 7.6)))
        pul = .6 * max(0, 1 - abs(t - 3.05) / .3) + .5 * sum(max(0, 1 - abs(t - x) / .25) for x in (3.6, 4.7, 6.1))
        card(img, DS, DS_C[0], DS_C[1], DS_C[2] * (.6 + .4 * u), alpha=a, shadow=.45, radius=28, glow=pul)
    # pulse terminal -> DS
    if 2.6 < t < 3.4:
        pulse(img, (TERM_L[0] + TERM_L[2] / 2, TERM_L[1]), (650, 420), (DS_C[0] - DS_C[2] / 2, DS_C[1]), t, 2.6, .45,
              path_alpha=sm(seg(t, 2.6, 2.8)) * (1 - sm(seg(t, 3.2, 3.4))))
    # ---- outputs, one after the other in the right area
    src = (DS_C[0] + DS_C[2] / 2, DS_C[1])
    # 1) Meta Story on a phone
    if 3.4 < t < 5.0:
        pulse(img, src, (1180, 420), (OUT_C[0] - 170, 560), t, 3.4, .35, path_alpha=(1 - sm(seg(t, 4.5, 4.8))))
        u = out_back(seg(t, 3.75, 4.25), 1.2); out = sm(seg(t, 4.6, 5.0))
        card(img, PHONE, lerp(OUT_C[0] - 120, OUT_C[0], u) - 260 * out, OUT_C[1] + 30, 330 * (.7 + .3 * u),
             ry=lerp(-35, -6, u) - 50 * out, alpha=seg(t, 3.75, 3.85) * (1 - out), shadow=.5, radius=PHR * 330 / PHONE.shape[1])
    # 2) site takeover with its edges
    if 4.5 < t < 6.5:
        pulse(img, src, (1180, 380), (OUT_C[0] - 300, 470), t, 4.5, .35, path_alpha=(1 - sm(seg(t, 5.9, 6.2))))
        u = out_back(seg(t, 4.8, 5.3), 1.1); out = sm(seg(t, 6.05, 6.45))
        cx, cy, w = OUT_C[0] - 10 - 300 * out, 500, 760 * (.75 + .25 * u)
        card(img, ENV, cx, cy, w, ry=lerp(28, 4, u) - 45 * out, rx=lerp(10, 0, u), alpha=seg(t, 4.8, 4.9) * (1 - out), shadow=.5, radius=14)
        # glowing outlines on the top banner and the side skin (the "edges")
        ea = sm(seg(t, 5.25, 5.45)) * (1 - out) * (1 - sm(seg(t, 5.95, 6.1)))
        if ea > 0:
            s = w / ENV.shape[1]; hh = ENV.shape[0] * s
            ox, oy = cx - w / 2, cy - hh / 2
            m = np.zeros((H, W), np.float32)
            for (a0, b0, a1, b1) in (EDGE_TOP, EDGE_LAT):
                cv2.rectangle(m, (int(ox + a0 * s), int(oy + b0 * s)), (int(ox + a1 * s), int(oy + b1 * s)), 1.0, 3, cv2.LINE_AA)
            ph = .6 + .4 * math.sin(t * 14)
            img += cv2.GaussianBlur(m, (0, 0), 9)[..., None] * BLUE * 2.0 * ea * ph
            img[:] = img * (1 - m[..., None] * ea) + WHITE * m[..., None] * ea
    # 3) Google Display sizes cascading
    if 5.9 < t < 7.4:
        pulse(img, src, (1180, 600), (OUT_C[0] - 260, 600), t, 5.9, .3, path_alpha=(1 - sm(seg(t, 6.9, 7.2))))
        pos = [(1250, 380, 250), (1390, 770, 520), (1640, 520, 120), (1470, 470, 190), (1360, 620, 560), (1170, 560, 210)]
        for k, (im, (x, y, w)) in enumerate(zip(DISP, pos)):
            t0 = 6.15 + k * .08
            u = out_back(seg(t, t0, t0 + .4), 1.5)
            out = sm(seg(t, 7.05, 7.35))
            card(img, im, lerp(src[0] + 60, x, u), lerp(src[1], y, u), w * (.3 + .7 * u), rz=lerp(-12, 0, u),
                 alpha=seg(t, t0, t0 + .06) * (1 - out), shadow=.4, radius=6)
    # ---- the wall of all 30 pieces
    if 7.15 < t < 9.4:
        for j, i in enumerate(sorted(WALL, key=lambda i: WALL[i][0] + WALL[i][1] * .3)):
            x, y, w = WALL[i]
            t0 = 7.2 + j * .022
            u = out_back(seg(t, t0, t0 + .45), 1.35)
            # collapse into the terminal
            c = sm(seg(t, 8.75 + j * .008, 9.25 + j * .008))
            cx, cy = lerp(lerp(DS_C[0], x, u), TERM_C[0], c), lerp(lerp(DS_C[1], y, u), TERM_C[1], c)
            ww = lerp(w * (.25 + .75 * u), w * .12, c)
            a = seg(t, t0, t0 + .05) * (1 - sm(seg(t, 9.0 + j * .008, 9.3 + j * .008)))
            card(img, PIECES[i], cx, cy, ww, rx=lerp(35, 0, u), rz=lerp(8 * ((j % 3) - 1), 0, u), alpha=a, shadow=.25 if c < .5 else 0, radius=6)
    if t >= 8.75: draw_term()
    # ---- camera
    cx, cy, z = cam(t)
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), W - hw); cy = min(max(cy, hh), H - hh)
    M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    return out

if __name__ == '__main__':
    at = os.environ.get('AT')
    if at:
        for tt in at.split(','):
            cv2.imwrite('at_%s.png' % tt, render(float(tt)).clip(0, 255).astype(np.uint8))
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H),
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                          '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)):
        p.stdin.write(render(i / FPS).clip(0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(OUT)
