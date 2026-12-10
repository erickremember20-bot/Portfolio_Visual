"""ThumbDrop case, "4 estados" v2 (Dec 2026): "Uma thumb, quatro camadas". 16 s seamless loop, 1920x1080.

Different language from the Home cover (which is a camera inside the editor UI): here the BYD thumb is taken
out of the editor and explained as a stack of real layers, with the product's own Trilha (4 stops) beside it.
  0.0  empty canvas: the dropzone's blue dashed line; Trilha at Passo 1
  0.8  the real upload (Rime on green screen) drops in
  1.6  the stack opens in 3D; the green screen is its own layer
  2.5  Remover fundo: a light scan crosses the green layer, which breaks into dots and drifts away -> the cut-out
  3.9  Filtro de IA: the Dramatico output (real Gemini image) descends as a layer and lands on the photo
  6.3  Texto: the title's shadow, then BYD / SONG PRO / FLEX DM-I fly in; the alignment guide snaps
  8.6  Moldura: the Canaltech frame drops on top; its blue line draws itself from the logo
 10.6  the stack closes back into one image = the real final thumb (Figma 2015:1125)
 11.8  delivered: the thumb lands in a delivery card (generic UI in the product's tokens)
 14.4  the card empties back into the dashed dropzone (= frame 0)
Layers: camadas_extrair.py. Trilha: the real panel of each Figma step (1:332, 1:363, 1:412, 1:457, 1:915), 3x.
usage: python3 quatro_estados_v2.py OUT.mp4      (AT=t1,t2 writes stills at_<t>.png; LANGV=en for the English card)
The Trilha stays in Portuguese in both versions: it is the product's real UI.
"""
import cv2, numpy as np, math, os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'camadas')
W, H, FPS, T = 1920, 1080, 30, 16.0

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def sm(u): u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10)
def seg(t, a, b): return clamp((t - a) / (b - a))
def lerp(a, b, u): return a + (b - a) * u
def out_back(u, s=1.5):
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1

# ---------------------------------------------------------------- tokens (ThumbDrop CSS / Figma variables), BGR
INK = np.float32([20, 13, 11]); CARD = np.float32([34, 26, 23]); LINE = np.float32([54, 40, 37])
BLUE = np.float32([254, 140, 28]); OK = np.float32([168, 211, 34]); MUTE = np.float32([151, 132, 124])
BODY = np.float32([219, 205, 199]); WHITE = np.float32([255, 255, 255])
CYAN = np.float32([255, 205, 60]); VIOL = np.float32([245, 90, 160]); GUIDE = np.float32([170, 60, 255])

# ---------------------------------------------------------------- layer textures (RGBA float, 1280x720)
TW_, TH_ = 1280, 720
def tex(f, alpha=True):
    im = cv2.imread(os.path.join(D, f), -1).astype(np.float32)
    if im.shape[2] == 3: im = np.dstack([im, np.full(im.shape[:2], 255, np.float32)])
    return cv2.resize(im, (TW_, TH_), interpolation=cv2.INTER_AREA)
L_G = tex('L_fundo_verde_reg.png'); L_R = tex('L_recorte.png'); L_F = tex('L_filtro.png')
L_V = tex('L_verde.png'); L_SH = tex('L_texto_sombra.png'); L_T = [tex('L_texto_%d.png' % k) for k in (1, 2, 3)]
L_M = tex('L_moldura.png'); L_FIN = tex('4_moldura.png')
L_F[..., 3] = 255

# frame line path parameter (texture px): along the top line from the logo, then down the right side
_fa = L_M[..., 3] > 10
_ys, _xs = np.where(_fa)
CORNER_X = _xs[_ys < 120].max() if (_ys < 120).any() else TW_ - 60
yy_, xx_ = np.mgrid[0:TH_, 0:TW_].astype(np.float32)
LOGO = (xx_ < 125) & (yy_ < 125)
PATH = np.where(xx_ < CORNER_X - 40, xx_, (CORNER_X - 40) + (yy_ - 40) + (xx_ - (CORNER_X - 40)))
PATH[LOGO] = -1
PLEN = float(PATH[_fa & ~LOGO].max())

# title guide: the left edge of the title block (texture px)
_ta = sum(l[..., 3] for l in L_T) > 40
GUIDE_X = float(np.where(_ta.any(0))[0].min())
T_Y0, T_Y1 = [float(v) for v in np.where(_ta.any(1))[0][[0, -1]]]

# ---------------------------------------------------------------- trilha (real panel exports, 3x)
def trilha(i):
    im = cv2.imread(os.path.join(D, 'trilha_%d.png' % i)).astype(np.float32)[0:830, 0:960]
    return cv2.resize(im, (int(960 * .55), int(830 * .55)), interpolation=cv2.INTER_AREA)
TR = [trilha(i) for i in range(1, 6)]
TRW, TRH = TR[0].shape[1], TR[0].shape[0]
TR_X, TR_Y = 96, (H - TRH) // 2

def rrect_mask(w, h, r):
    m = np.zeros((h * 4, w * 4), np.uint8)
    cv2.rectangle(m, (r * 4, 0), (w * 4 - r * 4, h * 4), 255, -1); cv2.rectangle(m, (0, r * 4), (w * 4, h * 4 - r * 4), 255, -1)
    for cx, cy in [(r, r), (w - r, r), (r, h - r), (w - r, h - r)]:
        cv2.circle(m, (cx * 4, cy * 4), r * 4, 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
TR_MASK = rrect_mask(TRW, TRH, 22)

# ---------------------------------------------------------------- background (ink + ambient light), grain
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
BG = np.zeros((H, W, 3), np.float32); BG[:] = INK
for (cx, cy, rx, ry, col, k) in [(1250, 420, 900, 520, BLUE, .10), (420, 820, 700, 420, VIOL, .07), (1500, 900, 600, 300, CYAN, .04)]:
    BG += (np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)) * k)[..., None] * col
BG *= (1 - .35 * (((xx - 960) / 1100) ** 2 + ((yy - 540) / 700) ** 2)).clip(.55, 1)[..., None]
GRAIN = [np.random.default_rng(i).normal(0, 3.2, (H, W)).astype(np.float32)[..., None] for i in range(8)]

# ---------------------------------------------------------------- 3D plane projection
STACK_C = (1262, 540)
SCALE = 1100 / 1920                                  # frontal on-screen width 1100
ROLL = [0.0]
def project(pts, yaw, pitch, cx, cy, dist=3000.):
    a, b = math.radians(yaw), math.radians(pitch)
    c = math.radians(ROLL[0])
    Rz = np.float32([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    pts = pts @ Rz.T
    Ry = np.float32([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    Rx = np.float32([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    q = pts @ (Rx @ Ry).T
    return np.float32([[cx + p[0] * dist / (dist + p[2]), cy + p[1] * dist / (dist + p[2])] for p in q])

FOCUS = [  # (time, dx, dy, zoom) — the camera follows the action on the stack
    (0.0, 0, 0, 1.00), (2.4, 0, 0, 1.00), (3.7, 10, 0, 1.00), (4.0, 0, 0, .97), (5.3, 0, 0, .97),
    (6.2, 0, 0, 1.0), (6.7, 10, -20, 1.04), (8.2, 10, -20, 1.04), (8.7, -20, 15, 1.0), (10.2, -20, 15, 1.0),
    (10.8, 0, 0, 1.0), (16.0, 0, 0, 1.0)]
def focus(t):
    for a_, b_ in zip(FOCUS, FOCUS[1:]):
        if a_[0] <= t <= b_[0]:
            u = sm((t - a_[0]) / (b_[0] - a_[0]))
            return lerp(a_[1], b_[1], u), lerp(a_[2], b_[2], u), math.exp(lerp(math.log(a_[3]), math.log(b_[3]), u))
    return 0, 0, 1
AREA = (720, 100, 1790, 990)                          # where the stack may live (right of the Trilha)
class Cam:
    def __init__(s, t):
        e = sm(seg(t, 1.55, 2.45)) * (1 - sm(seg(t, 10.55, 11.55)))
        drift = math.sin(2 * math.pi * (t - 1.5) / 9.0) * e
        P = [float(v) for v in os.environ.get('CAMP', '-30,34,-10,-270').split(',')]
        s.yaw = P[0] * e + 2.5 * drift; s.pitch = P[1] * e - 1.5 * drift; s.roll = P[2] * e
        s.gap = P[3] * e
        s.e = e
        dx, dy, fz = focus(t)
        # fit the whole stack (photo .. top layer) into AREA, then centre it there
        s.cx = s.cy = 0.0; s.zoom = 1.0
        def bbox():
            ROLL[0] = s.roll
            pts = np.concatenate([quad(s, 0), quad(s, 2.4)])
            return pts.min(0), pts.max(0)
        lo, hi = bbox()
        fit = min(1.0, (AREA[2] - AREA[0]) / (hi[0] - lo[0]), (AREA[3] - AREA[1]) / (hi[1] - lo[1]))
        s.zoom = fit * (1 + (fz - 1) * e)
        lo, hi = bbox()
        s.cx = (AREA[0] + AREA[2]) / 2 - (lo[0] + hi[0]) / 2 + dx * e
        s.cy = (AREA[1] + AREA[3]) / 2 - (lo[1] + hi[1]) / 2 + dy * e
        ROLL[0] = s.roll

def quad(cam, level, lift=(0, 0, 0), scale=1.0):
    """screen quad of a layer at stack level (0 = photo)."""
    w = 1920 * SCALE * cam.zoom * scale / 2; h = 1080 * SCALE * cam.zoom * scale / 2
    z = (1.2 - level) * cam.gap * cam.zoom + lift[2]
    P = np.float32([[-w + lift[0], -h + lift[1], z], [w + lift[0], -h + lift[1], z], [w + lift[0], h + lift[1], z], [-w + lift[0], h + lift[1], z]])
    return project(P, cam.yaw, cam.pitch, cam.cx, cam.cy)

SRC = np.float32([[0, 0], [TW_, 0], [TW_, TH_], [0, TH_]])
def draw_layer(out, tx, q, alpha=1.0, shadow=0.0):
    M = cv2.getPerspectiveTransform(SRC, q)
    wp = cv2.warpPerspective(tx, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = wp[..., 3:] / 255 * alpha
    if shadow > 0:
        s = cv2.GaussianBlur(a[..., 0], (0, 0), 22)
        s = np.roll(s, 24, axis=0)
        out *= (1 - shadow * s)[..., None]
    out[:] = out * (1 - a) + wp[..., :3] * a
    return M

def dashed_quad(out, q, color, alpha, dash=16, gap=11, width=2, progress=1.0):
    """the product's dropzone motif: blue dashed outline along a quad, drawn on to `progress`."""
    if alpha <= 0: return
    m = np.zeros((H * 2, W * 2), np.uint8)
    pts = [q[i] for i in range(4)] + [q[0]]
    total = sum(math.dist(pts[i], pts[i + 1]) for i in range(4)); lim = total * progress; run = 0.0
    for i in range(4):
        a, b = pts[i], pts[i + 1]; L = math.dist(a, b)
        k = 0
        while k * (dash + gap) < L:
            s0 = k * (dash + gap); s1 = min(L, s0 + dash)
            if run + s0 >= lim: break
            s1 = min(s1, lim - run)
            p0 = (a[0] + (b[0] - a[0]) * s0 / L, a[1] + (b[1] - a[1]) * s0 / L); p1 = (a[0] + (b[0] - a[0]) * s1 / L, a[1] + (b[1] - a[1]) * s1 / L)
            cv2.line(m, (int(p0[0] * 2), int(p0[1] * 2)), (int(p1[0] * 2), int(p1[1] * 2)), 255, width * 2, cv2.LINE_AA)
            k += 1
        run += L
    mm = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255 * alpha
    out[:] = out * (1 - mm) + color * mm

def glow(out, mask, color, k, sigma):
    out += cv2.GaussianBlur(mask, (0, 0), sigma)[..., None] * color * k

def star(m, x, y, r, a=1.0):
    p = [(x + (r if k % 2 == 0 else r * .28) * math.cos(k * math.pi / 4 - math.pi / 2),
          y + (r if k % 2 == 0 else r * .28) * math.sin(k * math.pi / 4 - math.pi / 2)) for k in range(8)]
    cv2.fillPoly(m, [np.int32(np.array(p) * 4)], a, cv2.LINE_AA, shift=2)

# ---------------------------------------------------------------- green dots (Remover fundo)
_rng = np.random.default_rng(4)
_gy, _gx = np.where(L_V[::12, ::12, 3] > 200)
DOTS = np.stack([_gx * 12 + 6, _gy * 12 + 6], 1).astype(np.float32)
DOTS_C = L_V[DOTS[:, 1].astype(int), DOTS[:, 0].astype(int), :3]
DOTS_V = _rng.normal(0, 1, (len(DOTS), 3)).astype(np.float32) * np.float32([90, 60, 160]) + np.float32([40, -160, -260])
SCAN0, SCAN1 = 2.55, 3.55                            # Remover fundo scan, left -> right across the green layer
def scan_x(t): return sm(seg(t, SCAN0, SCAN1)) * (TW_ + 120) - 60

# ---------------------------------------------------------------- delivery card (generic UI, product tokens)
FD = '/root/.fonts/'
def text_layer(img, xy, txt, font, size, color, track=0.0):
    f = ImageFont.truetype(FD + font, size); x, y = xy
    d = ImageDraw.Draw(img)
    for ch in txt:
        d.text((x, y), ch, font=f, fill=tuple(int(c) for c in color[::-1]) + (255,)); x += f.getlength(ch) + track
    return x
CW, CH = 1400, 560
TH_IN = (64, 66, 760, 428)                            # thumb slot inside the card (x, y, w, h)
def build_card():
    im = Image.new('RGBA', (CW * 2, CH * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, CW * 2 - 1, CH * 2 - 1), 44, fill=tuple(int(c) for c in CARD[::-1]) + (255,), outline=tuple(int(c) for c in LINE[::-1]) + (255,), width=3)
    x0 = (TH_IN[0] + TH_IN[2] + 64) * 2; y = 92 * 2
    EN = os.environ.get('LANGV') == 'en'
    text_layer(im, (x0, y), ('SPONSORED CONTENT  ·  CANALTECH' if EN else 'PUBLIEDITORIAL  ·  CANALTECH'), 'Barlow-SemiBold.ttf', 22 * 2, BLUE, 2.2 * 2)
    text_layer(im, (x0, y + 44 * 2), 'BYD | Song Pro Flex DM-i', 'Barlow-Bold.ttf', 44 * 2, WHITE)
    rows = (['Image', 'AI filter  ·  Dramático', 'Text', 'Frame and export'] if EN else
            ['Imagem', 'Filtro de IA  ·  Dramático', 'Texto', 'Moldura e export'])
    for i, r in enumerate(rows):
        yy_r = y + (132 + i * 50) * 2
        text_layer(im, (x0 + 46 * 2, yy_r), r, 'Barlow-SemiBold.ttf', 26 * 2, BODY)
    d.line((x0, y + 352 * 2, CW * 2 - 64 * 2, y + 352 * 2), fill=tuple(int(c) for c in LINE[::-1]) + (255,), width=3)
    text_layer(im, (x0 + 46 * 2, y + 376 * 2), ('Thumb delivered  ·  PNG 1920 × 1080' if EN else 'Thumb entregue  ·  PNG 1920 × 1080'), 'Barlow-SemiBold.ttf', 26 * 2, WHITE)
    a = cv2.resize(np.asarray(im, np.float32), (CW, CH), interpolation=cv2.INTER_AREA)
    a[..., :3] = a[..., :3][..., ::-1]
    return a, x0 // 2, y // 2
CARD_IM, CARD_X0, CARD_Y0 = build_card()
CHECKS = [(CARD_X0 + 16, CARD_Y0 + 132 + i * 50 + 17) for i in range(4)] + [(CARD_X0 + 16, CARD_Y0 + 376 + 17)]
CARD_POS = ((W - CW) // 2, (H - CH) // 2)

def check_icon(out, cx, cy, r, u, color, k=1.0):
    if u <= 0: return
    m = np.zeros((H * 2, W * 2), np.uint8)
    cv2.ellipse(m, (int(cx * 2), int(cy * 2)), (int(r * 2), int(r * 2)), -90, 0, 360 * sm(min(1, u * 1.6)), 255, 4, cv2.LINE_AA)
    tu = seg(u, .45, 1.0)
    if tu > 0:
        P = [(-r * .42, 0), (-r * .12, r * .32), (r * .46, -r * .34)]
        L1 = math.dist(P[0], P[1]); L2 = math.dist(P[1], P[2]); dd = sm(tu) * (L1 + L2)
        e1 = P[1] if dd >= L1 else (P[0][0] + (P[1][0] - P[0][0]) * dd / L1, P[0][1] + (P[1][1] - P[0][1]) * dd / L1)
        cv2.line(m, (int((cx + P[0][0]) * 2), int((cy + P[0][1]) * 2)), (int((cx + e1[0]) * 2), int((cy + e1[1]) * 2)), 255, 5, cv2.LINE_AA)
        if dd > L1:
            rr = (dd - L1) / L2; e2 = (P[1][0] + (P[2][0] - P[1][0]) * rr, P[1][1] + (P[2][1] - P[1][1]) * rr)
            cv2.line(m, (int((cx + P[1][0]) * 2), int((cy + P[1][1]) * 2)), (int((cx + e2[0]) * 2), int((cy + e2[1]) * 2)), 255, 5, cv2.LINE_AA)
    mm = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * k
    glow(out, mm, color, .7, 8)
    out[:] = out * (1 - mm[..., None]) + color * mm[..., None]

# ---------------------------------------------------------------- frame
TR_TIMES = [(0, 0.0), (1, 3.6), (2, 6.2), (3, 8.55), (4, 10.95), (0, 14.4)]   # trilha state, time it becomes current
def trilha_on(out, t, alpha):
    if alpha <= 0: return
    cur = TR[0]
    for (i, t0), (j, t1) in zip(TR_TIMES, TR_TIMES[1:]):
        if t0 <= t < t1 or (t >= t1 and (j, t1) == TR_TIMES[-1]):
            pass
    # crossfade between consecutive states over .35 s
    img = TR[0]
    for k in range(1, len(TR_TIMES)):
        i, t0 = TR_TIMES[k]
        u = sm(seg(t, t0, t0 + .35))
        if u > 0: img = img * (1 - u) + TR[i] * u
    x, y = TR_X, TR_Y
    sh = np.zeros((H, W), np.float32); sh[y + 18:y + TRH + 18, x + 8:x + TRW - 8] = 1
    out *= (1 - .45 * alpha * cv2.GaussianBlur(sh, (0, 0), 30))[..., None]
    a = (TR_MASK * alpha)[..., None]
    out[y:y + TRH, x:x + TRW] = out[y:y + TRH, x:x + TRW] * (1 - a) + img * a
    rim = np.zeros((H, W), np.float32); cv2.rectangle(rim, (x, y), (x + TRW, y + TRH), 1, 1)
    out[:] = out * (1 - (rim * .5 * alpha)[..., None]) + LINE * (rim * .5 * alpha)[..., None]

def dropzone(out, cam, progress, alpha=1.0):
    q0 = quad(cam, 0)
    Mq = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), q0)
    fa = cv2.warpPerspective(np.ones((H, W), np.float32), Mq, (W, H))[..., None] * .9 * alpha
    out[:] = out * (1 - fa) + np.float32([28, 21, 18]) * fa
    dashed_quad(out, q0, BLUE, alpha, progress=progress)

def render(t):
    t = t % T
    out = BG.copy()
    cam = Cam(t)
    tr_a = 1 - sm(seg(t, 11.7, 12.2)) * (1 - sm(seg(t, 14.6, 15.2)))
    trilha_on(out, t, tr_a)
    if t < 0.78 or t >= 15.0:                        # the empty canvas: frame 0 == the loop's last frame
        dropzone(out, cam, 1.0 if t < 0.78 else sm(seg(t, 15.0, 15.6)))
        if 15.0 <= t < 15.6:
            fin = L_FIN.copy(); fin[..., 3] *= 1 - sm(seg(t, 15.0, 15.45))
            draw_layer(out, fin, quad(cam, 0), 1.0, 0)
    elif t < 11.75:
        if t < 1.45: dropzone(out, cam, 1.0, 1 - sm(seg(t, 0.95, 1.45)))
        render_stack(out, t, cam)
    elif t < 14.35:
        render_card(out, t, seg(t, 11.75, 12.65), cam)
    else:
        render_card(out, t, 1.0, cam, seg(t, 14.35, 15.0))
    out += GRAIN[int(round(t * FPS)) % 8]
    return out

def render_stack(out, t, cam):
    """the layer stack, from the upload (0.8 s) to the flattened final (11.75 s)."""
    # photo plane: drops in at 0.8
    drop = seg(t, 0.78, 1.45)
    if drop <= 0: return
    sc = 1.06 - .06 * out_back(drop, 1.2)
    q0 = quad(cam, 0, scale=sc)
    a0 = min(1, drop * 2.2)
    # photo texture: green composite -> cut-out (under the green layer once it lifts) -> filtered (blade)
    base = L_G if t < 1.7 else L_R
    fx_land = 5.15
    if t >= fx_land:
        bx = sm(seg(t, fx_land, fx_land + .9)) * (TW_ + 160) - 80
        k = np.clip((xx_ - bx) / 60 + .5, 0, 1)[..., None]          # left of the blade = filtered
        base = L_F * (1 - k) + L_R * k if t < fx_land + .9 else L_F
    if t >= 11.3:                                                    # stack closed: settle on the exact final image
        u = sm(seg(t, 11.3, 11.7)); base = base * (1 - u) + L_FIN * u
    shadow0 = .35 + .25 * cam.e
    draw_layer(out, base, q0, a0, shadow0)
    # plane rim: a thin light edge on the photo plane in 3D
    if cam.e > .05:
        rim = np.zeros((H, W), np.float32); cv2.polylines(rim, [np.int32(q0)], True, 1, 1, cv2.LINE_AA)
        out += rim[..., None] * WHITE * .35 * cam.e
    # blade on the filter landing
    if fx_land <= t < fx_land + .95:
        bx = sm(seg(t, fx_land, fx_land + .9)) * (TW_ + 160) - 80
        Mq = cv2.getPerspectiveTransform(SRC, q0)
        pa = cv2.perspectiveTransform(np.float32([[[bx, 0], [bx, TH_]]]), Mq)[0]
        band = np.zeros((H, W), np.float32); cv2.line(band, tuple(np.int32(pa[0])), tuple(np.int32(pa[1])), 1, 3, cv2.LINE_AA)
        glow(out, band, VIOL, 2.2, 24); glow(out, band, CYAN, 2.4, 7); out[:] = out * (1 - band[..., None]) + 255 * band[..., None]
        m = np.zeros((H, W), np.float32)
        for s_ in range(5):
            ph = (t * 7 + s_ * .37) % 1
            px = pa[0][0] + (pa[1][0] - pa[0][0]) * ((s_ * .23 + t * .8) % 1); py = pa[0][1] + (pa[1][1] - pa[0][1]) * ((s_ * .23 + t * .8) % 1)
            star(m, (px + 18 * math.sin(s_ * 2.1)) * 4 / 4, (py) * 4 / 4, 10 + 6 * math.sin(math.pi * ph), 1)
        mm = m
        glow(out, mm, np.float32([90, 215, 255]), 1.4, 6); out += mm[..., None] * 200

    # ---- level 1: green screen (Passo 1) — lifts with the stack, scanned away, breaks into dots
    if 1.6 <= t < SCAN1 + 1.4:
        lift_v = sm(seg(t, 1.6, 2.45))
        qv = quad(cam, 1 * lift_v)
        sx = scan_x(t)
        tv = L_V.copy()
        if t >= SCAN0:
            tv[..., 3] *= np.clip((xx_ - sx) / 30 + .5, 0, 1)           # left of the scan: gone
        draw_layer(out, tv, qv, 1.0, .25 * lift_v)
        if cam.e > .05 and t < SCAN1:
            dashed_quad(out, qv, BLUE, .55 * cam.e * (1 - seg(t, SCAN1 - .3, SCAN1)))
        if SCAN0 <= t < SCAN1 + .1:
            Mq = cv2.getPerspectiveTransform(SRC, qv)
            pa = cv2.perspectiveTransform(np.float32([[[sx, 0], [sx, TH_]]]), Mq)[0]
            band = np.zeros((H, W), np.float32); cv2.line(band, tuple(np.int32(pa[0])), tuple(np.int32(pa[1])), 1, 3, cv2.LINE_AA)
            glow(out, band, CYAN, 2.6, 9); glow(out, band, VIOL, 1.8, 30); out[:] = out * (1 - band[..., None]) + 255 * band[..., None]
        # dots: each green dot released when the scan passes it, drifts up and away, fades
        if t >= SCAN0:
            rel = SCAN0 + (DOTS[:, 0] + 60) / (TW_ + 120) * (SCAN1 - SCAN0)
            age = t - rel; live = (age > 0) & (age < 1.25)
            if live.any():
                d = DOTS[live]; v = DOTS_V[live]; ag = age[live][:, None]
                w2 = TW_ / 2; h2 = TH_ / 2
                Pw = np.concatenate([(d - [w2, h2]) * (1920 * SCALE * cam.zoom / TW_), np.zeros((len(d), 1), np.float32)], 1)
                Pw[:, 2] = (1.2 - lift_v) * cam.gap * cam.zoom
                Pw = Pw + v * (ag * .9 + ag ** 2 * .4)
                sp = project(Pw.astype(np.float32), cam.yaw, cam.pitch, cam.cx, cam.cy)
                lay = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
                fade = (1 - ag[:, 0] / 1.25) ** 1.4
                for (px, py), c, f_ in zip(sp, DOTS_C[live], fade):
                    if 0 <= px < W and 0 <= py < H:
                        r = 3.2 * (0.6 + .4 * f_)
                        cv2.circle(al, (int(px * 4), int(py * 4)), int(r * 4), float(f_), -1, cv2.LINE_AA, shift=2)
                        cv2.circle(lay, (int(px * 4), int(py * 4)), int(r * 4), tuple(float(x) for x in c), -1, cv2.LINE_AA, shift=2)
                out[:] = out * (1 - al[..., None]) + lay * al[..., None]
                glow(out, al, np.float32([90, 230, 120]), .5, 6)
    # the white cut-out outline glows once the green is gone
    if SCAN1 - .2 <= t < SCAN1 + .9:
        k = math.sin(math.pi * seg(t, SCAN1 - .2, SCAN1 + .9))
        wl = ((L_R[..., :3].min(2) > 215) & (np.ptp(L_R[..., :3], 2) < 25)).astype(np.float32)
        wl[:, int(TW_ * .55):] = 0
        Mq = cv2.getPerspectiveTransform(SRC, q0)
        ww = cv2.warpPerspective(wl, Mq, (W, H))
        glow(out, ww, CYAN, 1.8 * k, 4); glow(out, ww, VIOL, 1.2 * k, 14)

    # ---- level 1: the Dramático output descends and lands on the photo (Filtro de IA)
    if 3.9 <= t < 5.25:
        u = seg(t, 3.9, 5.15)
        lvl = 2.6 * (1 - sm(u))
        qf = quad(cam, lvl)
        a = sm(seg(t, 3.9, 4.35)) * .92 * (1 - sm(seg(t, 5.05, 5.25)))
        tf = L_F.copy()
        # while it descends, a light band runs over it (the AI developing the image)
        ph = ((t - 3.9) / 1.25 * 1.6 - .3)
        lb = np.exp(-(((xx_ + yy_ * .6) / (TW_ + TH_ * .6) - ph) / .07) ** 2)[..., None]
        tf[..., :3] = tf[..., :3] + lb * (CYAN * .6 + VIOL * .4) * .32
        draw_layer(out, tf, qf, a, .3 * a)
        dashed_quad(out, qf, BLUE, .6 * a * cam.e)

    top = compose_top(t)
    if top is not None:
        kf = 1 - sm(seg(t, 11.3, 11.7))
        for (tx_, lvl, a, sh) in top:
            if a * kf > 0: draw_layer(out, tx_, quad(cam, lvl), a * kf, sh * cam.e)
    extras_top(out, t, cam)

def compose_top(t):
    """text and frame layers (texture, level, alpha, shadow)."""
    L = []
    if t >= 6.3:
        a_sh = sm(seg(t, 6.3, 6.8))
        lvl_t = 1.0
        L.append((L_SH, lvl_t, a_sh, 0))
        for k, t0 in enumerate([6.55, 6.85, 7.15]):
            u = seg(t, t0, t0 + .55)
            if u <= 0: continue
            e = out_back(u, 1.7)
            tx_ = np.zeros_like(L_T[k]); dx = int(round(-220 * (1 - e)))
            if dx < 0: tx_[:, :TW_ + dx] = L_T[k][:, -dx:]
            elif dx > 0: tx_[:, dx:] = L_T[k][:, :TW_ - dx]
            else: tx_ = L_T[k]
            L.append((tx_, lvl_t, min(1, u * 2.5), .35))
    if t >= 8.6:
        u = seg(t, 8.6, 9.15)
        lvl_m = 2.0 + 1.6 * (1 - out_back(u, 1.2))
        tm = L_M.copy()
        prog = sm(seg(t, 9.0, 9.95)) * PLEN
        line_a = np.clip((prog - PATH) / 30 + .5, 0, 1)
        logo_a = sm(seg(t, 8.85, 9.2))
        tm[..., 3] *= np.where(LOGO, logo_a, line_a)
        L.append((tm, lvl_m, min(1, u * 3), .3))
    return L or None

def extras_top(out, t, cam):
    # text guide: the left alignment guide snaps while the lines land
    if 6.75 <= t < 8.0:
        k = math.sin(math.pi * seg(t, 6.75, 8.0))
        q = quad(cam, 1.0)
        Mq = cv2.getPerspectiveTransform(SRC, q)
        pa = cv2.perspectiveTransform(np.float32([[[GUIDE_X, T_Y0 - 40], [GUIDE_X, T_Y1 + 40]]]), Mq)[0]
        band = np.zeros((H, W), np.float32); cv2.line(band, tuple(np.int32(pa[0])), tuple(np.int32(pa[1])), 1, 2, cv2.LINE_AA)
        glow(out, band, GUIDE, .9 * k, 6); out[:] = out * (1 - band[..., None] * k) + GUIDE * band[..., None] * k
    # layer outlines (the dropzone's dashed line marks each transparent layer)
    if cam.e > .05:
        if t >= 6.3:
            dashed_quad(out, quad(cam, 1.0), BLUE, .5 * cam.e * sm(seg(t, 6.3, 6.7)))
        if t >= 8.6:
            u = seg(t, 8.6, 9.15)
            dashed_quad(out, quad(cam, 2.0 + 1.6 * (1 - out_back(u, 1.2))), BLUE, .5 * cam.e * min(1, u * 3))
    # flatten: a light sweep across the final image as the stack closes
    if 11.0 <= t < 11.75:
        q = quad(cam, 0)
        u = seg(t, 11.0, 11.7)
        Mq = cv2.getPerspectiveTransform(SRC, q)
        sw = np.exp(-((((xx_ / TW_) + (yy_ / TH_) * .5) - (u * 1.9 - .3)) / .06) ** 2).astype(np.float32)
        sw = cv2.warpPerspective(sw, Mq, (W, H))
        out += sw[..., None] * 90

def thumb_rect_frontal():
    q = quad(Cam(0.0), 0)
    return q[0][0], q[0][1], q[2][0] - q[0][0], q[2][1] - q[0][1]

def render_card(out, t, u, cam, back=0.0):
    """delivery card: the final thumb flies from the stack into the card's thumb slot."""
    fx0, fy0, fw, fh = thumb_rect_frontal()
    cx0, cy0 = CARD_POS
    tx, ty, tw, th = cx0 + TH_IN[0], cy0 + TH_IN[1], TH_IN[2], TH_IN[3]
    p = sm(u) if back == 0 else 1.0
    r = sm(back)
    # card body
    ca = sm(seg(t, 11.95, 12.5)) * (1 - sm(seg(t, 14.35, 14.8)))
    if ca > 0:
        lift = out_back(seg(t, 11.95, 12.55), 1.3)
        sc = .94 + .06 * lift
        cw, ch = int(CW * sc), int(CH * sc)
        im = cv2.resize(CARD_IM, (cw, ch), interpolation=cv2.INTER_AREA)
        x, y = (W - cw) // 2, (H - ch) // 2 + int(18 * (1 - lift))
        sh = np.zeros((H, W), np.float32); sh[y + 30:y + ch + 30, x + 20:x + cw - 20] = 1
        out *= (1 - .5 * ca * cv2.GaussianBlur(sh, (0, 0), 40))[..., None]
        a = im[..., 3:] / 255 * ca
        out[y:y + ch, x:x + cw] = out[y:y + ch, x:x + cw] * (1 - a) + im[..., :3] * a
        # checks: the four stops, then "entregue"
        for i, (cxk, cyk) in enumerate(CHECKS):
            t0 = 12.55 + i * .16 + (.25 if i == 4 else 0)
            cu = seg(t, t0, t0 + .45)
            px = x + cxk * sc; py = y + cyk * sc
            check_icon(out, px, py, 13 * sc, cu, OK, ca)
        if t > 13.45:
            k = math.sin(math.pi * seg(t, 13.45, 14.1)) * ca
            m = np.zeros((H, W), np.float32)
            cv2.circle(m, (int(x + CHECKS[4][0] * sc), int(y + CHECKS[4][1] * sc)), int(15 * sc), 1, -1, cv2.LINE_AA)
            glow(out, m, OK, 1.4 * k, 14)
    # the thumb itself
    if back == 0:
        x = lerp(fx0, tx, p); y = lerp(fy0, ty, p); w = lerp(fw, tw, p); h = lerp(fh, th, p)
        arc = math.sin(math.pi * p) * -40
        y += arc
    else:
        x = lerp(tx, fx0, r); y = lerp(ty, fy0, r); w = lerp(tw, fw, r); h = lerp(th, fh, r)
        y += math.sin(math.pi * r) * -30
    q = np.float32([[x, y], [x + w, y], [x + w, y + h], [x, y + h]])
    fin = L_FIN.copy()
    shp = .35 + .25 * math.sin(math.pi * (p if back == 0 else r))
    draw_layer(out, fin, q, 1.0, shp)

if __name__ == '__main__':
    OUT = sys.argv[1] if len(sys.argv) > 1 else 'quatro_estados_v2.mp4'
    at = os.environ.get('AT')
    if at:
        for tt in at.split(','):
            cv2.imwrite('at_%s.png' % tt, render(float(tt)).clip(0, 255).astype(np.uint8))
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H),
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                          '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    N = int(T * FPS)
    for i in range(N):
        p.stdin.write(render(i / FPS).clip(0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(OUT, N)
