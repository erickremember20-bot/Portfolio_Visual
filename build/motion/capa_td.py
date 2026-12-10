"""ThumbDrop home cover, AAA version.
A (0-6.0s)  editor flow (centered base video) + virtual camera + AI effects; Passo 1 shows the real
            green-screen photo, and the "Remover fundo" scan takes the green away (v2, Dec 2026)
B (6.0-7.3) download -> the thumbnail lifts out of the editor in 3D with a light sweep
C (7.3-11.4) lands in a video feed next to the other published thumbs; v3 (Dec 2026): coda 8.5-10.0, the BYD
            thumb comes forward out of the feed with its label (Publieditorial · BYD Song Pro Flex DM-i, no ar no
            Canaltech, green check = the product's "confirmed" colour); then the feed scrolls
D (11.4-12.5) back to the empty editor (identical to frame 0) for a seamless loop."""
import cv2, numpy as np, math, subprocess, sys, os, glob

OUT = sys.argv[1] if len(sys.argv) > 1 else 'capa_td.mp4'
W, H, FPS = 1920, 1080, 30
T = 13.7
K0, K1 = 8.5, 10.0                                     # BYD coda window
FR = sorted(glob.glob('fr/*.png'))                     # centered base video, 240 frames
BGM = np.load('bgm.npy')                               # clean light background model

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def sm(u): u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10)
def seg(t, a, b): return clamp((t - a) / (b - a))
def out_back(u, s=1.3):
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1

CYAN = np.array([255, 205, 60], np.float32)     # BGR
VIOL = np.array([245, 90, 160], np.float32)
GOLD = np.array([70, 205, 255], np.float32)

_cache = {}
def src(i):
    i = int(clamp(i, 0, len(FR) - 1))
    if i not in _cache:
        if len(_cache) > 40: _cache.clear()
        _cache[i] = cv2.imread(FR[i]).astype(np.float32)
    return _cache[i].copy()

# ---------------------------------------------------------------- drawing helpers
def add_glow(img, mask, color, strength, sigma):
    g = cv2.GaussianBlur(mask, (0, 0), sigma)
    img += g[..., None] * color[None, None, :] * strength
def star(mask, x, y, r, a=1.0):
    p = []
    for k in range(8):
        ang = k * math.pi / 4 - math.pi / 2
        rr = r if k % 2 == 0 else r * .28
        p.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    cv2.fillPoly(mask, [np.int32(np.array(p) * 4)], a, cv2.LINE_AA, shift=2)
def grad_ring(img, x0, y0, x1, y1, r, t, alpha, thick=4):
    """animated cyan->violet gradient ring with bloom around a rect"""
    if alpha <= 0: return
    m = np.zeros(img.shape[:2], np.float32)
    cv2.rectangle(m, (x0, y0), (x1, y1), 1.0, thick, cv2.LINE_AA)
    yy, xx = np.mgrid[y0 - 40:y1 + 40, x0 - 40:x1 + 40]
    ang = (np.arctan2(yy - (y0 + y1) / 2, xx - (x0 + x1) / 2) + t * 5) % (2 * math.pi)
    k = (np.sin(ang) * .5 + .5)[..., None].astype(np.float32)
    col = CYAN * k + VIOL * (1 - k)
    sl = (slice(max(0, y0 - 40), y1 + 40), slice(max(0, x0 - 40), x1 + 40))
    mm = m[sl]; cc = col[:mm.shape[0], :mm.shape[1]]
    g = cv2.GaussianBlur(mm, (0, 0), 10)
    img[sl] = img[sl] * (1 - mm[..., None] * alpha) + cc * mm[..., None] * alpha + cc * g[..., None] * 1.6 * alpha

def touch(img, x, y, age):
    if age < 0 or age > .45: return
    a = min(1, age / .07) * (1 - max(0, (age - .15) / .3))
    r = int(26 + 14 * min(1, age / .2))
    ov = img.copy(); cv2.circle(ov, (int(x), int(y)), r, (255, 255, 255), -1, cv2.LINE_AA)
    img[:] = img * (1 - .38 * a) + ov * .38 * a
    ov = img.copy(); cv2.circle(ov, (int(x), int(y)), r, (255, 255, 255), 2, cv2.LINE_AA)
    img[:] = img * (1 - .6 * a) + ov * .6 * a

RNG = np.random.default_rng(11)
SPARKS = []      # (t0, x, y, vx, vy, r, life)
def emit(t, x, y, n, spread=1.0):
    for _ in range(n):
        SPARKS.append((t, x + RNG.normal(0, 6), y, RNG.normal(0, 90) * spread, RNG.normal(-60, 70),
                       RNG.uniform(5, 13), RNG.uniform(.45, .9)))
def draw_sparks(img, t):
    m = np.zeros(img.shape[:2], np.float32)
    for (t0, x, y, vx, vy, r, life) in SPARKS:
        a = t - t0
        if a < 0 or a > life: continue
        k = a / life
        star(m, x + vx * a, y + vy * a + 40 * a * a, r * (1 - k * .6) * min(1, a / .08), 1 - k)
    if m.max() > 0:
        img[:] = img * (1 - m[..., None]) + m[..., None] * np.array([255, 255, 255], np.float32)
        add_glow(img, m, GOLD, 1.3, 6)

# ---------------------------------------------------------------- geometry of the base video
CANVAS = (404, 336, 1252, 816)          # thumb canvas inside the editor
BTN_RM = (92, 566, 400, 620)            # "Remover fundo" button in the left popout
TILE_DR = (1558, 336, 1706, 464)        # "Dramático" tile in the filter popout
BTN_DL = (1332, 832, 1516, 872)         # "Baixar PNG" button
WIPE = [(1.9, 1252), (2.0, 1249), (2.1, 1236), (2.2, 1199), (2.3, 1125), (2.4, 1005), (2.5, 826),
        (2.6, 647), (2.7, 527), (2.8, 455), (2.9, 417), (3.0, 404)]
def wipe_x(t):
    for a, b in zip(WIPE, WIPE[1:]):
        if a[0] <= t <= b[0]:
            return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0])
    return None

# subject outline (thin white stroke around the cut-out) for the AI scan
_f = cv2.imread(FR[39]).astype(np.int16)
x0, y0, x1, y1 = CANVAS
reg = _f[y0:y1, x0:x1]
wh = ((reg.min(2) > 200) & (np.ptp(reg, 2) < 30)).astype(np.uint8)
wh[:, int((x1 - x0) * .62):] = 0               # left part only (the person)
OUTLINE = np.zeros((H, W), np.float32); OUTLINE[y0:y1, x0:x1] = wh

# Passo 1 as it really is: the photo arrives on its green screen (Figma, Thumbdrop_mockups, Desktop · Passo 1).
# Same composition as the recorded canvas, so only the background changes when "Remover fundo" runs.
_GP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'thumbdrop', 'passo1_fundo_verde.jpg')
GREEN = cv2.resize(cv2.imread(_GP), (CANVAS[2] - CANVAS[0], CANVAS[3] - CANVAS[1]), interpolation=cv2.INTER_AREA).astype(np.float32)
_E = cv2.imread(FR[8]).astype(np.float32)[CANVAS[1]:CANVAS[3], CANVAS[0]:CANVAS[2]]     # empty dropzone
_C = cv2.imread(FR[46]).astype(np.float32)[CANVAS[1]:CANVAS[3], CANVAS[0]:CANVAS[2]]    # cut-out, before any fx
_D = (_C - _E).ravel(); _DD = float(_D @ _D)
def greenify(f, i, t):
    """Before the scan the canvas shows the green-screen photo; the scan line removes the green behind it."""
    if t >= 1.56 or i < 11: return
    x0, y0, x1, y1 = CANVAS
    reg = f[y0:y1, x0:x1]
    a = float(np.clip(((reg - _E).ravel() @ _D) / _DD, 0, 1)) if i < 26 else 1.0     # upload fade-in weight
    g = reg + a * (GREEN - _C)
    if t <= 1.0:
        f[y0:y1, x0:x1] = g; return
    sx = (x1 - x0) * sm(seg(t, 1.0, 1.55))
    xx = np.arange(x1 - x0, dtype=np.float32)[None, :, None]
    k = np.clip((xx - sx) / 70 + 1, 0, 1)            # 0 = removed (left of the line), 1 = green; soft 70 px tail
    out = reg * (1 - k) + g * k
    tail = np.clip(1 - np.abs(xx - sx + 35) / 35, 0, 1) * (1 - k)    # light where the green dissolves
    f[y0:y1, x0:x1] = out + tail * CYAN[None, None, :] * .25

RING = {'tile': 1.0}
def fx(img, t, tr=None, ts=None):
    """AI effects on the editor (base-video coordinates). tr/ts: clock for ring rotation / sparks (hold-aware)."""
    tr = t if tr is None else tr; ts = t if ts is None else ts
    # 1) Remover fundo: button glows, tap, AI scan reveals the subject outline
    if .70 < t < 1.75:
        a = sm(seg(t, .70, .85)) * (1 - sm(seg(t, 1.55, 1.75)))
        grad_ring(img, BTN_RM[0], BTN_RM[1], BTN_RM[2], BTN_RM[3], 8, tr, a, 3)
    touch(img, 300, 593, t - .95)
    if 1.0 < t < 1.75:
        u = sm(seg(t, 1.0, 1.55))
        sx = x0 + (x1 - x0) * u
        band = np.zeros((H, W), np.float32)
        cv2.rectangle(band, (int(sx) - 3, y0), (int(sx) + 3, y1), 1, -1)
        fade = 1 - sm(seg(t, 1.5, 1.75))
        add_glow(img, band, CYAN, 2.2 * fade, 18)
        img[y0:y1, max(0, int(sx) - 2):int(sx) + 2] = 255
        revealed = OUTLINE.copy(); revealed[:, int(sx):] = 0
        add_glow(img, revealed * fade, VIOL, 2.4, 3)
        add_glow(img, revealed * fade, CYAN, 1.2, 10)
        if int(t * 30) % 2 == 0: emit(t, sx, RNG.uniform(y0 + 40, y1 - 40), 2)
    # 2) Filtro de IA: Dramático tile ring, glowing blade on the wipe, sparkles
    if 1.85 < t < 3.25:
        a = sm(seg(t, 1.85, 2.0)) * (1 - sm(seg(t, 3.05, 3.25)))
        grad_ring(img, TILE_DR[0], TILE_DR[1], TILE_DR[2], TILE_DR[3], 10, tr, a * RING['tile'], 3)
    wx = wipe_x(t)
    if wx is not None and 2.0 <= t <= 3.0:
        band = np.zeros((H, W), np.float32)
        cv2.rectangle(band, (int(wx) - 2, y0), (int(wx) + 2, y1), 1, -1)
        add_glow(img, band, VIOL, 2.0, 26)
        add_glow(img, band, CYAN, 2.4, 8)
        if int(t * 30) % 1 == 0: emit(t, wx, RNG.uniform(y0 + 30, y1 - 30), 2, .6)
    if 3.0 < t < 3.35:   # canvas "flash" once the AI filter lands
        a = (1 - seg(t, 3.0, 3.35)) * .22
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a) + 255 * a
    draw_sparks(img, ts)
    # 3) download tap
    if 5.55 < t < 6.05:
        a = sm(seg(t, 5.55, 5.7))
        grad_ring(img, BTN_DL[0], BTN_DL[1], BTN_DL[2], BTN_DL[3], 8, t, a, 3)
    touch(img, 1424, 852, t - 5.8)

# ---------------------------------------------------------------- camera (approved keys)
CAM = [(0.00, 960, 540, 1.00), (0.55, 960, 540, 1.05),
       (1.00, 720, 575, 1.40), (1.80, 735, 575, 1.40),
       (2.25, 1180, 570, 1.28), (3.65, 1195, 575, 1.28),
       (4.10, 780, 640, 1.50), (4.65, 795, 640, 1.50),
       (5.05, 1150, 620, 1.26), (5.60, 1160, 620, 1.27),
       (6.00, 1120, 640, 1.18), (6.60, 960, 540, 1.00)]
def cam(t):
    if t >= CAM[-1][0]: return CAM[-1][1:]
    for a, b in zip(CAM, CAM[1:]):
        if a[0] <= t <= b[0]:
            u = sm((t - a[0]) / (b[0] - a[0]))
            return (a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u,
                    math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u))
CAM_OVR = [0.0, (985, 600, 1.50)]       # v3: during the AI hold the camera frames the progress card + chosen tile
def camM(t):
    cx, cy, z = cam(t)
    w_, (tx_, ty_, tz_) = CAM_OVR
    if w_ > 0:
        cx += (tx_ - cx) * w_; cy += (ty_ - cy) * w_; z = math.exp(math.log(z) + (math.log(tz_) - math.log(z)) * w_)
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), W - hw); cy = min(max(cy, hh), H - hh)
    return np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]]), z
def apply_cam(img, t, extra_scale=1.0):
    M, z = camM(t)
    M = M.copy()
    if extra_scale != 1.0:
        M[:, :2] *= extra_scale
        M[:, 2] = M[:, 2] * extra_scale + np.float32([W / 2, H / 2]) * (1 - extra_scale)
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT)
    if extra_scale != 1.0:
        msk = cv2.warpAffine(np.ones((H, W), np.float32), M, (W, H))
        out = out * msk[..., None] + BGM * (1 - msk[..., None])
    else:
        if z > 1.05:
            bl = cv2.GaussianBlur(out, (0, 0), 1.0); out = out + (out - bl) * min(.45, (z - 1) * .9)
    return out, M

# ---------------------------------------------------------------- thumbs
TH = cv2.imread('/home/user/Portfolio_Visual/assets/cases/thumbdrop/05-thumbs.png').astype(np.float32)
XS = [(496, 1044), (1085, 1632), (1672, 2219)]; YS = [(56, 363), (436, 744)]
PUB = [TH[ya + 2:yb - 2, xa + 2:xb - 2] for (ya, yb) in YS for (xa, xb) in XS]   # 0 = BYD (published)
F179 = src(179)
EDIT_THUMB = F179[CANVAS[1]:CANVAS[3], CANVAS[0]:CANVAS[2]].copy()
PUB = [cv2.resize(p, (EDIT_THUMB.shape[1], EDIT_THUMB.shape[0]), interpolation=cv2.INTER_AREA) for p in PUB]

def rrect(w, h, r):
    m = np.zeros((h * 4, w * 4), np.uint8)
    cv2.rectangle(m, (r * 4, 0), (w * 4 - r * 4, h * 4), 255, -1); cv2.rectangle(m, (0, r * 4), (w * 4, h * 4 - r * 4), 255, -1)
    for cx, cy in [(r, r), (w - r, r), (r, h - r), (w - r, h - r)]:
        cv2.circle(m, (cx * 4, cy * 4), r * 4, 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

def card3d(img, tex, cx, cy, w, rx=0., ry=0., rz=0., alpha=1., shadow=.5, sweep=None, radius=14):
    """draw tex as a card centred (cx,cy), width w, rotated (deg) with perspective."""
    h = w * tex.shape[0] / tex.shape[1]
    th, tw = tex.shape[:2]
    P = np.float32([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]])
    a, b, c = map(math.radians, (rx, ry, rz))
    Rx = np.float32([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.float32([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.float32([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    Q = P @ (Rz @ Ry @ Rx).T
    d = 2200.
    dst = np.float32([[cx + q[0] * d / (d + q[2]), cy + q[1] * d / (d + q[2])] for q in Q])
    srcp = np.float32([[0, 0], [tw, 0], [tw, th], [0, th]])
    Mp = cv2.getPerspectiveTransform(srcp, dst)
    mk = rrect(tw, th, max(2, int(radius * tw / max(w, 1))))
    tx = tex.copy()
    if sweep is not None:   # diagonal light sweep, u in [0,1]
        yy, xx = np.mgrid[0:th, 0:tw].astype(np.float32)
        pos = (xx / tw + yy / th * .5) - (sweep * 1.9 - .3)
        tx = tx + (np.exp(-(pos / .06) ** 2) * 120)[..., None]
    warped = cv2.warpPerspective(tx, Mp, (W, H), flags=cv2.INTER_LINEAR)
    m = cv2.warpPerspective(mk, Mp, (W, H), flags=cv2.INTER_LINEAR) * alpha
    if shadow > 0:
        sm_ = cv2.GaussianBlur(m, (0, 0), 28)
        sm_ = np.roll(sm_, 26, axis=0)
        img *= (1 - shadow * sm_[..., None])
    img[:] = img * (1 - m[..., None]) + warped.clip(0, 255) * m[..., None]

# feed layout
FEED_BG = np.array([18, 15, 15], np.float32)
COLS = [120 + i * (536 + 36) for i in range(3)]; TW, THh = 536, 301
ROW0 = 150; ROWH = THh + 110
def slot(col, row): return COLS[col] + TW / 2, ROW0 + row * ROWH + THh / 2
def meta(img, col, row, a, yoff=0):
    x = COLS[col]; y = int(ROW0 + row * ROWH + THh + 18 + yoff)
    ov = img.copy()
    cv2.circle(ov, (x + 18, y + 18), 18, (60, 60, 64), -1, cv2.LINE_AA)
    cv2.rectangle(ov, (x + 50, y + 6), (x + 50 + 380, y + 20), (58, 58, 62), -1, cv2.LINE_AA)
    cv2.rectangle(ov, (x + 50, y + 32), (x + 50 + 220, y + 44), (44, 44, 48), -1, cv2.LINE_AA)
    img[:] = img * (1 - a) + ov * a
def topbar(img, a):
    ov = img.copy()
    cv2.rectangle(ov, (0, 0), (W, 96), (22, 19, 19), -1)
    cv2.rectangle(ov, (720, 30), (1200, 66), (38, 34, 34), -1, cv2.LINE_AA)
    cv2.circle(ov, (1800, 48), 20, (60, 60, 64), -1, cv2.LINE_AA)
    cv2.rectangle(ov, (120, 38), (250, 58), (58, 58, 62), -1, cv2.LINE_AA)
    img[:] = img * (1 - a) + ov * a

# order the other thumbs land in (slot -> PUB index); hero BYD goes to (1,0)
LAND = [((0, 0), 1, 7.55), ((2, 0), 2, 7.65), ((0, 1), 3, 7.75), ((1, 1), 4, 7.85), ((2, 1), 5, 7.95)]
EXTRA = [((c, r), (c + r * 2 + 1) % 6) for r in (2, 3, 4) for c in range(3)]   # rows revealed by scrolling

# ---------------------------------------------------------------- v3: BYD coda (K0..K1)
from PIL import Image, ImageDraw, ImageFont
FD = '/root/.fonts/'
BLUE = np.array([254, 140, 28], np.float32)        # --brand-blue #1c8cfe (BGR)
OK = np.array([168, 211, 34], np.float32)          # --feedback-success #22d3a8 (BGR)
def text_img(txt, font, size, color, track=0):
    f = ImageFont.truetype(FD + font, size * 2)
    w = int(sum(f.getlength(c) + track * 2 for c in txt)) + 8; h = int(size * 2.6)
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); x = 0
    for c in txt:
        d.text((x, size * .2), c, font=f, fill=255); x += f.getlength(c) + track * 2
    a = cv2.resize(np.asarray(im, np.float32) / 255, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    return a, np.array(color, np.float32)
LBL = [  # (alpha, colour BGR, x, y top, start time)
    text_img('PUBLIEDITORIAL', 'Barlow-SemiBold.ttf', 22, (254, 178, 92), 2.2) + (1230, 318, 8.86),
    text_img('BYD Song Pro', 'Barlow-Bold.ttf', 76, (255, 255, 255)) + (1230, 352, 8.93),
    text_img('Flex DM-i', 'Barlow-Bold.ttf', 76, (255, 255, 255)) + (1230, 436, 9.00),
    text_img('No ar no Canaltech', 'Barlow-SemiBold.ttf', 32, (219, 205, 199)) + (1290, 590, 9.16),
]
CHK = (1252, 611)                                   # green check centre, left of the status line
_BG = {}
def coda(t):
    if 'bg' not in _BG: _BG['bg'] = feed(K0, hero=False)
    ein = sm(seg(t, K0, K0 + .4)); eout = sm(seg(t, K1 - .42, K1)); k = ein * (1 - eout)
    out = _BG['bg'].copy()
    if k > .01:
        out = cv2.GaussianBlur(out, (0, 0), .1 + 11 * k)
        out = out * (1 - .55 * k)
    # blue ambient light behind the lifted card
    if k > 0:
        g = np.zeros((H, W), np.float32); cv2.ellipse(g, (660, 560), (560, 330), 0, 0, 360, 1, -1)
        add_glow(out, cv2.resize(cv2.resize(g, (W // 8, H // 8)), (W, H)), BLUE, .16 * k, 90)
    # the BYD thumb leaves its slot and comes forward
    hx, hy = slot(1, 0)
    p = out_back(seg(t, K0, K0 + .55), 1.2) * (1 - sm(seg(t, K1 - .45, K1)))
    cx = hx + (660 - hx) * p; cy = hy + (540 - hy) * p; w = TW + (1040 - TW) * p
    tilt = math.sin(math.pi * seg(t, K0, K0 + .7)) - math.sin(math.pi * seg(t, K1 - .45, K1)) * .6
    card3d(out, PUB[0], cx, cy, w, rx=6 * tilt, ry=-9 * tilt, alpha=1, shadow=.15 + .55 * min(1, p),
           radius=12 + int(6 * p), sweep=seg(t, K0 + .3, K0 + .95))
    # label: lines rise in, staggered; out together with a drift
    lo = sm(seg(t, K1 - .5, K1 - .25))
    for a, col, x, y, t0 in LBL:
        u = sm(seg(t, t0, t0 + .32)) * (1 - lo)
        if u <= 0: continue
        dy = int(round(22 * (1 - sm(seg(t, t0, t0 + .32))) - 14 * lo))
        h_, w_ = a.shape; ys, xs = y + dy, x
        reg = out[ys:ys + h_, xs:xs + w_]; aa = (a * u)[..., None]
        out[ys:ys + h_, xs:xs + w_] = reg * (1 - aa) + col * aa
    # green check: the ring draws on, then the tick, with a soft pulse
    cu = seg(t, 9.10, 9.42) * (1 - lo); tu = seg(t, 9.30, 9.52) * (1 - lo)
    if cu > 0:
        m = np.zeros((H * 2, W * 2), np.uint8)
        cv2.ellipse(m, (CHK[0] * 2, CHK[1] * 2), (34, 34), -90, 0, 360 * sm(cu), 255, 5, cv2.LINE_AA)
        if tu > 0:
            P = [(-9, 0), (-3, 7), (10, -8)]; L1 = math.dist(P[0], P[1]); L2 = math.dist(P[1], P[2]); d = sm(tu) * (L1 + L2)
            a0 = P[0]; a1 = P[1] if d >= L1 else (P[0][0] + (P[1][0] - P[0][0]) * d / L1, P[0][1] + (P[1][1] - P[0][1]) * d / L1)
            cv2.line(m, (int((CHK[0] + a0[0]) * 2), int((CHK[1] + a0[1]) * 2)), (int((CHK[0] + a1[0]) * 2), int((CHK[1] + a1[1]) * 2)), 255, 6, cv2.LINE_AA)
            if d > L1:
                r = (d - L1) / L2; a2 = (P[1][0] + (P[2][0] - P[1][0]) * r, P[1][1] + (P[2][1] - P[1][1]) * r)
                cv2.line(m, (int((CHK[0] + P[1][0]) * 2), int((CHK[1] + P[1][1]) * 2)), (int((CHK[0] + a2[0]) * 2), int((CHK[1] + a2[1]) * 2)), 255, 6, cv2.LINE_AA)
        mm = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        pulse = math.sin(math.pi * seg(t, 9.42, 9.9))
        add_glow(out, mm, OK, .9 + 1.4 * pulse, 10)
        out[:] = out * (1 - mm[..., None]) + OK * mm[..., None]
    return out

def render_base(t, tcam=None):
    # ---------------- A: editor + camera + AI fx
    if t < 6.0:
        f = src(round(t * 30))
        greenify(f, round(t * 30), t)
        fx(f, t)
        out, _ = apply_cam(f, t if tcam is None else tcam)
        return out
    # editor frozen on the finished thumb, with fx tail
    f = F179.copy(); fx(f, t)
    M0, _ = camM(6.0)
    sx0 = M0[0, 0] * CANVAS[0] + M0[0, 2]; sx1 = M0[0, 0] * CANVAS[2] + M0[0, 2]
    sy0 = M0[1, 1] * CANVAS[1] + M0[1, 2]; sy1 = M0[1, 1] * CANVAS[3] + M0[1, 2]
    if t < 7.3:
        # ---------------- B: lift off
        u = seg(t, 6.0, 7.3)
        ed = f.copy(); ed[CANVAS[1]:CANVAS[3], CANVAS[0]:CANVAS[2]] = ed[CANVAS[1]:CANVAS[3], CANVAS[0]:CANVAS[2]] * .25 + 10
        recede = 1 - .12 * sm(seg(t, 6.0, 6.9))
        out, _ = apply_cam(ed, 6.0, recede) if True else None
        blur = 14 * sm(seg(t, 6.1, 6.9))
        if blur > .5: out = cv2.GaussianBlur(out, (0, 0), blur)
        dk = sm(seg(t, 6.6, 7.3))
        out = out * (1 - dk) + FEED_BG * dk
        out = out * (1 - .25 * sm(seg(t, 6.1, 6.7)) * (1 - dk))
        # card path: from its place in the editor to centre stage, tilting in 3D
        p = out_back(seg(t, 6.05, 6.75), 1.1)
        cx = (sx0 + sx1) / 2 + (960 - (sx0 + sx1) / 2) * p
        cy = (sy0 + sy1) / 2 + (520 - (sy0 + sy1) / 2) * p
        w = (sx1 - sx0) + (1080 - (sx1 - sx0)) * p
        tilt = math.sin(math.pi * seg(t, 6.05, 6.9))
        rx, ry = 14 * tilt, -18 * tilt
        # then it shrinks into its feed slot (1,0)
        q = sm(seg(t, 6.95, 7.3))
        hx, hy = slot(1, 0)
        cx = cx + (hx - cx) * q; cy = cy + (hy - cy) * q; w = w + (TW - w) * q
        tex = EDIT_THUMB * (1 - q) + PUB[0] * q
        card3d(out, tex, cx, cy, w, rx * (1 - q), ry * (1 - q), 0, 1, .55, sweep=seg(t, 6.35, 6.95))
        return out
    # ---------------- C: feed (+ BYD coda)
    if t < 11.4:
        if K0 <= t < K1: return coda(t)
        return feed(t if t < K0 else t - (K1 - K0))
    # ---------------- D: an AI light blade sweeps the feed away and reveals the empty editor (= frame 0)
    return blade_out(t - (K1 - K0))

def feed(t, hero=True):
        out = np.empty((H, W, 3), np.float32); out[:] = FEED_BG
        scroll = 0.0
        sc = seg(t, 8.55, 9.6)
        scroll = -(ROWH * 1.6) * (sc - math.sin(2 * math.pi * sc) / (2 * math.pi)) if sc > 0 else 0
        topbar(out, sm(seg(t, 7.3, 7.6)))
        # extra rows (only visible when scrolling)
        ea = sm(seg(t, 8.15, 8.55))
        for (c, r), k in EXTRA:
            x, y = slot(c, r); y += scroll
            if ea > 0 and -THh < y < H + THh:
                card3d(out, PUB[k], x, y, TW, alpha=ea, shadow=0, radius=12); meta(out, c, r, ea, scroll)
        for (c, r), k, t0 in LAND:
            a = seg(t, t0, t0 + .45)
            if a <= 0: continue
            e = out_back(a, 1.6)
            x, y = slot(c, r); y += scroll
            card3d(out, PUB[k], x, y + 90 * (1 - e), TW * (.82 + .18 * e), rx=-25 * (1 - e), alpha=min(1, a * 3), shadow=0, radius=12)
            meta(out, c, r, sm(seg(t, t0 + .2, t0 + .6)), scroll)
        # hero
        x, y = slot(1, 0); y += scroll
        if not hero:
            return out
        pulse = 1 + .035 * math.sin(math.pi * seg(t, 7.3, 7.75))
        card3d(out, PUB[0], x, y, TW * pulse, alpha=1, shadow=0, radius=12, sweep=seg(t, 7.9, 8.5))
        meta(out, 1, 0, sm(seg(t, 7.35, 7.7)), scroll)
        # thin progress bar under the hero ("now playing")
        pg = sm(seg(t, 7.7, 9.2))
        if pg > 0:
            yb = int(y + THh / 2 - 6)
            cv2.rectangle(out, (int(x - TW / 2 + 10), yb), (int(x - TW / 2 + 10 + (TW - 20) * pg), yb + 4), (60, 70, 240), -1)
        topbar(out, 1.0) if t > 7.6 else None
        return out

def blade_out(t):
    feed_ = feed(9.899)
    ed = src(0)
    u = sm(seg(t, 9.9, 10.55))
    bx = W + 220 - (W + 440) * u
    xx = np.arange(W, dtype=np.float32)
    m = np.clip((xx - bx) / 70 + .5, 0, 1)[None, :, None]          # right of blade = editor
    out = feed_ * (1 - m) + ed * m
    if 0 < u < 1:
        band = np.zeros((H, W), np.float32)
        cv2.rectangle(band, (int(bx) - 2, 0), (int(bx) + 2, H), 1, -1)
        add_glow(out, band, VIOL, 2.2, 34)
        add_glow(out, band, CYAN, 2.6, 9)
        out[:, max(0, int(bx) - 2):max(0, int(bx) + 2)] = 255
    return out

# ---------------------------------------------------------------- v3: the real "IA processando" state (Figma 1:797)
# The filter is not instant: the product shows its progress card (Figma "Cartão de progresso" 1:804, exported 4x
# with the bar fill hidden; we animate the fill). The editor holds on frame HS for L seconds while it runs.
HS, L = 59 / 30, 1.2
CARD = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'thumbdrop', 'cartao_progresso_4x.png'), -1).astype(np.float32)
CARD_C = (826.0, 577.0); CARD_W = 440 * 848 / 1024          # base-video px (editor canvas 1024 Figma px = 848 px)
TILE_P = (1326, 500, 1420, 572)                            # the selected "Dramático" tile in the panel
def tcam_of(t):                                             # camera clock: eases to a near stop across the hold
    return t - L * sm(seg(t, 1.6, 3.85))
def card_on(out, t):
    """progress card, drawn in screen space (crisp text) at its place on the canvas."""
    a_in = seg(t, HS + .06, HS + .40); a_out = seg(t, HS + L - .16, HS + L + .14)
    if a_in <= 0 or a_out >= 1: return
    M, z = camM(tcam_of(t))
    lift = out_back(a_in, 1.5) * (1 - sm(a_out))
    cx = M[0, 0] * CARD_C[0] + M[0, 2]; cy = M[1, 1] * CARD_C[1] + M[1, 2] + 26 * (1 - out_back(a_in, 1.5)) - 18 * sm(a_out)
    w = int(round(CARD_W * z * (1.10 + .08 * lift))); h = int(round(w * CARD.shape[0] / CARD.shape[1]))
    tex = CARD.copy()
    # progress: fast start, slow finish, full right before the slider reveal
    u = seg(t, HS + .25, HS + L - .12); pg = 1 - (1 - u) ** 2.4
    if pg > 0:
        x0_, x1_ = 128, 128 + int(1504 * pg)
        bar = np.zeros(tex.shape[:2], np.float32)
        cv2.rectangle(bar, (x0_ + 12, 400), (max(x0_ + 12, x1_ - 12), 424), 1, -1)
        cv2.circle(bar, (x0_ + 12, 412), 12, 1, -1, cv2.LINE_AA); cv2.circle(bar, (max(x0_ + 12, x1_ - 12), 412), 12, 1, -1, cv2.LINE_AA)
        head = np.zeros_like(bar); cv2.circle(head, (max(x0_ + 12, x1_ - 12), 412), 10, 1, -1)
        hg = cv2.GaussianBlur(head, (0, 0), 26)
        tex[..., :3] = tex[..., :3] * (1 - bar[..., None]) + BLUE * bar[..., None] + (hg / max(hg.max(), 1e-6))[..., None] * np.array([255, 220, 160], np.float32) * .55 * (1 - u)
    ti = cv2.resize(tex, (w, h), interpolation=cv2.INTER_AREA)
    al = (ti[..., 3:] / 255) * min(1, a_in * 2.5) * (1 - sm(a_out))
    x0_, y0_ = int(round(cx - w / 2)), int(round(cy - h / 2))
    # shadow that grows with the lift + a soft blue halo from its stroke
    sh = np.zeros((H, W), np.float32); cv2.rectangle(sh, (x0_ + 10, y0_ + 18), (x0_ + w - 10, y0_ + h + 18), 1, -1)
    out *= (1 - (.30 + .25 * lift) * min(1, a_in * 2.5) * (1 - sm(a_out)) * cv2.GaussianBlur(sh, (0, 0), 26 + 16 * lift))[..., None]
    rim = np.zeros((H, W), np.float32); cv2.rectangle(rim, (x0_, y0_), (x0_ + w, y0_ + h), 1, 3)
    add_glow(out, rim, BLUE, .55 * min(1, a_in * 2.5) * (1 - sm(a_out)), 16)
    ys, xs = slice(max(0, y0_), min(H, y0_ + h)), slice(max(0, x0_), min(W, x0_ + w))
    sub = ti[ys.start - y0_:ys.stop - y0_, xs.start - x0_:xs.stop - x0_]; aa = al[ys.start - y0_:ys.stop - y0_, xs.start - x0_:xs.stop - x0_]
    out[ys, xs] = out[ys, xs] * (1 - aa) + sub[..., :3] * aa
def shimmer(f, t):
    """while the AI works: a slow soft light passing diagonally over the canvas (base coords)."""
    k = sm(seg(t, HS + .15, HS + .45)) * (1 - sm(seg(t, HS + L - .3, HS + L)))
    if k <= 0: return
    x0, y0, x1, y1 = CANVAS
    yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
    pos = (xx + yy * .55) / (x1 - x0 + (y1 - y0) * .55) - (seg(t, HS + .1, HS + L) * 1.5 - .25)
    b = np.exp(-(pos / .12) ** 2)[..., None]
    f[y0:y1, x0:x1] += b * (CYAN * .35 + VIOL * .2)[None, None, :] * .35 * k
def render(t):
    RING['tile'] = 1.0
    CAM_OVR[0] = sm(seg(t, HS - .3, HS + .45)) * (1 - sm(seg(t, HS + L - .1, HS + L + .6)))
    if t < HS:
        return render_base(t, tcam_of(t))
    if t < HS + L:                                          # hold: the AI is working
        f = src(59); greenify(f, 59, HS); RING['tile'] = 0.0
        fx(f, HS, tr=t, ts=t)
        a = sm(seg(t, HS, HS + .2)) * (1 - sm(seg(t, HS + L - .2, HS + L)))
        grad_ring(f, *TILE_P, 10, t, a, 3)                 # the AI control that was chosen keeps its ring
        shimmer(f, t)
        out, _ = apply_cam(f, tcam_of(t))
        card_on(out, t)
        return out
    tb = t - L
    SPARKS[:] = [s_ for s_ in SPARKS if s_[0] >= HS - 1e-6]     # sparks from before the hold stay gone
    if tb < 2.4: RING['tile'] = sm(seg(t, HS + L, HS + L + .25))
    if tb < 6.0:
        f = src(round(tb * 30)); greenify(f, round(tb * 30), tb); fx(f, tb)
        out, _ = apply_cam(f, tcam_of(t))
        card_on(out, t)
        return out
    return render_base(tb)

if __name__ == '__main__':
    at = os.environ.get('AT')
    if at:
        for tt in at.split(','):
            SPARKS.clear()
            # warm up sparks history for that time
            for i in range(int(float(tt) * 30)):
                if i / 30 < 6.0 + L: render(i / 30)
            cv2.imwrite('at_%s.png' % tt, render(float(tt)).clip(0, 255).astype(np.uint8))
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H),
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                          '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    N = int(T * FPS)
    for i in range(N):
        p.stdin.write(render(i / FPS).clip(0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(OUT, N)
