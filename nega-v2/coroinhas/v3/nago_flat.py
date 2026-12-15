"""Maya (Nega Nagô brand character), flat mascot (Dec 2026). Variant 2 ("com sorriso") redrawn as a flat 2D brand character.

Construction: the body is a gumdrop of revolution. Hair (cap, centre part, cornrows that become loose braids),
face, arms and feet live on that surface in simple 3D and are projected flat, so the turnaround
(front, 3/4, side, back) stays consistent. Output is flat colour only: no gradients, filters or blur.
Every part is its own <g id> so the interactive page can animate it.

usage: python3 nago_flat.py OUTDIR   -> one SVG per pose (see POSES)"""
import math, re, os, sys
from math import sin, cos, radians as rad

CX, YC, R, RY = 200.0, 262.0, 148.0, 184.0
BOT = 372.0
BODY = 'M200,78 C292,78 346,160 348,262 C350,338 296,372 200,372 C104,372 50,338 52,262 C54,160 108,78 200,78Z'

# flat palette (3 tones per material at most)
PAL = dict(
    felt='#D3602A', shade='#BF5222', limb='#B4471A', foot='#8E3714',
    hair='#2A140C', lobe='#5C3423', lobe_li='#85543C', part='#9A4420', scalp='#B24A1C',
    eye='#1D0E08', mouth='#5B1B0C', tongue='#EE7F6C', blush='#E9765B',
    gold='#E9B33B', gold_li='#F8D978', gold_dk='#B98019',
    wood='#9C5E36', wood_li='#C08458', ground='#3B1A0C',
)


# ------------------------------------------------------------------ geometry
def _cub(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u**3 * a + 3*u*u*t * b + 3*u*t*t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3))

_LOW = [_cub((148, 262), (150, 338), (96, 372), (0, 372), i / 400) for i in range(401)]
_PEAK = max(_LOW, key=lambda p: p[0])

def rr(y):
    """body radius at height y."""
    if y <= YC:
        k = (YC - y) / RY
        return R * math.sqrt(max(0.0, 1 - k * k))
    if y >= BOT:
        return 0.0
    for (r0, y0), (r1, y1) in zip(_LOW, _LOW[1:]):
        if y0 <= y <= y1:
            return r0 + (r1 - r0) * ((y - y0) / (y1 - y0) if y1 > y0 else 0)
    return 0.0

def rmax(y):
    """the radius a hanging braid falls along: the body until its widest point, then straight down."""
    return rr(y) if y <= _PEAK[1] else _PEAK[0]

def sph(th, al, lift=0.0):
    """point on the head by polar angle th (0 = top) and azimuth al (0 = face)."""
    t, a = rad(th), rad(al)
    if th <= 90:
        r, y = (R + lift) * sin(t), YC - (RY + lift) * cos(t)
    else:
        y = YC - RY * cos(t)
        r = rr(y) + lift
    return (r * sin(a), y, r * cos(a))

def surf(y, al, lift=0.0, rad_fn=rr):
    r = rad_fn(y) + lift
    return (r * sin(rad(al)), y, r * cos(rad(al)))

def unit(th, al):
    t, a = rad(th), rad(al)
    return (sin(t) * sin(a), cos(t), sin(t) * cos(a))

def slerp(u, v, t):
    d = max(-1.0, min(1.0, sum(a * b for a, b in zip(u, v))))
    w = math.acos(d)
    if w < 1e-6:
        return u
    s0, s1 = sin((1 - t) * w) / sin(w), sin(t * w) / sin(w)
    return tuple(s0 * a + s1 * b for a, b in zip(u, v))

def dir2sph(u):
    x, y, z = u
    return math.degrees(math.acos(max(-1, min(1, y)))), math.degrees(math.atan2(x, z))

def hairline(al):
    a = abs(((al + 180) % 360) - 180)
    if a <= 90:
        t = a / 90
        return 57 + 37 * t ** 1.45
    t = (a - 90) / 90
    return 94 + 10 * t * t * (3 - 2 * t)


class View:
    def __init__(self, yaw):
        self.yaw = yaw
        self.c, self.s = cos(rad(yaw)), sin(rad(yaw))

    def p(self, P):
        x, y, z = P
        return (CX + x * self.c - z * self.s, y, x * self.s + z * self.c)

    def facing(self, al):
        """cos of the angle between a surface azimuth and the viewer."""
        return cos(rad(al - self.yaw))


def f(v):
    return f'{v:.1f}'

def poly(pts):
    return 'M' + ' L'.join(f'{f(x)},{f(y)}' for x, y in pts) + 'Z'

def line(pts):
    return 'M' + ' L'.join(f'{f(x)},{f(y)}' for x, y in pts)

def lin(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


# ------------------------------------------------------------------ braid (flat)
def resample(pts, ws, step):
    out, ow = [pts[0]], [ws[0]]
    acc, i = 0.0, 1
    seg = [math.dist(pts[k], pts[k + 1]) for k in range(len(pts) - 1)]
    total = sum(seg)
    n = max(2, int(total / step))
    targets = [total * j / n for j in range(1, n + 1)]
    k, run = 0, 0.0
    for tg in targets:
        while k < len(seg) - 1 and run + seg[k] < tg:
            run += seg[k]; k += 1
        t = (tg - run) / seg[k] if seg[k] else 0
        t = max(0, min(1, t))
        out.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t))
        ow.append(ws[k] + (ws[k + 1] - ws[k]) * t)
    return out, ow

def normals(S):
    N = []
    for i in range(len(S)):
        a, b = S[max(0, i - 1)], S[min(len(S) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        N.append((dx / L, dy / L, -dy / L, dx / L))  # tangent, normal
    return N

def braid2d(pts, ws, parity=0, tip=False, pal=PAL, clip=None, name=None):
    """flat 3-strand plait: a band with a scalloped outline (dark rim) and alternating V creases, one flat light per lobe."""
    if len(pts) < 2:
        return ''
    S, W = resample(pts, ws, 1.5)
    for _ in range(6):
        S = [S[0]] + [((S[i-1][0] + 2*S[i][0] + S[i+1][0]) / 4, (S[i-1][1] + 2*S[i][1] + S[i+1][1]) / 4) for i in range(1, len(S) - 1)] + [S[-1]]
    N = normals(S)
    # lobe stations along the braid
    st, acc, nxt = [], 0.0, 0.0
    for i in range(len(S)):
        if i:
            acc += math.dist(S[i], S[i - 1])
        if acc >= nxt:
            st.append(i)
            nxt = acc + W[i] * 0.46
    rim, body, marks = [], [], []
    def band(scale):
        L = [(x + n[2] * w * scale / 2, y + n[3] * w * scale / 2) for (x, y), n, w in zip(S, N, W)]
        Rr = [(x - n[2] * w * scale / 2, y - n[3] * w * scale / 2) for (x, y), n, w in zip(S, N, W)]
        return L, Rr
    L, Rr = band(1.0)
    G = {'rim': [], 'body': [], 'crease': [], 'light': [], 'cw': [], 'lw': []}
    G['rim'].append(Polygon(L + Rr[::-1]).buffer(1.75, quad_segs=6))
    rim.append(f'<path d="{poly(L + Rr[::-1])}" fill="{pal["hair"]}" stroke="{pal["hair"]}" stroke-width="3.5" stroke-linejoin="round"/>')
    for e in (0, -1):
        rim.append(f'<circle cx="{f(S[e][0])}" cy="{f(S[e][1])}" r="{f(W[e]/2 + 1.75)}" fill="{pal["hair"]}"/>')
        G['rim'].append(Point(S[e]).buffer(W[e]/2 + 1.75, quad_segs=8))
    L2, R2 = band(0.82)
    body.append(f'<path d="{poly(L2 + R2[::-1])}" fill="{pal["lobe"]}"/>')
    body.append(f'<circle cx="{f(S[0][0])}" cy="{f(S[0][1])}" r="{f(W[0]*0.41)}" fill="{pal["lobe"]}"/>')
    G['body'] += [Polygon(L2 + R2[::-1]).buffer(0), Point(S[0]).buffer(W[0]*0.41, quad_segs=8)]
    if not tip:
        body.append(f'<circle cx="{f(S[-1][0])}" cy="{f(S[-1][1])}" r="{f(W[-1]*0.41)}" fill="{pal["lobe"]}"/>')
        G['body'].append(Point(S[-1]).buffer(W[-1]*0.41, quad_segs=8))
    k = parity
    for j, i in enumerate(st):
        w = W[i]
        x, y = S[i]
        tx, ty, nx, ny = N[i]
        sd = 1 if k % 2 == 0 else -1
        k += 1
        # scallop: the lobe bulges out on its side
        bx, by = x + nx * sd * w * 0.36, y + ny * sd * w * 0.36
        rim.append(f'<circle cx="{f(bx)}" cy="{f(by)}" r="{f(w*0.2 + 1.75)}" fill="{pal["hair"]}"/>')
        body.append(f'<circle cx="{f(bx)}" cy="{f(by)}" r="{f(w*0.2)}" fill="{pal["lobe"]}"/>')
        G['rim'].append(Point((bx, by)).buffer(w*0.2 + 1.75, quad_segs=6))
        G['body'].append(Point((bx, by)).buffer(w*0.2, quad_segs=6))
        # crease: from this side's edge, diagonally forward to the centre line
        ax_, ay_ = x + nx * sd * w * 0.44 - tx * w * 0.1, y + ny * sd * w * 0.44 - ty * w * 0.1
        cx_, cy_ = x - nx * sd * w * 0.06 + tx * w * 0.3, y - ny * sd * w * 0.06 + ty * w * 0.3
        mx, my = (ax_ + cx_) / 2 + tx * w * 0.06, (ay_ + cy_) / 2 + ty * w * 0.06
        G['crease'].append([((1-t)**2*ax_ + 2*(1-t)*t*mx + t*t*cx_, (1-t)**2*ay_ + 2*(1-t)*t*my + t*t*cy_) for t in (0, .25, .5, .75, 1)])
        G['cw'].append(max(2.2, w*0.085))
        marks.append(f'<path d="M{f(ax_)},{f(ay_)} Q{f(mx)},{f(my)} {f(cx_)},{f(cy_)}" fill="none" stroke="{pal["hair"]}" '
                     f'stroke-width="{f(max(2.2, w*0.085))}" stroke-linecap="round"/>')
        # flat light on the lobe, just behind the crease
        hx0, hy0 = x + nx * sd * w * 0.3 - tx * w * 0.2, y + ny * sd * w * 0.3 - ty * w * 0.2
        hx1, hy1 = x + nx * sd * w * 0.04 - tx * w * 0.02, y + ny * sd * w * 0.04 - ty * w * 0.02
        G['light'].append([(hx0, hy0), (hx1, hy1)])
        G['lw'].append(max(2.0, w*0.075))
        marks.append(f'<path d="M{f(hx0)},{f(hy0)} L{f(hx1)},{f(hy1)}" stroke="{pal["lobe_li"]}" '
                     f'stroke-width="{f(max(2.0, w*0.075))}" stroke-linecap="round"/>')
    tipsvg = ''
    if tip:
        (x, y), (tx, ty, nx, ny), w = S[-1], N[-1], W[-1]
        a1 = (x + nx * w * 0.4, y + ny * w * 0.4)
        a2 = (x - nx * w * 0.4, y - ny * w * 0.4)
        e = (x + tx * w * 0.8 + nx * w * 0.05, y + ty * w * 0.8 + ny * w * 0.05)
        tipsvg = (f'<path d="M{f(a1[0])},{f(a1[1])} C{f(a1[0] + tx*w*0.4)},{f(a1[1] + ty*w*0.4)} {f(e[0] + nx*w*0.1)},{f(e[1] + ny*w*0.1)} {f(e[0])},{f(e[1])} '
                  f'C{f(e[0] - nx*w*0.18)},{f(e[1] - ny*w*0.18)} {f(a2[0] + tx*w*0.45)},{f(a2[1] + ty*w*0.45)} {f(a2[0])},{f(a2[1])}Z" fill="{pal["hair"]}"/>')
        G['rim'].append(path_poly(tipsvg.split('d="')[1].split('"')[0]))
    if FIGMA:
        return braid_figma(G, pal, clip, name)
    return tipsvg + ''.join(rim) + ''.join(body) + ''.join(marks)


# ------------------------------------------------------------------ Figma export (clean, editable layers)
# python3 nago_flat.py svg-figma figma: each braid run becomes 4 named layers (outline, lobes, creases, lights), shapes
# merged with shapely and cut to the head outline (no masks, no hundreds of circles), groups named in Portuguese.
FIGMA = False
from shapely.geometry import Polygon, Point, LineString, MultiLineString
from shapely.ops import unary_union

def path_poly(d, n=16):
    """polygon from an M/C/L/Z path string (absolute)."""
    toks = re.findall(r'[MCLZ]|-?\d+(?:\.\d+)?', d)
    pts, i, cmd, cur = [], 0, None, None
    nums = []
    while i < len(toks):
        t = toks[i]
        if t in 'MCLZ':
            cmd = t; i += 1
            if t == 'Z':
                continue
            continue
        k = {'M': 2, 'L': 2, 'C': 6}[cmd]
        v = [float(x) for x in toks[i:i + k]]; i += k
        if cmd in 'ML':
            cur = (v[0], v[1]); pts.append(cur)
        else:
            p1, p2, p3 = (v[0], v[1]), (v[2], v[3]), (v[4], v[5])
            for j in range(1, n + 1):
                pts.append(_cub(cur, p1, p2, p3, j / n))
            cur = p3
    return Polygon(pts).buffer(0)

def geom_d(g, tol=0.12):
    g = g.simplify(tol, preserve_topology=True)
    out = []
    polys = [g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']
    for pg in polys:
        if pg.is_empty or pg.area < 1:
            continue
        for ring in [pg.exterior] + list(pg.interiors):
            c = list(ring.coords)[:-1]
            out.append('M' + ' '.join(f'{f(x)},{f(y)}' for x, y in c) + 'Z')
    return ''.join(out)

def lines_d(lines, clip):
    out = []
    for ln in lines:
        g = LineString(ln)
        if clip is not None:
            g = g.intersection(clip)
        parts = [g] if g.geom_type == 'LineString' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'LineString']
        for p in parts:
            if p.length > 0.8:
                out.append('M' + ' '.join(f'{f(x)},{f(y)}' for x, y in p.coords))
    return ''.join(out)

def braid_figma(G, pal, clip, name):
    rim = unary_union(G['rim'])
    body = unary_union(G['body'])
    if clip is not None:
        rim, body = rim.intersection(clip), body.intersection(clip)
    cw = sum(G['cw']) / len(G['cw']) if G['cw'] else 2.4
    lw = sum(G['lw']) / len(G['lw']) if G['lw'] else 2.2
    cr, li = lines_d(G['crease'], clip), lines_d(G['light'], clip)
    o = [f'<path id="Contorno" d="{geom_d(rim)}" fill="{pal["hair"]}"/>',
         f'<path id="Gomos" d="{geom_d(body)}" fill="{pal["lobe"]}"/>']
    if cr:
        o.append(f'<path id="Vincos" d="{cr}" fill="none" stroke="{pal["hair"]}" stroke-width="{f(cw)}" stroke-linecap="round" stroke-linejoin="round"/>')
    if li:
        o.append(f'<path id="Luzes" d="{li}" fill="none" stroke="{pal["lobe_li"]}" stroke-width="{f(lw)}" stroke-linecap="round"/>')
    return f'<g id="{name or "Trança"}">{"".join(o)}</g>'

HEAD_CLIP = None
def head_clip():
    global HEAD_CLIP
    if HEAD_CLIP is None:
        from shapely import affinity
        HEAD_CLIP = affinity.scale(path_poly(BODY, 24), 1.035, 1.035, origin=(200, 262))
    return HEAD_CLIP

FIGMA_NAMES = {'rig': 'Maya', 'back': 'Atrás', 'body': 'Corpo', 'hair-cap': 'Couro cabeludo', 'face': 'Rosto',
               'arms-under': 'Mãos no colo', 'braids': 'Tranças', 'beads': 'Miçangas', 'headwear': 'Acessório de cabeça',
               'arms': 'Braços', 'held': 'Na mão'}


# ------------------------------------------------------------------ hair model
# rows per side: start on the part (signed polar angle: negative = front of the crown), end azimuth at the hairline,
# whether the row falls as a loose braid, and its length.
# Cornrows (Memoji/emoji references from Erick): centre part; each row leaves the part and runs over the head to the
# hairline (front rows hug the face, back rows go to the nape), lying ON the head: thick rows, the scalp showing in a
# thin parting between them, the head's own outline as the silhouette. Then each row falls as a loose braid.
ROWS = [  # (start on the part: signed polar angle, negative = front; end azimuth at the hairline; hang to y; drift azimuth)
    (-50, 46, 346, 70),
    (-20, 76, 340, 96),
    (12, 106, 330, 146),
    (44, 136, 320, 158),
    (78, 166, 312, 172),
]
FRONT = (36, 42, 352)   # the loose braid in front of the face: hairline azimuth, hanging azimuth, length
W_START, W_END, W_HANG, W_FRONT = 44.0, 32.0, 32.0, 30.0

def hang_part(P, Wd, H, al_e, side, hang_y, drift_al, flare, lift, w0, w1):
    y0 = P[-1][1]
    if hang_y <= y0 + 10:
        return
    m = 24
    for i in range(1, m + 1):
        t = i / m
        y = y0 + (hang_y - y0) * t
        k2 = t * t * (3 - 2 * t)
        al_t = al_e + (side * drift_al - al_e) * k2
        ease = min(1, t * 4)
        pt = surf(y, al_t, lift + (w1 / 2 + 1 - lift) * ease - 6 * k2 * (abs(drift_al - abs(al_e)) > 2), rmax)
        if flare:
            k = t * t
            ox, oz = sin(rad(al_t)), cos(rad(al_t))
            pt = (pt[0] + ox * 30 * flare * k, pt[1] - 26 * flare * k, pt[2] + oz * 30 * flare * k)
        P.append(pt)
        Wd.append(w0 + (w1 - w0) * min(1, t * 3))
        H.append(True)

def row3d(part, end_al, side, hang_y, drift_al, flare=0.0, lift=4.0):
    """3D polyline of one cornrow (part -> hairline) + its loose braid; width per point; flag for the hanging part."""
    th0 = abs(part)
    m = unit(th0, 0 if part < 0 else 180)
    half = (W_START / 2 + 4) / R                     # leave a thin centre part
    u0 = tuple(cos(half) * a + sin(half) * b for a, b in zip(m, (side, 0, 0)))
    al_e = side * end_al
    u1 = unit(hairline(al_e) - 4, al_e)
    P, Wd, H = [], [], []
    n = 40
    for i in range(n + 1):
        t = i / n
        th, al = dir2sph(slerp(u0, u1, t))
        th = min(th, hairline(al) - 3)
        P.append(sph(th, al, lift))
        Wd.append(W_START + (W_END - W_START) * t)
        H.append(False)
    hang_part(P, Wd, H, al_e, side, hang_y, drift_al, flare, lift, W_END, W_HANG)
    return P, Wd, H

def front3d(side, flare=0.0):
    """the loose braid in front of the face, coming out from under the first rows at the temple."""
    al0, al1, hang_y = FRONT
    al = side * al0
    th = hairline(al) - 7
    P, Wd, H = [sph(th, al, 8)], [W_FRONT * 0.7], [False]
    hang_part(P, Wd, H, al, side, hang_y, al1, flare, 8, W_FRONT * 0.7, W_FRONT)
    return P, Wd, H


def cap_path(v, L=7.0):
    pts = []
    for i in range(81):
        al = v.yaw - 90 + 180 * i / 80
        X, Y, _ = v.p(sph(hairline(al), al, 0))
        pts.append((X, Y))
    yL, yR = pts[0][1], pts[-1][1]

    def rl(y):
        if y <= YC:
            k = (YC - y) / (RY + L)
            return (R + L) * math.sqrt(max(0, 1 - k * k))
        return rr(y) + L
    top = YC - RY - L
    right = [(CX + rl(y), y) for y in lin(yR, top, 60)]
    left = [(CX - rl(y), y) for y in lin(top, yL, 60)]
    return poly(pts + right + left)


# ------------------------------------------------------------------ face
def eye_svg(X, Y, sx, kind='open', look=(0, 0), lid=0.0, pal=PAL, uid='e'):
    if sx < 0.15:
        return ''
    if kind == 'happy':
        return (f'<path d="M{f(X-12*sx)},{f(Y+4)} Q{f(X)},{f(Y-15)} {f(X+12*sx)},{f(Y+4)}" fill="none" '
                f'stroke="{pal["eye"]}" stroke-width="6.5" stroke-linecap="round"/>')
    if kind == 'closed':
        return (f'<path d="M{f(X-12*sx)},{f(Y-1)} Q{f(X)},{f(Y+11)} {f(X+12*sx)},{f(Y-1)}" fill="none" '
                f'stroke="{pal["eye"]}" stroke-width="6" stroke-linecap="round"/>')
    big = 1.12 if kind == 'wide' else 1.0
    rx, ry = 16.5 * sx * big, 21.5 * big
    ex, ey = X + look[0] * sx, Y + look[1]
    o = [f'<ellipse cx="{f(ex)}" cy="{f(ey)}" rx="{f(rx)}" ry="{f(ry)}" fill="{pal["eye"]}"/>',
         f'<ellipse cx="{f(ex - 5*sx*big)}" cy="{f(ey - 8.2*big)}" rx="{f(6.2*sx*big)}" ry="{f(6.8*big)}" fill="#fff"/>',
         f'<circle cx="{f(ex + 5.2*sx)}" cy="{f(ey + 6.5)}" r="{f(2.3*big)}" fill="#fff"/>']
    if lid > 0:
        # flat lid in skin colour, its lower edge slightly curved
        top = ey - ry - 2
        edge = ey - ry + 2 * ry * lid
        o.append(f'<clipPath id="{uid}"><ellipse cx="{f(ex)}" cy="{f(ey)}" rx="{f(rx+0.6)}" ry="{f(ry+0.6)}"/></clipPath>'
                 f'<path clip-path="url(#{uid})" d="M{f(ex-rx-2)},{f(top)} L{f(ex+rx+2)},{f(top)} L{f(ex+rx+2)},{f(edge)} '
                 f'Q{f(ex)},{f(edge+5)} {f(ex-rx-2)},{f(edge)}Z" fill="{pal["felt"]}"/>')
    return ''.join(o)

def brow_svg(X, Y, sx, side, raise_=0.0, tilt=0.0, pal=PAL):
    """side: -1 for the screen-left brow. tilt > 0 lifts the inner end (worried / kind)."""
    if sx < 0.2:
        return ''
    inner = X - side * 11 * sx
    outer = X + side * 11 * sx
    yi = Y - raise_ - tilt * 6
    yo = Y - raise_ + tilt * 3
    return (f'<path d="M{f(inner)},{f(yi)} Q{f(X)},{f(min(yi, yo) - 5)} {f(outer)},{f(yo)}" fill="none" '
            f'stroke="{pal["hair"]}" stroke-width="5.5" stroke-linecap="round"/>')

def mouth_svg(X, Y, sx, kind='smile', pal=PAL):
    if sx < 0.2:
        return ''
    s = sx
    if kind == 'smile':
        return (f'<path d="M{f(X-10*s)},{f(Y)} Q{f(X)},{f(Y+9)} {f(X+10*s)},{f(Y)}" fill="none" stroke="{pal["mouth"]}" '
                f'stroke-width="4.5" stroke-linecap="round"/>')
    if kind == 'soft':
        return (f'<path d="M{f(X-7*s)},{f(Y+1)} Q{f(X)},{f(Y+6)} {f(X+7*s)},{f(Y+1)}" fill="none" stroke="{pal["mouth"]}" '
                f'stroke-width="4" stroke-linecap="round"/>')
    if kind in ('open', 'grin'):
        h = 22 if kind == 'open' else 15
        w = 15 if kind == 'open' else 17
        d = (f'M{f(X-w*s)},{f(Y-3)} Q{f(X)},{f(Y)} {f(X+w*s)},{f(Y-3)} '
             f'Q{f(X+(w-2)*s)},{f(Y+h)} {f(X)},{f(Y+h+1)} Q{f(X-(w-2)*s)},{f(Y+h)} {f(X-w*s)},{f(Y-3)}Z')
        uid = f'm{int(X)}{int(Y)}{kind}'
        return (f'<clipPath id="{uid}"><path d="{d}"/></clipPath><path d="{d}" fill="{pal["mouth"]}"/>'
                f'<ellipse clip-path="url(#{uid})" cx="{f(X)}" cy="{f(Y+h+3)}" rx="{f(10*s)}" ry="{f(8)}" fill="{pal["tongue"]}"/>')
    if kind == 'o':
        return f'<ellipse cx="{f(X)}" cy="{f(Y+4)}" rx="{f(6.5*s)}" ry="8.5" fill="{pal["mouth"]}"/>'
    if kind == 'wavy':
        return (f'<path d="M{f(X-12*s)},{f(Y+4)} q{f(4*s)},-6 {f(8*s)},0 t{f(8*s)},0 t{f(8*s)},0" fill="none" '
                f'stroke="{pal["mouth"]}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>')
    if kind == 'flat':
        return (f'<path d="M{f(X-8*s)},{f(Y+3)} L{f(X+8*s)},{f(Y+3)}" stroke="{pal["mouth"]}" stroke-width="4.2" '
                f'stroke-linecap="round"/>')
    return ''


# ------------------------------------------------------------------ limbs
ARM_Y, ARM_AL, ARM_L = 310, 74, 52

def arm_svg(A, H, col, w0=30, w1=36, bend=1):
    """short, chubby mitten arm: a tapered bean from the shoulder to a round hand, slightly bent."""
    (ax, ay), (hx, hy) = A, H
    dx, dy = hx - ax, hy - ay
    L = math.hypot(dx, dy) or 1
    tx, ty = dx / L, dy / L
    nx, ny = -ty, tx
    mx, my = (ax + hx) / 2 + nx * 6 * bend, (ay + hy) / 2 + ny * 6 * bend
    spine = [_cub((ax, ay), ((ax + mx) / 2, (ay + my) / 2), ((mx + hx) / 2, (my + hy) / 2), (hx, hy), i / 20) for i in range(21)]
    N = normals(spine)
    W = [w0 + (w1 - w0) * (i / 20) ** 1.5 for i in range(21)]
    left = [(x + n[2] * w / 2, y + n[3] * w / 2) for (x, y), n, w in zip(spine, N, W)]
    right = [(x - n[2] * w / 2, y - n[3] * w / 2) for (x, y), n, w in zip(spine, N, W)]
    t2 = N[-1]
    a0 = math.atan2(t2[3], t2[2])
    cap_h = [(hx + cos(a0 - math.pi * k / 16) * w1 / 2, hy + sin(a0 - math.pi * k / 16) * w1 / 2) for k in range(17)]
    t1 = N[0]
    b0 = math.atan2(-t1[3], -t1[2])
    cap_a = [(ax + cos(b0 - math.pi * k / 16) * w0 / 2, ay + sin(b0 - math.pi * k / 16) * w0 / 2) for k in range(17)]
    return f'<path d="{poly(left + cap_h + right[::-1] + cap_a)}" fill="{col}"/>'


# ------------------------------------------------------------------ props and extras
def bead_svg(x, y, r, col, li):
    return (f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{col}"/>'
            f'<ellipse cx="{f(x - r*0.32)}" cy="{f(y - r*0.36)}" rx="{f(r*0.34)}" ry="{f(r*0.24)}" fill="{li}"/>')

def cuff_svg(x, y, w, ang, col, li, dk):
    h = w * 0.62
    return (f'<g transform="rotate({f(ang)} {f(x)} {f(y)})">'
            f'<rect x="{f(x - w/2)}" y="{f(y - h/2)}" width="{f(w)}" height="{f(h)}" rx="{f(h*0.28)}" fill="{col}"/>'
            f'<rect x="{f(x - w/2)}" y="{f(y - h/2 + h*0.14)}" width="{f(w)}" height="{f(h*0.2)}" fill="{li}"/>'
            f'<rect x="{f(x - w/2)}" y="{f(y + h/2 - h*0.22)}" width="{f(w)}" height="{f(h*0.12)}" fill="{dk}"/></g>')

def sparkle(x, y, s, col):
    return (f'<path d="M{f(x)},{f(y-s)} Q{f(x+s*0.16)},{f(y-s*0.16)} {f(x+s)},{f(y)} Q{f(x+s*0.16)},{f(y+s*0.16)} {f(x)},{f(y+s)} '
            f'Q{f(x-s*0.16)},{f(y+s*0.16)} {f(x-s)},{f(y)} Q{f(x-s*0.16)},{f(y-s*0.16)} {f(x)},{f(y-s)}Z" fill="{col}"/>')

def heart(x, y, s, col):
    return (f'<path d="M{f(x)},{f(y+s*0.9)} C{f(x-s*1.4)},{f(y)} {f(x-s*0.9)},{f(y-s*1.1)} {f(x)},{f(y-s*0.35)} '
            f'C{f(x+s*0.9)},{f(y-s*1.1)} {f(x+s*1.4)},{f(y)} {f(x)},{f(y+s*0.9)}Z" fill="{col}"/>')

def zee(x, y, s, col):
    return (f'<path d="M{f(x-s/2)},{f(y-s/2)} L{f(x+s/2)},{f(y-s/2)} L{f(x-s/2)},{f(y+s/2)} L{f(x+s/2)},{f(y+s/2)}" fill="none" '
            f'stroke="{col}" stroke-width="{f(s*0.2)}" stroke-linecap="round" stroke-linejoin="round"/>')

def drop(x, y, s, col):
    return (f'<path d="M{f(x)},{f(y-s)} C{f(x+s*0.2)},{f(y-s*0.4)} {f(x+s*0.62)},{f(y)} {f(x+s*0.62)},{f(y+s*0.32)} '
            f'A{f(s*0.62)},{f(s*0.62)} 0 0 1 {f(x-s*0.62)},{f(y+s*0.32)} C{f(x-s*0.62)},{f(y)} {f(x-s*0.2)},{f(y-s*0.4)} {f(x)},{f(y-s)}Z" fill="{col}"/>')


# ------------------------------------------------------------------ the character
DEFAULT = dict(
    yaw=0, eyes='open', look=(0, 0), lid=0.0, brow_raise=0.0, brow_tilt=0.0, brows=True,
    mouth='smile', blush=True, arms=('lap', 'lap'), flare=0.0,
    sx=1.0, sy=1.0, rot=0.0, dy=0.0, shadow=1.0, extras=(), outfit=None, feet=True,
)
EYE_Y, EYE_AL, MOUTH_Y, BROW_DY = 256, 15.5, 293, -33

ACC_DEFAULT = {'cuff': (PAL['gold'], PAL['gold_li'], PAL['gold_dk']),
               'L': (PAL['wood'], PAL['wood_li']), 'R': (PAL['gold'], PAL['gold_li'])}
ARM_TARGETS = {  # hand position (dx from the centre, y) for the front view; reach stays short (plush arms)
    'lap': (74, 354), 'cheek': (84, 296), 'hip': (150, 350),
}
ARM_PRESETS = {  # screen angle in degrees for the screen-right arm (0 = right, 90 = down); mirrored for the left
    'rest': 80, 'out': 18, 'up': -48, 'wave': -62, 'high': -82,
}


def character(**kw):
    o = dict(DEFAULT)
    o.update(kw)
    pal = dict(PAL)
    outfit = OUTFITS.get(o['outfit']) if o['outfit'] else None
    if outfit:
        pal.update(outfit.get('pal', {}))
    v = View(o['yaw'])
    back, body, front_hair, face, front_braids, front_arms, extras_front = [], [], [], [], [], [], []

    # --- hair: cornrows + loose braids, split into runs in front of / behind the body
    braids = []
    for side in (-1, 1):
        P, Wd, H = front3d(side, o['flare'])
        braids.append((side, 0, [v.p(p) for p in P], Wd, H))
        for i, (psi, u_end, hang, drift) in enumerate(ROWS):
            P, Wd, H = row3d(psi, u_end, side, hang, drift, o['flare'])
            braids.append((side, i + 1, [v.p(p) for p in P], Wd, H))
    runs = []
    for side, i, Q, Wd, H in braids:
        cur, curw, curf, zs = [], [], None, []
        for (X, Y, Z), w, h in zip(Q, Wd, H):
            zs.append(Z)
            # foreshorten cornrows near the silhouette
            r_here = math.hypot(X - CX, Z) or 1
            fz = 0.72 + 0.28 * max(0, Z / r_here) ** 0.7 if not h else 1.0
            fr = (Z >= -2, h)
            if curf is None or fr == curf:
                cur.append((X, Y)); curw.append(w * fz)
            else:
                cur.append((X, Y)); curw.append(w * fz)
                runs.append((curf, side, i, cur, curw, zs[:] or [0]))
                cur, curw, zs = [(X, Y)], [w * fz], [Z]
            curf = fr
        runs.append((curf, side, i, cur, curw, zs[:] or [0]))
        # tip position for accessories
    tips = {(s, i): (Q[-1], Q[-8], H[-1]) for s, i, Q, Wd, H in braids}

    def run_svg(fr, side, i, pts, ws, is_last):
        nm = ('Mechinha' if i == 0 else f'Fileira {i}') + (' · esquerda' if side == -1 else ' · direita') + (' · solta' if fr[1] else '')
        clip = head_clip() if (FIGMA and not fr[1]) else None
        return braid2d(pts, ws, parity=i % 2, tip=is_last, pal=pal, clip=clip, name=nm)

    # mark which run is the last of its braid (tip)
    last_idx = {}
    for k, r in enumerate(runs):
        last_idx[(r[1], r[2])] = k
    def avgz(r):
        return 0
    hid = f'head{int(o["yaw"])}{abs(hash(str(o.get("outfit"))+str(o["flare"])))%9999}'
    clip_def = (f'<clipPath id="{hid}"><path d="{BODY}" transform="translate(200 262) scale(1.035) translate(-200 -262)"/></clipPath>')
    for k, ((front, hanging), side, i, pts, ws, zs) in enumerate([(r[0], *r[1:]) for r in runs]):
        svg = run_svg((front, hanging), side, i, pts, ws, last_idx[(side, i)] == k)
        if not hanging and not FIGMA:
            svg = f'<g clip-path="url(#{hid})">{svg}</g>'   # rows lie on the head: the head keeps its own outline
        zm = sum(zs) / len(zs) + (1000 if i == 0 else 0) + (0 if hanging else -400)
        (front_braids if front else back).append((zm, svg))
    back.sort(key=lambda t: t[0])
    front_braids.sort(key=lambda t: t[0])

    # --- accessories: the signature is one cuff + a bead on the front-left braid and a bead on the front-right one.
    # Campaigns change only their colours (and may add beads on the second braids): the bead is the campaign slot.
    acc = []
    spec = dict(ACC_DEFAULT)
    if outfit and 'acc' in outfit:
        spec.update(outfit['acc'])
    for side in (-1, 1):
        for i in (0, len(ROWS)):
            key = ('L' if side == -1 else 'R') + ('' if i == 0 else '1')
            if key not in spec or spec[key] is None:
                continue
            (X, Y, Z), (X2, Y2, _), hang = tips[(side, i)]
            if Z < 0:
                continue
            ang = math.degrees(math.atan2(Y - Y2, X - X2)) - 90
            if i == 0 and side == -1 and spec.get('cuff'):
                bx = X - (X - X2) * (60 / max(1, Y - Y2)) if Y != Y2 else X
                c = spec['cuff']
                acc.append(cuff_svg(bx, Y - 60, W_HANG + 4, ang, c[0], c[1], c[2]))
            col, li = spec[key]
            acc.append(bead_svg(X, Y - 2, 12.5 if i == 0 else 11, col, li))

    # --- arms
    arms_back, arms_front, arms_under, hands = [], [], [], []
    for k, side in enumerate((-1, 1)):
        al = side * ARM_AL
        A3 = surf(ARM_Y, al, -10)
        AX, AY, AZ = v.p(A3)
        spec = o['arms'][k]
        if isinstance(spec, tuple):
            HX, HY = spec
        elif spec in ARM_TARGETS and abs(o['yaw']) < 1:
            dx, dyy = ARM_TARGETS[spec]
            HX, HY = CX + side * dx, dyy
        else:
            a = ARM_PRESETS.get(spec, 72)
            sdir = math.copysign(1, AX - CX) if abs(AX - CX) > 20 else 0
            if sdir == 0:
                ang = rad(90)
                HX, HY = AX + cos(ang) * ARM_L, AY + sin(ang) * ARM_L
            else:
                ang = rad(a)
                HX, HY = AX + sdir * cos(ang) * ARM_L, AY + sin(ang) * ARM_L
        hands.append((HX, HY))
        svg = arm_svg((AX, AY), (HX, HY), pal['limb'])
        if AZ < 0:
            arms_back.append(svg)
        elif abs(HX - CX) < 112 and HY > 300 and abs(o['yaw']) < 1:
            arms_under.append(svg)   # resting hands: the loose braids fall over the shoulders
        else:
            arms_front.append(svg)

    o['_hands'] = hands
    # --- feet (always tucked behind the body)
    feet = []
    if o['feet']:
        for side in (-1, 1):
            al = side * 30
            X, Y, Z = v.p((56 * sin(rad(al)), 368, 56 * cos(rad(al))))
            rx = 25 * (0.55 + 0.45 * abs(cos(rad(al - o['yaw']))) ** 0.5)
            feet.append((Z, f'<ellipse cx="{f(X)}" cy="{f(Y+6)}" rx="{f(rx)}" ry="15" fill="{pal["foot"]}"/>'))
        feet.sort()

    # --- face
    for side in (-1, 1):
        al = side * EYE_AL
        fc = v.facing(al)
        if fc <= 0.12:
            continue
        X, Y, Z = v.p(surf(EYE_Y, al, 1))
        sx = fc ** 0.8
        face.append(eye_svg(X, Y, sx, o['eyes'], o['look'], o['lid'], pal, uid=f'lid{side}{int(o["yaw"])}'))
        if o['brows']:
            br = o['brow_raise'][0 if side == -1 else 1] if isinstance(o['brow_raise'], tuple) else o['brow_raise']
            face.append(brow_svg(X + o['look'][0] * 0.3, Y + BROW_DY + o['look'][1] * 0.25, sx, side, br, o['brow_tilt'], pal))
        if o['blush']:
            bx, by, _ = v.p(surf(EYE_Y + 30, side * 33, 1))
            bs = v.facing(side * 33)
            if bs > 0.2:
                if outfit and 'cheek' in outfit:
                    face.append(outfit['cheek'](bx, by, bs, side))
                else:
                    face.append(f'<ellipse cx="{f(bx)}" cy="{f(by)}" rx="{f(15*bs**0.8)}" ry="8" fill="{pal["blush"]}"/>')
    mf = v.facing(0)
    if mf > 0.25:
        X, Y, _ = v.p(surf(MOUTH_Y, 0, 1))
        face.append(mouth_svg(X, Y, mf ** 0.8, o['mouth'], pal))

    # --- body (flat + one flat shade shape low on the right)
    shade = (f'<clipPath id="bc{int(o["yaw"])}"><path d="{BODY}"/></clipPath>'
             f'<path clip-path="url(#bc{int(o["yaw"])})" d="M360,250 C360,330 300,382 200,382 C140,382 92,366 70,340 '
             f'C120,358 170,362 214,356 C290,346 336,312 360,250Z" fill="{pal["shade"]}"/>')
    if FIGMA:
        sh_d = ('M360,250 C360,330 300,382 200,382 C140,382 92,366 70,340 C120,358 170,362 214,356 C290,346 336,312 360,250Z')
        shade = f'<path id="Sombra" d="{geom_d(path_poly(sh_d).intersection(path_poly(BODY, 24)))}" fill="{pal["shade"]}"/>'
    body = [f'<path id="Feltro" d="{BODY}" fill="{pal["felt"]}"/>', shade]

    cap = f'<path d="{cap_path(v, 0.0)}" fill="{pal["scalp"]}"/>'
    # centre part: visible stretch of the meridian
    part = []
    for w in lin(-hairline(0) + 1, hairline(180) - 1, 90):
        th, al = abs(w), (0 if w < 0 else 180)
        X, Y, Z = v.p(sph(th, al, 1.5))
        if Z > 8:
            part.append((X, Y))
    part_svg = ''  # the centre part is the scalp showing between the two first rows

    ex = o['extras']
    pre, post = [], []
    for e in ex:
        (pre if getattr(e, 'behind', False) else post).append(e)

    # --- outfit layers
    out_back = outfit['back'](v, o) if outfit and 'back' in outfit else ''
    out_body = outfit['body'](v, o) if outfit and 'body' in outfit else ''
    out_head = outfit['head'](v, o) if outfit and 'head' in outfit else ''
    out_front = outfit['front'](v, o) if outfit and 'front' in outfit else ''

    # ground shadow (flat, scales with the jump)
    sh = o['shadow']
    ground = f'<ellipse cx="200" cy="384" rx="{f(150*sh)}" ry="{f(13*sh)}" fill="{pal["ground"]}" opacity=".14"/>'

    rig = (f'<g id="rig" transform="translate(0 {f(o["dy"])}) rotate({f(o["rot"])} 200 372) '
           f'translate(200 372) scale({f(o["sx"])} {f(o["sy"])}) translate(-200 -372)">'
           f'<g id="back">{out_back}{"".join(s for _, s in feet)}{"".join(arms_back)}{"".join(s for _, s in back)}</g>'
           f'<g id="body">{"".join(body)}{out_body}</g>'
           f'<g id="hair-cap">{"" if FIGMA else clip_def}{cap}{part_svg}</g>'
           f'<g id="face">{"".join(face)}</g>'
           f'<g id="arms-under">{"".join(arms_under)}</g>'
           f'<g id="braids">{"".join(s for _, s in front_braids)}<g id="beads">{"".join(acc)}</g></g>'
           f'<g id="headwear">{out_head}</g>'
           f'<g id="arms">{"".join(arms_front)}</g>'
           f'<g id="held">{out_front}</g>'
           f'</g>')
    return ground + rig, post


def svg_doc(inner, extras='', vb='-40 -50 480 470'):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">'
            f'{inner}{extras}</svg>')


# ------------------------------------------------------------------ extras (screen space, around the character)
CREAM, GOLD, TERRA_LI, WOOD = '#FFF3E4', '#E9B33B', '#F08A55', '#9C5E36'

def confetti(seed, cols, n=26, box=(-20, -40, 420, 250), avoid=(200, 250, 175)):
    import random
    rnd = random.Random(seed)
    o = []
    while len(o) < n:
        x, y = rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3])
        if math.hypot(x - avoid[0], (y - avoid[1]) * 0.9) < avoid[2]:
            continue
        c = rnd.choice(cols)
        r = rnd.uniform(-60, 60)
        k = rnd.random()
        if k < 0.45:
            o.append(f'<rect x="{f(x-6)}" y="{f(y-3.5)}" width="12" height="7" rx="2" fill="{c}" transform="rotate({f(r)} {f(x)} {f(y)})"/>')
        elif k < 0.75:
            o.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rnd.uniform(3.5,5.5))}" fill="{c}"/>')
        else:
            o.append(f'<path d="M{f(x-8)},{f(y)} q4,-7 8,0 t8,0" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" '
                     f'transform="rotate({f(r)} {f(x)} {f(y)})"/>')
    return ''.join(o)

def thought(x, y):
    return (f'<circle cx="{f(x)}" cy="{f(y)}" r="5" fill="{CREAM}" stroke="#E7D3BD" stroke-width="2"/>'
            f'<circle cx="{f(x+14)}" cy="{f(y-16)}" r="8" fill="{CREAM}" stroke="#E7D3BD" stroke-width="2"/>'
            f'<ellipse cx="{f(x+48)}" cy="{f(y-48)}" rx="34" ry="24" fill="{CREAM}" stroke="#E7D3BD" stroke-width="2"/>'
            + ''.join(f'<circle cx="{f(x+34+14*i)}" cy="{f(y-48)}" r="4.5" fill="#B47A55"/>' for i in range(3)))

def bang(x, y, col=GOLD):
    return (f'<rect x="{f(x-6)}" y="{f(y-30)}" width="12" height="30" rx="6" fill="{col}"/>'
            f'<circle cx="{f(x)}" cy="{f(y+13)}" r="6.5" fill="{col}"/>')

def wave_lines(x, y, col='#E4B48C'):
    return ''.join(f'<path d="M{f(x+8*i)},{f(y-10-8*i)} q{f(8+4*i)},{f(-6-3*i)} {f(14+6*i)},{f(4)}" fill="none" stroke="{col}" '
                   f'stroke-width="4" stroke-linecap="round"/>' for i in range(2))

def ball(x, y, r=26):
    p = []
    for k in range(5):
        a = rad(-90 + 72 * k)
        p.append((x + cos(a) * r * 0.36, y + sin(a) * r * 0.36))
    patches = [f'<path d="{poly(p)}" fill="#2A1A14"/>']
    for k in range(5):
        a = rad(-90 + 72 * k + 36)
        cx_, cy_ = x + cos(a) * r * 0.98, y + sin(a) * r * 0.98
        q = [(cx_ + cos(a + rad(72*j)) * r * 0.3, cy_ + sin(a + rad(72*j)) * r * 0.3) for j in range(5)]
        patches.append(f'<path d="{poly(q)}" fill="#2A1A14"/>')
    uid = f'ball{int(x)}{int(y)}'
    return (f'<clipPath id="{uid}"><circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}"/></clipPath>'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#FFFDF8"/><g clip-path="url(#{uid})">{"".join(patches)}</g>'
            f'<path d="M{f(x-r)},{f(y)} A{f(r)},{f(r)} 0 0 0 {f(x+r)},{f(y)} A{f(r)},{f(r*0.8)} 0 0 1 {f(x-r)},{f(y)}Z" fill="#000" opacity=".07"/>')

def gift(x, y, w=58, h=46):
    return (f'<rect x="{f(x-w/2)}" y="{f(y-h/2)}" width="{f(w)}" height="{f(h)}" rx="6" fill="#1F7A4D"/>'
            f'<rect x="{f(x-w/2-3)}" y="{f(y-h/2-10)}" width="{f(w+6)}" height="14" rx="5" fill="#25935C"/>'
            f'<rect x="{f(x-6)}" y="{f(y-h/2-10)}" width="12" height="{f(h+10)}" fill="{GOLD}"/>'
            f'<path d="M{f(x)},{f(y-h/2-10)} C{f(x-24)},{f(y-h/2-34)} {f(x-30)},{f(y-h/2-8)} {f(x)},{f(y-h/2-10)}Z" fill="{GOLD}"/>'
            f'<path d="M{f(x)},{f(y-h/2-10)} C{f(x+24)},{f(y-h/2-34)} {f(x+30)},{f(y-h/2-8)} {f(x)},{f(y-h/2-10)}Z" fill="{GOLD}"/>'
            f'<circle cx="{f(x)}" cy="{f(y-h/2-10)}" r="6" fill="#C98F1F"/>')

def feather(x, y, ang, L, col, vein):
    a = rad(ang)
    tx, ty = cos(a), sin(a)
    nx, ny = -ty, tx
    tip = (x + tx * L, y + ty * L)
    w = L * 0.22
    d = (f'M{f(x)},{f(y)} C{f(x + nx*w + tx*L*0.3)},{f(y + ny*w + ty*L*0.3)} {f(tip[0] + nx*w*0.6 - tx*L*0.12)},{f(tip[1] + ny*w*0.6 - ty*L*0.12)} {f(tip[0])},{f(tip[1])} '
         f'C{f(tip[0] - nx*w*0.6 - tx*L*0.12)},{f(tip[1] - ny*w*0.6 - ty*L*0.12)} {f(x - nx*w + tx*L*0.3)},{f(y - ny*w + ty*L*0.3)} {f(x)},{f(y)}Z')
    return (f'<path d="{d}" fill="{col}"/>'
            f'<path d="M{f(x)},{f(y)} Q{f(x + tx*L*0.5 + nx*2)},{f(y + ty*L*0.5 + ny*2)} {f(tip[0] - tx*6)},{f(tip[1] - ty*6)}" fill="none" '
            f'stroke="{vein}" stroke-width="2.4" stroke-linecap="round"/>')


# ------------------------------------------------------------------ outfits (campaign layer)
GREEN, YELLOW, BLUE = '#1E9A55', '#F6C744', '#2457B8'
PINK, TEAL, RED = '#EE5A86', '#1FA79A', '#D2343F'

def _copa_cheek(x, y, s, side):
    return (f'<rect x="{f(x-12*s)}" y="{f(y-9)}" width="{f(24*s)}" height="7" rx="3.5" fill="{GREEN}"/>'
            f'<rect x="{f(x-12*s)}" y="{f(y+1)}" width="{f(24*s)}" height="7" rx="3.5" fill="{YELLOW}"/>')

def _carnaval_cheek(x, y, s, side):
    return (sparkle(x - 4 * side, y - 2, 9, GOLD) + f'<circle cx="{f(x+9*side)}" cy="{f(y+6)}" r="3" fill="{PINK}"/>'
            f'<circle cx="{f(x+2*side)}" cy="{f(y+10)}" r="2.4" fill="{TEAL}"/>')

def _carnaval_head(v, o):
    # sequinned band over the crown + a fan of feathers
    band = []
    pts = []
    for i in range(21):
        al = -58 + 116 * i / 20
        X, Y, Z = v.p(sph(30 + 0 * al, al, 9))
        pts.append((X, Y))
    band.append(f'<path d="{line(pts)}" fill="none" stroke="{GOLD}" stroke-width="12" stroke-linecap="round"/>')
    band.append(''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="3" fill="#FFF1B8"/>' for x, y in pts[1::3]))
    fe = []
    cols = [(TEAL, '#147A70'), (PINK, '#C23A66'), (GOLD, '#B98019'), (PINK, '#C23A66'), (TEAL, '#147A70')]
    for k, ang in enumerate((-138, -114, -90, -66, -42)):
        bx = 200 + (ang + 90) * 0.9
        by = 100 + abs(ang + 90) * 0.18
        L = 92 if k == 2 else (80 if k in (1, 3) else 66)
        fe.append(feather(bx, by, ang, L, *cols[k]))
    jewel = f'<circle cx="200" cy="101" r="11" fill="{PINK}"/><circle cx="197" cy="97" r="3.6" fill="#FFD3E1"/>'
    return ''.join(fe) + ''.join(band) + jewel

def _natal_head(v, o):
    # small Santa hat on the crown, tilted to the right; the brim is a ring on the head seen a little from above
    def ring(al, lift):
        th = 36 + 12 * cos(rad(al)) + 9 * sin(rad(al))
        return v.p(sph(th, al, lift))[:2]
    als = lin(-96, 96, 41)
    bot = [ring(a, 7) for a in als]
    top = [ring(a, 24) for a in als[::-1]]
    (lx, ly), (rx_, ry_) = top[-1], top[0]
    tip = (rx_ + 52, ry_ + 6)
    body = (f'M{f(rx_)},{f(ry_)} ' + ' '.join(f'L{f(x)},{f(y)}' for x, y in top[1:]) +
            f' C{f(lx + 8)},{f(ly - 70)} {f(186)},{f(ly - 98)} {f(240)},{f(ly - 92)} '
            f'C{f(292)},{f(ly - 86)} {f(tip[0] - 4)},{f(tip[1] - 46)} {f(tip[0])},{f(tip[1])} '
            f'C{f(tip[0] - 16)},{f(tip[1] - 22)} {f(rx_ + 10)},{f(ry_ - 30)} {f(rx_)},{f(ry_)}Z')
    fold = (f'M{f(240)},{f(ly - 92)} C{f(292)},{f(ly - 86)} {f(tip[0] - 4)},{f(tip[1] - 46)} {f(tip[0])},{f(tip[1])} '
            f'C{f(tip[0] - 20)},{f(tip[1] - 34)} {f(286)},{f(ly - 70)} {f(240)},{f(ly - 92)}Z')
    return (f'<path d="{body}" fill="{RED}"/><path d="{fold}" fill="#A51F2B"/>'
            f'<path d="{poly(bot + top)}" fill="#FFF6EC" stroke="#FFF6EC" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="{line(bot)}" fill="none" stroke="#EBDCCB" stroke-width="5" stroke-linecap="round"/>'
            f'<circle cx="{f(tip[0])}" cy="{f(tip[1] + 4)}" r="16" fill="#FFF6EC"/>'
            f'<path d="M{f(tip[0]-14)},{f(tip[1]+10)} A16,16 0 0 0 {f(tip[0]+15)},{f(tip[1]+8)} A16,11 0 0 1 {f(tip[0]-14)},{f(tip[1]+10)}Z" fill="#EBDCCB"/>')

def _copa_held(v, o):
    hx, hy = o['_hands'][1]
    return ball(hx + 4, hy - 30, 30)

def _natal_held(v, o):
    hx, hy = o['_hands'][1]
    return gift(hx + 6, hy - 36, 60, 46)

OUTFITS = {
    'copa': dict(acc={'cuff': (GREEN, '#3FC07A', '#14713D'), 'L': (YELLOW, '#FFE79A'), 'R': (YELLOW, '#FFE79A'),
                      'L1': (GREEN, '#3FC07A'), 'R1': (GREEN, '#3FC07A')},
                 cheek=_copa_cheek, front=_copa_held),
    'carnaval': dict(acc={'cuff': (GOLD, '#F8D978', '#B98019'), 'L': (PINK, '#FFB3C9'), 'R': (TEAL, '#7FDCD2'),
                          'L1': (TEAL, '#7FDCD2'), 'R1': (GOLD, '#F8D978')},
                     cheek=_carnaval_cheek, head=_carnaval_head),
    'natal': dict(acc={'cuff': (GOLD, '#F8D978', '#B98019'), 'L': (RED, '#F08A90'), 'R': ('#1F7A4D', '#5BBE8A')},
                  head=_natal_head, front=_natal_held),
}


def render(name, fx='', **kw):
    inner, _ = character(**kw)
    if FIGMA and fx:
        fx = f'<g id="Efeitos">{fx}</g>'
    return svg_doc(inner, fx)


POSES = {
    # turnaround
    'turn-0': dict(yaw=0),
    'turn-35': dict(yaw=35),
    'turn-90': dict(yaw=90),
    'turn-180': dict(yaw=180),
    # the eight states
    'neutra': dict(),
    'oi': dict(arms=('lap', 'wave'), mouth='open', rot=-4, brow_raise=3,
               fx=wave_lines(330, 196)),
    'pensando': dict(arms=('lap', 'cheek'), look=(7, -7), brow_raise=(-1, 6), mouth='soft', rot=3,
                     fx=thought(318, 120)),
    'avisando': dict(arms=('lap', 'high'), eyes='wide', brow_raise=7, mouth='o', fx=bang(352, 112)),
    'comemorando': dict(arms=('up', 'up'), eyes='happy', mouth='open', dy=-30, sx=0.96, sy=1.05, flare=0.7, shadow=0.72,
                        brow_raise=6, fx=confetti(3, [GOLD, TERRA_LI, CREAM, '#7A4A34'])),
    'cuidando': dict(arms=('cheek', 'cheek'), eyes='closed', mouth='soft', rot=5, brow_tilt=0.6,
                     fx=heart(318, 132, 15, '#E2563C') + heart(346, 98, 10, '#F08A55')),
    'ops': dict(arms=('lap', 'cheek'), lid=0.28, look=(0, 3), brow_tilt=1.1, brow_raise=2, mouth='wavy', rot=-2,
                fx=drop(306, 184, 13, '#9FD3EE')),
    'dormindo': dict(eyes='closed', mouth='o', rot=5, sx=1.03, sy=0.97, brow_raise=-2,
                     fx=zee(300, 150, 20, '#B47A55') + zee(330, 112, 15, '#B47A55') + zee(352, 82, 11, '#B47A55')),
    # the campaign layer
    'copa': dict(outfit='copa', arms=('up', 'high'), eyes='happy', mouth='open', dy=-24, sx=0.97, sy=1.04, flare=0.5,
                 shadow=0.78, brow_raise=6, fx=confetti(7, [GREEN, YELLOW, BLUE, '#FFFFFF'], n=22)),
    'carnaval': dict(outfit='carnaval', arms=('up', 'wave'), eyes='happy', mouth='open', rot=-6, brow_raise=5,
                     fx=confetti(11, [PINK, TEAL, GOLD, '#8E5BD0'], n=30)),
    'natal': dict(outfit='natal', arms=('lap', 'out'), mouth='smile', rot=-3, brow_raise=2,
                  fx=''.join(sparkle(x, y, s, GOLD) for x, y, s in ((60, 120, 12), (346, 210, 9), (40, 238, 8)))),
}

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), 'svg')
    FIGMA = len(sys.argv) > 2 and sys.argv[2] == 'figma'
    os.makedirs(out, exist_ok=True)
    for k, p in POSES.items():
        p = dict(p)
        fx = p.pop('fx', '')
        doc = render(k, fx, **p)
        if FIGMA:
            for a, b in FIGMA_NAMES.items():
                doc = doc.replace(f'<g id="{a}"', f'<g id="{b}"')
            doc = doc.replace('<ellipse cx="200" cy="384"', '<ellipse id="Sombra no chão" cx="200" cy="384"', 1)
        with open(os.path.join(out, f'{k}.svg'), 'w') as fh:
            fh.write(doc)
    print('ok', len(POSES))
