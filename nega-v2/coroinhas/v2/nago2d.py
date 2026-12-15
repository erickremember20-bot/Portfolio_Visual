"""Coroinha Nagô 2D v2: three routes for braids + beads, with a painted (Pixar-level) finish.
usage: python3 nago2d.py OUTDIR   -> rota-a.svg, rota-b.svg, rota-c.svg
Everything is one layered SVG per route: each part sits in its own <g id> so it can be animated later
(body, hair-back, hair-front, brows, eyes, lids, mouth, cheeks, beads-l, beads-r)."""
import math, sys, os

O = sys.argv[1] if len(sys.argv) > 1 else 'out'

# ---------------------------------------------------------------- palette
SKIN, SKIN_SH, SKIN_LI = '#D3602A', '#8E3A14', '#F49A62'
HAIR, HAIR_DK, HAIR_LI, HAIR_SPEC = '#2A150C', '#110604', '#6A3A24', '#B57A58'
EYE = '#1C0B05'
BEADS = {  # base, light, dark
    'woodL': ('#C68A52', '#F0C48F', '#7E4A22'),
    'woodD': ('#5E2F17', '#9A5A34', '#2A1006'),
    'cream': ('#EFE2CC', '#FFFFFF', '#B9A27E'),
    'pearl': ('#F5F0E8', '#FFFFFF', '#C9BBA8'),
    'gold':  ('#E2A23E', '#FFE6A6', '#9A5E16'),
}

BODY = 'M200,64 C292,64 346,150 352,258 C358,356 300,412 200,412 C100,412 42,356 48,258 C54,150 108,64 200,64Z'

# ---------------------------------------------------------------- geometry helpers
def bez(p0, p1, p2, p3, n=120):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
                    u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
    return out

def resample(pts, step):
    out, d, walked = [pts[0]], step, 0.0
    for a, b in zip(pts, pts[1:]):
        sl = math.dist(a, b)
        while sl > 0 and walked + sl >= d:
            t = (d - walked) / sl; out.append((a[0] + (b[0]-a[0])*t, a[1] + (b[1]-a[1])*t)); d += step
        walked += sl
    return out

def frame(S, i):
    (x0, y0), (x1, y1) = S[max(i-1, 0)], S[min(i+1, len(S)-1)]
    a = math.atan2(y1-y0, x1-x0); return math.cos(a), math.sin(a), a

def taper(pts, w0, w1, col, op=1):
    """filled tapering stroke (baby hair, lashes, brows)."""
    L, R, n = [], [], len(pts)
    for i, (x, y) in enumerate(pts):
        ux, uy, _ = frame(pts, i); nx, ny = -uy, ux; w = (w0 + (w1 - w0) * i / (n-1)) / 2
        L.append((x + nx*w, y + ny*w)); R.append((x - nx*w, y - ny*w))
    P = L + R[::-1]
    return f'<path d="M{" L".join(f"{x:.1f},{y:.1f}" for x, y in P)}Z" fill="{col}" opacity="{op}"/>'

def catmull(P, n=16):
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]
        for k in range(n):
            t = k / n; t2, t3 = t*t, t*t*t
            out.append(tuple(0.5*((2*p1[j]) + (-p0[j]+p2[j])*t + (2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2 + (-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in (0, 1)))
    out.append(P[-1]); return out

# ---------------------------------------------------------------- the plait: chained, alternating lobes (how a braid is drawn by hand)
def plait(pts, w, grow=None, light=(-0.6, -0.8)):
    """pts: centre line from the braid's root to its end. Lobes alternate left/right and point back to the root,
    each with its own form shading and a specular tick, so the row reads as three strands woven."""
    S = resample(pts, w * 0.34)
    base, lobes = [], []
    n = len(S)
    for i in range(n):
        x, y = S[i]; ux, uy, a = frame(S, i); nx, ny = -uy, ux
        s = 1 if i % 2 else -1
        g = grow(i / max(1, n-1)) if grow else 1
        W = w * g
        cx, cy = x + nx * s * W * 0.13, y + ny * s * W * 0.13
        ang = math.degrees(a) + s * 34
        rx, ry = W * 0.34, W * 0.2
        # lobe light: how much this lobe faces the key light
        lit = 0.5 + 0.5 * (-(nx*s) * light[0] - (ny*s) * light[1])
        hx, hy = cx - math.cos(math.radians(ang)) * rx * 0.25 + nx*s*W*0.03, cy - math.sin(math.radians(ang)) * rx * 0.25 + ny*s*W*0.03
        lobes.append(f'<g transform="rotate({ang:.1f} {cx:.1f} {cy:.1f})">'
                     f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#lobe)" stroke="{HAIR_DK}" stroke-width="{max(0.8, W*0.045):.2f}"/>'
                     f'<ellipse cx="{cx - rx*0.22:.1f}" cy="{cy - ry*0.32:.1f}" rx="{rx*0.5:.1f}" ry="{ry*0.24:.1f}" fill="{HAIR_SPEC}" opacity="{0.18 + 0.42*lit:.2f}"/></g>')
        base.append((x, y, W))
    # a dark underlay so lobes never show gaps, plus soft occlusion around the row
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y, _ in base)
    wm = sum(b[2] for b in base) / len(base)
    return (f'<path d="{d}" stroke="#000" stroke-opacity=".28" stroke-width="{wm*1.05:.1f}" fill="none" stroke-linecap="round" filter="url(#soft)"/>'
            f'<path d="{d}" stroke="{HAIR_DK}" stroke-width="{wm*0.56:.1f}" fill="none" stroke-linecap="round"/>' + ''.join(lobes))

# ---------------------------------------------------------------- beads
def bead(x, y, kind, r, ang=0):
    b, l, d = BEADS[kind]
    gid = f'bd-{kind}'
    if kind == 'gold':  # a cuff: short cylinder seen from the front
        return (f'<g transform="rotate({ang:.1f} {x:.1f} {y:.1f})"><rect x="{x-r:.1f}" y="{y-r*0.62:.1f}" width="{2*r:.1f}" height="{r*1.24:.1f}" rx="{r*0.28:.1f}" fill="url(#cuff)"/>'
                f'<rect x="{x-r*0.62:.1f}" y="{y-r*0.5:.1f}" width="{r*0.3:.1f}" height="{r:.1f}" rx="{r*0.12:.1f}" fill="#FFF4D2" opacity=".85"/></g>')
    ry = r * (0.86 if kind.startswith('wood') else 1.0)
    out = (f'<g transform="rotate({ang:.1f} {x:.1f} {y:.1f})">'
           f'<ellipse cx="{x+1.5:.1f}" cy="{y+2.5:.1f}" rx="{r:.1f}" ry="{ry:.1f}" fill="#2A1006" opacity=".28" filter="url(#soft)"/>'
           f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{ry:.1f}" fill="url(#{gid})"/>'
           f'<ellipse cx="{x-r*0.36:.1f}" cy="{y-ry*0.4:.1f}" rx="{r*0.3:.1f}" ry="{ry*0.2:.1f}" fill="#fff" opacity="{0.95 if kind in ("pearl","cream") else 0.7}" transform="rotate(-30 {x-r*0.36:.1f} {y-ry*0.4:.1f})"/>')
    if kind == 'pearl':  # a faint iridescent rim
        out += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r*0.86:.1f}" ry="{ry*0.86:.1f}" fill="none" stroke="#E7C9D8" stroke-width="{r*0.16:.1f}" opacity=".35"/>'
    if kind.startswith('wood'):  # grain rings
        out += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r*0.62:.1f}" ry="{ry*0.98:.1f}" fill="none" stroke="{d}" stroke-width=".9" opacity=".35"/>'
    return out + '</g>'

def bead_string(pts, kinds, sizes=None):
    """beads threaded along the end of a braid path (pts runs downward); returns svg and the tip point."""
    out, S = [], resample(pts, 1.0)
    pos, i = 0.0, 0
    sizes = sizes or [{'woodL': 11, 'woodD': 10, 'cream': 9.5, 'pearl': 8, 'gold': 8.5}[k] for k in kinds]
    for k, r in zip(kinds, sizes):
        pos += r * 0.95
        j = min(len(S)-1, int(pos)); x, y = S[j]; _, _, a = frame(S, j)
        out.append(bead(x, y, k, r, math.degrees(a) - 90))
        pos += r * 0.95 + 1
    j = min(len(S)-1, int(pos)); return ''.join(out), S[j], frame(S, j)[2]

def tuft(x, y, a, w=10):
    """the loose end of a braid below its beads: a small soft brush."""
    out = []
    for k in (-1, 0, 1):
        aa = a + k * 0.32
        P = [(x, y), (x + math.cos(aa)*w*0.7, y + math.sin(aa)*w*0.7), (x + math.cos(aa)*w*1.25 + k*1.5, y + math.sin(aa)*w*1.25)]
        out.append(taper(catmull(P, 6), w*0.42, 0.6, HAIR))
    return ''.join(out)

# ---------------------------------------------------------------- shared defs: gradients, soft blur, lighting
DEFS = f'''<defs>
<filter id="soft" filterUnits="userSpaceOnUse" x="-100" y="-100" width="600" height="700"><feGaussianBlur stdDeviation="2.2"/></filter>
<filter id="blur8" filterUnits="userSpaceOnUse" x="-100" y="-100" width="600" height="700"><feGaussianBlur stdDeviation="8"/></filter>
<filter id="blur18" filterUnits="userSpaceOnUse" x="-100" y="-100" width="600" height="700"><feGaussianBlur stdDeviation="18"/></filter>
<radialGradient id="skin" cx="36%" cy="30%" r="78%"><stop offset="0" stop-color="{SKIN_LI}"/><stop offset=".5" stop-color="{SKIN}"/><stop offset="1" stop-color="#7A2F10"/></radialGradient>
<radialGradient id="scalp" cx="40%" cy="25%" r="80%"><stop offset="0" stop-color="#3E1A0C"/><stop offset="1" stop-color="#1A0904"/></radialGradient>
<radialGradient id="foot" cx="40%" cy="30%" r="80%"><stop offset="0" stop-color="#B9532A"/><stop offset="1" stop-color="#6E2A10"/></radialGradient>
<radialGradient id="lobe" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#55301E"/><stop offset=".55" stop-color="{HAIR}"/><stop offset="1" stop-color="{HAIR_DK}"/></radialGradient>
<radialGradient id="eye" cx="50%" cy="70%" r="70%"><stop offset="0" stop-color="#5B2C15"/><stop offset=".45" stop-color="#2A1108"/><stop offset="1" stop-color="{EYE}"/></radialGradient>
<radialGradient id="blush" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#E9584A" stop-opacity=".62"/><stop offset="1" stop-color="#E9584A" stop-opacity="0"/></radialGradient>
<linearGradient id="cuff" x1="0" x2="1"><stop offset="0" stop-color="#9A5E16"/><stop offset=".3" stop-color="#FFE6A6"/><stop offset=".55" stop-color="#E2A23E"/><stop offset="1" stop-color="#8A520F"/></linearGradient>
<linearGradient id="rimfade" x1="0" x2="1"><stop offset=".55" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>
<mask id="rim"><rect width="400" height="480" fill="url(#rimfade)"/></mask>
<clipPath id="bodyclip"><path d="{BODY}"/></clipPath>
''' + ''.join(f'<radialGradient id="bd-{k}" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="{l}"/><stop offset=".5" stop-color="{b}"/><stop offset="1" stop-color="{d}"/></radialGradient>' for k, (b, l, d) in BEADS.items()) + '</defs>'

# ---------------------------------------------------------------- body (painted: form shadow, bounce, rim light, hair occlusion)
def hairline(x):
    return 170 + ((x - 200) / 150) ** 2 * 46

def body():
    fib = []
    hl = ' L'.join(f'{x},{hairline(x) + 10:.1f}' for x in range(30, 371, 10))
    return f'''<g id="body">
<ellipse cx="200" cy="424" rx="132" ry="13" fill="#3A1A0C" opacity=".16" filter="url(#soft)"/>
<ellipse cx="148" cy="410" rx="31" ry="14.5" fill="url(#foot)"/><ellipse cx="252" cy="410" rx="31" ry="14.5" fill="url(#foot)"/>
<path d="{BODY}" fill="url(#skin)"/>
<g clip-path="url(#bodyclip)">
  {''.join(fib)}
  <ellipse cx="300" cy="330" rx="118" ry="170" fill="#6E2A10" opacity=".34" filter="url(#blur18)"/>
  <ellipse cx="112" cy="392" rx="84" ry="40" fill="#FF9F63" opacity=".30" filter="url(#blur18)"/>
  <path d="{BODY}" fill="none" stroke="#FFC596" stroke-width="9" opacity=".7" mask="url(#rim)" filter="url(#soft)"/>
  <path d="M30,{hairline(30)+10:.1f} L{hl}" fill="none" stroke="#4A1806" stroke-width="22" opacity=".42" filter="url(#blur8)"/>
</g></g>'''

# ---------------------------------------------------------------- face: big eyes with two lights, lashes, soft brows, small smile
def face(mood='oi'):
    o = ['<g id="face">']
    o.append('<g id="cheeks"><ellipse cx="138" cy="266" rx="22" ry="13" fill="url(#blush)"/><ellipse cx="262" cy="266" rx="22" ry="13" fill="url(#blush)"/></g>')
    # brows: thin, gently arched, tapered at the tail
    o.append('<g id="brows">')
    for s, x in ((-1, 166), (1, 234)):
        P = catmull([(x - s*14, 206), (x - s*2, 200), (x + s*12, 203)], 8)
        o.append(taper(P, 4.2, 1.4, '#2A1108', .9))
    o.append('</g><g id="eyes">')
    for s, x in ((-1, 166), (1, 234)):
        o.append(f'<g id="eye-{"l" if s < 0 else "r"}">'
                 f'<ellipse cx="{x}" cy="236" rx="15.5" ry="19.5" fill="url(#eye)"/>'
                 f'<circle cx="{x + 5}" cy="227" r="5.6" fill="#FFF7EE"/><circle cx="{x - 5}" cy="245" r="2.4" fill="#FFF7EE" opacity=".85"/>'
                 # upper lid line, heavier toward the outer corner, and two flicked lashes
                 + taper(catmull([(x - s*15, 230), (x - s*4, 217.5), (x + s*9, 218.5), (x + s*17, 226)], 8), 1.2, 4.4, EYE)
                 + taper(catmull([(x + s*13, 221.5), (x + s*19, 216), (x + s*23, 214.5)], 6), 3.4, 0.6, EYE)
                 + taper(catmull([(x + s*16.5, 226), (x + s*23, 223), (x + s*27, 223.5)], 6), 3.0, 0.6, EYE)
                 + '</g>')
    o.append('</g><g id="mouth">')
    o.append(taper(catmull([(186, 270), (193, 277.5), (200, 279), (207, 277.5), (214, 270)], 6), 3.0, 3.0, '#2A0E06'))
    o.append('<path d="M195,281.5 q5,2.6 10,0" stroke="#F79A72" stroke-width="1.6" fill="none" stroke-linecap="round" opacity=".55"/>')
    o.append('</g></g>')
    return ''.join(o)

# ---------------------------------------------------------------- hair: dense cornrows (the approved look) in curved feed-in rows
def top_y(x):
    t = (x - 200) / 152
    return 64 + 150 * t * t

def cap():
    """the dark mass under the rows: the body's top, a little proud of it so the hair has volume."""
    hl = ' L'.join(f'{x},{hairline(x) + 1:.1f}' for x in range(20, 381, 8))
    return (f'<clipPath id="capclip"><path d="M20,{hairline(20)+1:.1f} L{hl} L380,-20 L20,-20Z"/></clipPath>'
            f'<g clip-path="url(#capclip)"><path d="{BODY}" fill="url(#scalp)" stroke="#3A1408" stroke-width="5" stroke-linejoin="round"/></g>')

def rows(sweep=0.0, xs=None, w=21, crown=None):
    """each row runs from the crown down to its spot on the hairline; sweep bends them into a curve (Fulani-like S)."""
    out = []
    xs = xs or list(range(52, 350, 22))
    for x in xs:
        t = (x - 200) / 140
        x0, y0 = x, hairline(x)
        xt = 200 + (x - 200) * 0.45 if crown is None else crown[0] + (x - 200) * 0.12
        yt = top_y(xt) + 4 if crown is None else crown[1]
        bend = sweep * (1 - abs(t)) * 26
        P = bez((xt, yt), (xt + (x0 - xt) * 0.25 + bend, yt + 40), (x0 + bend * 0.6 + (x0 - 200) * 0.06, y0 - 70), (x0, y0), 100)
        out.append(plait(P, w, grow=lambda u: 0.78 + 0.22 * min(1, u * 2.5) if u < 0.4 else 1.0 - 0.18 * (u - 0.4) / 0.6))
    return ''.join(out)

def hair_light():
    """one soft sheen band across the crown + an overall key/shadow pass, clipped to the hair."""
    return ('<g clip-path="url(#capclip)"><g clip-path="url(#bodyclip)"><path d="M92,150 C120,92 170,74 232,80 C276,86 306,110 322,140" stroke="#C88C68" stroke-width="20" fill="none" opacity=".2" filter="url(#blur8)" style="mix-blend-mode:screen"/>'
            '<ellipse cx="300" cy="170" rx="90" ry="70" fill="#000" opacity=".22" filter="url(#blur18)"/></g></g>')

def baby_hair():
    out = ['<g id="babyhair">']
    for s in (-1, 1):
        cx = 200 + s * 108
        y0 = hairline(cx) + 5
        P = catmull([(cx + s*8, y0 - 2), (cx + s*6, y0 + 10), (cx - s*4, y0 + 18), (cx - s*14, y0 + 14), (cx - s*15, y0 + 6), (cx - s*8, y0 + 3), (cx - s*6, y0 + 9)], 10)
        out.append(taper(P, 3.6, 1.0, HAIR))
        P2 = catmull([(cx + s*18, y0 - 6), (cx + s*17, y0 + 6), (cx + s*10, y0 + 13), (cx + s*2, y0 + 12)], 10)
        out.append(taper(P2, 3.0, 0.8, HAIR))
        P3 = catmull([(cx - s*22, y0 - 3), (cx - s*24, y0 + 5), (cx - s*30, y0 + 8)], 8)
        out.append(taper(P3, 2.6, 0.7, HAIR, .9))
    out.append('</g>')
    return ''.join(out)

def hanging(P, kinds, w=17, cuff=True):
    """a loose braid: plait along P (top to bottom), a gold cuff, the bead string, the tuft."""
    Lpts = bez(*P, 140) if len(P) == 4 else catmull(P, 30)
    S = resample(Lpts, 1.0)
    blen = int(sum({'woodL': 11, 'woodD': 10, 'cream': 9.5, 'pearl': 8, 'gold': 8.5}[k] * 1.9 + 1 for k in kinds))
    cut = max(10, len(S) - blen)
    o = plait(S[:cut + 6], w, grow=lambda u: 0.82 + 0.18 * min(1, u * 4))
    s, tip, a = bead_string(S[cut:], kinds)
    if cuff:
        x, y = S[cut - 4]; _, _, aa = frame(S, cut - 4)
        o += bead(x, y, 'gold', w * 0.55, math.degrees(aa) - 90)
    return o + s + tuft(tip[0], tip[1], a)

# ---------------------------------------------------------------- the three routes
def rota_a():
    """A · Laterais: three loose braids each side fall from behind the head and hug the silhouette like hair on the shoulders."""
    back = []
    for s in (-1, 1):
        for k, (dx, y1, kinds) in enumerate([(0, 336, ['gold', 'woodD', 'cream', 'woodL']), (10, 356, ['woodL', 'pearl', 'woodD']), (20, 372, ['cream', 'woodD', 'pearl', 'woodL'])]):
            x0 = 200 + s * (112 - k * 16)
            P = [(x0, 150), (200 + s * (168 + dx * 0.4), 200), (200 + s * (170 - dx), 280), (200 + s * (160 - dx * 1.4), y1)]
            back.append(hanging(P, kinds, w=16))
    front = cap() + rows(sweep=0.6) + hair_light()
    return ''.join(back), front, ''

def rota_b():
    """B · Coque: every row runs up to a braided bun on the crown; two short tails with beads fall from the bun behind the head."""
    back = []
    for s in (-1, 1):
        P = [(200 + s * 18, 30), (200 + s * 70, 24), (200 + s * 128, 64), (200 + s * 150, 150)]
        back.append(hanging(P, ['gold', 'woodL', 'cream', 'woodD', 'pearl'] if s < 0 else ['gold', 'woodD', 'pearl', 'woodL', 'cream'], w=15))
    front = [cap(), rows(sweep=0.0, crown=(200, 70)), hair_light()]
    # the bun: one braid coiled in a spiral on the crown
    spiral = []
    for i in range(0, 241):
        t = i / 240; a = -math.pi / 2 + t * math.pi * 4.6; r = 34 - 28 * t
        spiral.append((200 + r * math.cos(a), 40 + r * math.sin(a) * 0.8))
    front.append('<ellipse cx="200" cy="64" rx="46" ry="12" fill="#000" opacity=".3" filter="url(#soft)"/>')
    front.append(plait(spiral, 19))
    front.append(bead(200, 70, 'gold', 13, 0))
    return ''.join(back), ''.join(front), ''

def rota_c():
    """C · Moldura: Fulani rows curve around a centre braid; two slim braids fall in front, framing the face, ending in beads."""
    front = [cap(), rows(sweep=-0.9, xs=[x for x in range(52, 350, 22) if abs(x - 200) > 16]), plait(bez((200, 70), (200, 100), (200, 136), (200, 172), 80), 24)]
    front.append(bead(200, 168, 'gold', 13, 0))
    front.append(hair_light())
    over = []
    for s in (-1, 1):
        x0 = 200 + s * 104
        P = [(x0, hairline(x0) - 8), (x0 + s * 8, 236), (x0 + s * 4, 280), (x0 + s * 12, 340)]
        over.append(hanging(P, ['gold', 'woodD', 'cream', 'woodL', 'pearl'] if s < 0 else ['gold', 'woodL', 'pearl', 'woodD', 'cream'], w=14))
    return '', ''.join(front), ''.join(over)

def contour():
    """the body's upper outline from the left side over the top to the right side, as an evenly sampled list."""
    P = bez((48, 258), (54, 150), (108, 64), (200, 64), 200)[:-1] + bez((200, 64), (292, 64), (346, 150), (352, 258), 200)
    return resample(P, 1.0)

def rows_head(n=15, w=21, sweep=0.0, y_side=212, centre_w=None):
    """rows that fill the whole head: each runs from its spot on the top outline down to its spot on the hairline,
    bowing outward like a meridian, so the hair follows the head's shape right to the edge."""
    C = contour()
    i0 = next(i for i, (x, y) in enumerate(C) if y < y_side)
    i1 = len(C) - 1 - next(i for i, (x, y) in enumerate(reversed(C)) if y < y_side)
    out = []
    order = sorted(range(n), key=lambda r: -abs(r - (n - 1) / 2))   # outer rows first, centre on top
    for r in order:
        k = -1 + 2 * r / (n - 1)
        tx, ty = C[int(i0 + (i1 - i0) * (k + 1) / 2)]
        # pull the root a little inside the outline so the lobes sit on the edge, not past it
        dx, dy = 200 - tx, 250 - ty; L = math.hypot(dx, dy); tx += dx / L * w * 0.28; ty += dy / L * w * 0.28
        hx = 200 + k * 146; hy = hairline(hx)
        def push(px, py, d):
            ex, ey = px - 200, py - 300; l = math.hypot(ex, ey); return px + ex / l * d, py + ey / l * d
        p1 = push(tx + (hx - tx) * 0.33 + sweep * 12 * (1 - abs(k)), ty + (hy - ty) * 0.33, 16)
        p2 = push(tx + (hx - tx) * 0.70 - sweep * 8 * (1 - abs(k)), ty + (hy - ty) * 0.70, 7)
        P = bez((tx, ty), p1, p2, (hx, hy), 100)
        ww = centre_w if (centre_w and r == (n - 1) // 2) else w
        out.append(plait(P, ww, grow=lambda u: (1.3 - 0.3 * u) * (0.8 + 0.2 * min(1, (1 - u) * 6))))
    return ''.join(out)

def rota_d():
    """D · Moldura + Laterais (C with A): rows fill the whole head, a centre braid with a gold cuff,
    two slim braids each side in front of the face, two loose braids each side behind, few beads."""
    back = []
    for s in (-1, 1):
        for k, (x0, y1, kinds) in enumerate([(138, 330, ['woodL', 'cream']), (152, 352, ['pearl'])]):
            X = 200 + s * x0
            back.append(hanging([(X, 170), (200 + s * 166, 214), (200 + s * 170, 270), (200 + s * (166 - k * 8), y1)], kinds, w=15))
    front = [cap(), rows_head(n=19, w=19, sweep=0.5, centre_w=22), hair_light()]
    front.append(bead(200, hairline(200) - 3, 'gold', 12, 0))
    over = []
    for s in (-1, 1):
        for x0, y1, kinds in [(102, 318, ['gold', 'woodD', 'cream']), (120, 290, ['gold', 'pearl'])]:
            X = 200 + s * x0
            over.append(hanging([(X, hairline(X) - 10), (X + s * 6, 230), (X + s * 3, 262), (X + s * 9, y1)], kinds, w=13, cuff=False))
    return ''.join(back), ''.join(front), ''.join(over)

ROUTES = {'a': rota_a, 'b': rota_b, 'c': rota_c, 'd': rota_d}

def character(route, mood='oi'):
    back, front, over = ROUTES[route]()
    return (f'<g id="hair-back">{back}</g>{body()}'
            f'<g id="hair-front">{front}</g>{baby_hair()}{face(mood)}<g id="hair-over">{over}</g>')

def svg(inner, w=400, h=480, vb='0 -10 400 480'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}">{DEFS}{inner}</svg>'

if __name__ == '__main__':
    os.makedirs(O, exist_ok=True)
    for r in ROUTES:
        open(f'{O}/rota-{r}.svg', 'w').write(svg(character(r)))
    print('ok')
