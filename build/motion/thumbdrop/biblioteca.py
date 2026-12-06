"""ThumbDrop case, design system: "A biblioteca vira o produto" (the library becomes the product). 12 s seamless loop.

Every component is cropped from the real editor captures (2880x1800), so each one lands pixel-exact in its slot.
 0.0-2.6  the library, by set (track, frame, credits, buttons); the camera follows a real variant change:
          the track item "Texto" goes pending -> active -> done (crops from steps 1, 3 and 4)
 2.6-5.3  the real editor appears with its slots empty; every component flies into its exact place
 5.3-8.0  the finished editor; camera on the completed panel; "Baixar PNG" glows
 8.0-12.0 the components lift out and fly back to the library (Texto returns to pending), seamless loop

usage: python3 biblioteca.py SCREENS_DIR OUT.mp4 [en]
"""
import cv2, numpy as np, sys, math, subprocess, os
from PIL import Image, ImageDraw, ImageFont

A = sys.argv[1]; OUT = sys.argv[2]; EN = len(sys.argv) > 3 and sys.argv[3] == 'en'
FPS, T = 30, 12.0
OW, OH = 1920, 1080
SS = 1.5
WW, WH = int(OW * SS), int(OH * SS)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def sm(u): u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10)
def seg(t, a, b): return clamp((t - a) / (b - a))
def lerp(a, b, u): return a + (b - a) * u
def out_back(u, s=1.5):
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1

S = [cv2.imread(os.path.join(A, 'step%d.jpg' % i)).astype(np.float32) for i in range(1, 5)]

# component: (source step, x0, y0, x1, y1) in screen px; set; radius (screen px)
C = {
 't_img':  (3, 2337, 330, 2781, 390, 'trilha', 0),  't_fil': (3, 2337, 423, 2781, 483, 'trilha', 0),
 't_txt':  (3, 2337, 519, 2781, 579, 'trilha', 0),  't_mol': (3, 2337, 606, 2781, 717, 'trilha', 14),
 'm_ct':   (3, 2337, 852, 2556, 1002, 'moldura', 12), 'm_el': (3, 2568, 852, 2781, 1002, 'moldura', 12),
 'm_cor':  (3, 2337, 1026, 2556, 1170, 'moldura', 12), 'm_sem': (3, 2568, 1026, 2781, 1170, 'moldura', 12),
 'cred':   (3, 2058, 60, 2184, 117, 'creditos', 28), 'custo': (3, 2337, 1209, 2781, 1500, 'creditos', 12),
 'chaves': (3, 2211, 51, 2463, 126, 'botoes', 12), 'bthumb': (3, 2490, 51, 2781, 126, 'botoes', 12),
 'baixar': (3, 2337, 1608, 2781, 1704, 'botoes', 12)}
# variants of the track item "Texto": pending (step 1), active (step 3), done (step 4); same slot size
VAR = {'pend': S[0][580:640, 2337:2781], 'act': cv2.resize(S[2][501:615, 2325:2799], (444, 60), interpolation=cv2.INTER_AREA),
       'done': S[3][519:579, 2337:2781]}
VAR['act'] = S[2][501:615, 2325:2799]          # the real active item: taller and wider than the others

def crop(k): s, x0, y0, x1, y1 = C[k][:5]; return S[s][y0:y1, x0:x1]

# empty editor: every slot filled with the surface colour around it
EMPTY = S[3].copy()
for k, (s, x0, y0, x1, y1, grp, r) in C.items():
    col = S[3][y0 + (y1 - y0) // 2, x0 - 8] if k not in ('cred', 'chaves', 'bthumb') else S[3][y0 - 20, x0 - 10]
    EMPTY[y0 - 4:y1 + 4, x0 - 4:x1 + 4] = col

# ------------------------------------------------------------------ layout
WX, WY, WWd, WHd = 192, 60, 1536, 960
K = WWd / 2880                                  # frame px per screen px (editor at rest)
def slot(k):
    s, x0, y0, x1, y1 = C[k][:5]
    return WX + x0 * K, WY + y0 * K, (x1 - x0) * K, (y1 - y0) * K
B = .85                                         # library scale
GAP = 70
_w = [444 * B, 2 * 219 * B + 14, 444 * B, 444 * B]
_x0 = (1920 - sum(_w) - 3 * GAP) / 2
cols = {}
for _k, _ww in zip(['trilha', 'moldura', 'creditos', 'botoes'], _w):
    cols[_k] = _x0; _x0 += _ww + GAP
Y0 = 400
def lib_pos():
    p = {}
    x = cols['trilha']; y = Y0
    for k in ['t_img', 't_fil', 't_txt', 't_mol']:
        h = (C[k][4] - C[k][2]) * B; p[k] = (x, y); y += h + 12
    x = cols['moldura']
    for i, k in enumerate(['m_ct', 'm_el', 'm_cor', 'm_sem']):
        p[k] = (x + (i % 2) * (219 * B + 14), Y0 + (i // 2) * (150 * B + 14))
    x = cols['creditos']; p['cred'] = (x, Y0); p['custo'] = (x, Y0 + 57 * B + 18)
    x = cols['botoes']; p['chaves'] = (x, Y0); p['bthumb'] = (x, Y0 + 75 * B + 14); p['baixar'] = (x, Y0 + 2 * (75 * B + 14))
    return p
LIB = lib_pos()
LBL = {'trilha': 'TRILHA', 'moldura': 'MOLDURA', 'creditos': 'CRÉDITOS', 'botoes': 'BOTÕES'}
if EN: LBL = {'trilha': 'TRACK', 'moldura': 'FRAME', 'creditos': 'CREDITS', 'botoes': 'BUTTONS'}
ORDER = ['t_img', 't_fil', 't_txt', 't_mol', 'm_ct', 'm_el', 'm_cor', 'm_sem', 'custo', 'baixar', 'cred', 'chaves', 'bthumb']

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
        if len(_rr) > 400: _rr.clear()
        _rr[key] = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    return _rr[key]

def paste(img, x, y, rgb, a):
    h, w = a.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    aa = a[y0 - y:y1 - y, x0 - x:x1 - x]
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - aa) + rgb[y0 - y:y1 - y, x0 - x:x1 - x] * aa

def soft_shadow(img, x, y, w, h, r, lift, k=1.0):
    if k <= 0: return
    blur = (8 + 36 * lift) * SS; dy = (4 + 26 * lift) * SS; alpha = (.35 + .3 * lift) * k
    pad = int(blur * 3)
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); m[pad:pad + h, pad:pad + w] = rrect(w, h, r)[..., 0]
    m = cv2.GaussianBlur(m, (0, 0), blur)[..., None]
    X, Y = int(x) - pad, int(y + dy) - pad
    x0, y0, x1, y1 = max(0, X), max(0, Y), min(img.shape[1], X + m.shape[1]), min(img.shape[0], Y + m.shape[0])
    if x1 > x0 and y1 > y0: img[y0:y1, x0:x1] *= (1 - alpha * m[y0 - Y:y1 - Y, x0 - X:x1 - X])

_txt = {}
def put_text(img, s, x, y, size, color, alpha=1.0, track=2.0):
    if alpha <= 0: return
    key = (s, size)
    if key not in _txt:
        f = ImageFont.truetype('/root/.fonts/BarlowCondensed-SemiBold.ttf', int(size * SS))
        w = int(sum(f.getlength(ch) + track * SS for ch in s)) + 8; h = int(size * SS * 1.4)
        im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); xx = 0
        for ch in s: d.text((xx, 0), ch, font=f, fill=255); xx += f.getlength(ch) + track * SS
        _txt[key] = np.asarray(im, np.float32)[..., None] / 255
    a = _txt[key]; rgb = np.empty(a.shape[:2] + (3,), np.float32); rgb[:] = color
    paste(img, x * SS, y * SS, rgb, a * alpha)

def comp(img, src, x, y, w, h, r, lift=0.0, alpha=1.0, glow=0.0, gcol=(40, 110, 240)):
    if alpha <= 0: return
    X, Y, W_, H_ = x * SS, y * SS, max(2, int(round(w * SS))), max(2, int(round(h * SS)))
    soft_shadow(img, X, Y, W_, H_, r * SS, lift, alpha)
    c = cv2.resize(src, (W_, H_), interpolation=cv2.INTER_AREA if W_ < src.shape[1] else cv2.INTER_CUBIC)
    m = rrect(W_, H_, r * SS) if r > 0 else np.ones((H_, W_, 1), np.float32)
    paste(img, X, Y, c, m * alpha)
    if glow > 0:
        pad = int(40 * SS)
        big = np.zeros((H_ + 2 * pad, W_ + 2 * pad), np.float32); big[pad:-pad, pad:-pad] = m[..., 0]
        b = cv2.GaussianBlur(big, (0, 0), 16 * SS)[..., None]
        x0, y0 = int(X) - pad, int(Y) - pad
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(img.shape[1], x0 + big.shape[1]), min(img.shape[0], y0 + big.shape[0])
        img[ya:yb, xa:xb] += b[ya - y0:yb - y0, xa - x0:xb - x0] * np.array(gcol, np.float32) * 1.3 * glow

# ------------------------------------------------------------------ background: deep navy stage with soft blue light
def make_bg():
    yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    r = np.sqrt(((xx - WW * .5) / WW) ** 2 * 1.2 + ((yy - WH * .42) / WH) ** 2)
    c0 = np.array([46, 32, 24], np.float32); c1 = np.array([16, 11, 8], np.float32)
    u = np.clip(r * 1.5, 0, 1)[..., None]
    img = c0 * (1 - u) + c1 * u
    img += np.random.default_rng(9).normal(0, 2.0, img.shape).astype(np.float32)
    return img
BG = make_bg()

# ------------------------------------------------------------------ camera
TR_C = (cols['trilha'] + 444 * B / 2 + 60, Y0 + 130)
PAN_C = (1262, 600)
CAMK = [(0.0, 960, 540, 1.0), (0.35, 960, 540, 1.0), (0.95, *TR_C, 1.4), (2.05, *TR_C, 1.4), (2.75, 960, 540, 1.0),
        (5.3, 960, 540, 1.0), (6.0, *PAN_C, 1.45), (7.3, *PAN_C, 1.45), (8.0, 960, 540, 1.0), (12.0, 960, 540, 1.0)]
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
    return np.float32([[z / SS, 0, OW / 2 - z * cx], [0, z / SS, OH / 2 - z * cy]]), z

# ------------------------------------------------------------------ scene
def texto_variant(t):
    """the track item Texto: pending -> active -> done (library), back to pending on the way home"""
    if t < 0.95: return VAR['pend'], None, 0
    if t < 1.25: return VAR['pend'], VAR['act'], sm(seg(t, .95, 1.25))
    if t < 1.65: return VAR['act'], None, 0
    if t < 1.95: return VAR['act'], VAR['done'], sm(seg(t, 1.65, 1.95))
    if t < 10.0: return VAR['done'], None, 0
    if t < 10.4: return VAR['done'], VAR['pend'], sm(seg(t, 10.0, 10.4))
    return VAR['pend'], None, 0

def scene(t):
    img = BG.copy()
    win_a = sm(seg(t, 2.55, 3.2)) * (1 - sm(seg(t, 10.0, 10.7)))
    if win_a > 0:
        w, h = int(WWd * SS), int(WHd * SS)
        soft_shadow(img, WX * SS, WY * SS, w, h, 16 * SS, .7, win_a)
        # the editor fills in as components land: empty -> full is per slot (components drawn on top)
        c = cv2.resize(EMPTY, (w, h), interpolation=cv2.INTER_AREA)
        # dimmed while it is being assembled; comes to life when the last component lands
        c *= lerp(.38, 1, sm(seg(t, 4.75, 5.35)) * (1 - sm(seg(t, 8.0, 8.5))))
        paste(img, WX * SS, WY * SS, c, rrect(w, h, 16 * SS) * win_a)
    # set labels
    la = (1 - sm(seg(t, 2.5, 2.9))) if t < 6 else sm(seg(t, 10.3, 10.8))
    for g, x in cols.items():
        put_text(img, LBL[g], x, Y0 - 46, 26, (200, 186, 176), la)
    # components
    for i, k in enumerate(ORDER):
        s, x0, y0, x1, y1, grp, r = C[k]
        lx, ly = LIB[k]; lw, lh = (x1 - x0) * B, (y1 - y0) * B
        sx, sy, sw, sh = slot(k)
        ta = 2.95 + .13 * i                              # fly in
        tb = 8.15 + .1 * (len(ORDER) - 1 - i)            # fly out
        if t < ta: u, lift = 0, 0
        elif t < ta + .75: u = sm(seg(t, ta, ta + .75)); lift = math.sin(math.pi * u)
        elif t < tb: u, lift = 1, 0
        elif t < tb + .8: u = 1 - sm(seg(t, tb, tb + .8)); lift = math.sin(math.pi * u)
        else: u, lift = 0, 0
        # landing settle (ease-out-back) right after arrival
        land = seg(t, ta + .7, ta + 1.05)
        bump = 0 if land <= 0 or land >= 1 else (out_back(land) - land) * .25
        x = lerp(lx, sx, u); y = lerp(ly, sy, u) - 70 * lift
        w = lerp(lw, sw, u) * (1 + .06 * lift + bump); h = lerp(lh, sh, u) * (1 + .06 * lift + bump)
        x -= (w - lerp(lw, sw, u)) / 2; y -= (h - lerp(lh, sh, u)) / 2
        rr = r * lerp(B, K, u)
        src = crop(k); glow = 0.0
        if k == 't_txt':
            a_, b_, m_ = texto_variant(t)
            def sz(v): return (474, 114) if v is VAR['act'] else (444, 60)
            wa, ha = sz(a_); wb, hb = sz(b_) if b_ is not None else (wa, ha)
            ww_, hh_ = lerp(wa, wb, m_), lerp(ha, hb, m_)
            src = cv2.resize(a_, (int(ww_), int(hh_)))
            if b_ is not None: src = src * (1 - m_) + cv2.resize(b_, (int(ww_), int(hh_))) * m_
            sc_ = lerp(B, K, u)
            cxw, cyw = x + w / 2, y + h / 2
            w, h = ww_ * sc_ * (w / (lw if u == 0 else lerp(lw, sw, u))), hh_ * sc_ * (h / (lh if u == 0 else lerp(lh, sh, u)))
            x, y = cxw - w / 2, cyw - h / 2
            rr = (14 if ha > 60 or hb > 60 else 0) * sc_ * m_ if b_ is not None else (14 * sc_ if ha > 60 else 0)
            if .9 < t < 2.0: glow = .35 * math.sin(math.pi * seg(t, .9, 2.0))
        if k == 'baixar': glow = .9 * math.sin(math.pi * seg(t, 6.6, 7.3))
        # in the library, a light lift on the variant being shown
        lib_lift = .5 * math.sin(math.pi * seg(t, .9, 2.0)) if k == 't_txt' else 0
        comp(img, src, x, y - 10 * lib_lift, w, h, rr, max(lift, lib_lift) if u < 1 else 0, 1.0, glow,
             (242, 128, 31) if k == 't_txt' else (40, 110, 240))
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
