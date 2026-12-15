"""Coroinhas: parametric 2D reference characters (SVG). usage: python3 coroinhas.py OUTDIR"""
import math, sys, os
O = sys.argv[1]
HAIR, HAIR_HI, HAIR_LO = '#2B160D', '#6B3A22', '#160A05'
EYE = '#24100A'

def bez(p0, p1, p2, p3, n):
    pts = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        x = u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0]
        y = u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]
        pts.append((x, y))
    return pts

def polylen(pts):
    return sum(math.dist(pts[i], pts[i+1]) for i in range(len(pts)-1))

def resample(pts, step):
    out = [pts[0]]; acc = 0; i = 0; prev = pts[0]
    L = polylen(pts); d = step
    segs = [(pts[k], pts[k+1]) for k in range(len(pts)-1)]
    walked = 0
    for a, b in segs:
        sl = math.dist(a, b)
        while walked + sl >= d and sl > 0:
            t = (d - walked) / sl
            out.append((a[0] + (b[0]-a[0])*t, a[1] + (b[1]-a[1])*t))
            d += step
        walked += sl
    return out

def tube(curve, w=16, col=HAIR, hi=HAIR_HI, step=None, end='tip', endcol=None, n=90):
    """Stylised braid: a round-capped tube with V marks of the plait along it."""
    pts = bez(*curve, n)
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    out = [f'<path d="{d}" stroke="{HAIR_LO}" stroke-width="{w+3:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
           f'<path d="{d}" stroke="{col}" stroke-width="{w:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>']
    step = step or w * 0.72
    S = resample(pts, step)
    for i in range(1, len(S) - 1):
        (x0, y0), (x1, y1) = S[i-1], S[i+1]
        a = math.atan2(y1-y0, x1-x0); x, y = S[i]
        ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
        h = w * 0.36; b = w * 0.26
        p1 = (x - nx*h - ux*b, y - ny*h - uy*b); p2 = (x + nx*h - ux*b, y + ny*h - uy*b)
        out.append(f'<path d="M{p1[0]:.1f},{p1[1]:.1f} L{x:.1f},{y:.1f} L{p2[0]:.1f},{p2[1]:.1f}" stroke="{hi}" stroke-width="{max(1.6,w*0.13):.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity=".85"/>')
    x, y = pts[-1]
    if end == 'tip':
        out.append(f'<ellipse cx="{x:.1f}" cy="{y+w*0.3:.1f}" rx="{w*0.3:.1f}" ry="{w*0.55:.1f}" fill="{col}"/>')
    elif end == 'bead':
        c = endcol or GOLD
        out.append(f'<rect x="{x-w*0.55:.1f}" y="{y-w*0.1:.1f}" width="{w*1.1:.1f}" height="{w*0.9:.1f}" rx="{w*0.3:.1f}" fill="{c}"/><rect x="{x-w*0.4:.1f}" y="{y:.1f}" width="{w*0.25:.1f}" height="{w*0.6:.1f}" rx="2" fill="#FFF1C9" opacity=".75"/>')
    return ''.join(out)

def twist(curve, w=18, col=HAIR, hi=HAIR_HI):
    pts = bez(*curve, 80); S = resample(pts, w*0.7); out = []
    for i in range(len(S)-1):
        (x0, y0), (x1, y1) = S[i], S[i+1]
        a = math.degrees(math.atan2(y1-y0, x1-x0)); cx, cy = (x0+x1)/2, (y0+y1)/2
        out.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{w*0.66:.1f}" ry="{w*0.5:.1f}" transform="rotate({a+38:.1f} {cx:.1f} {cy:.1f})" fill="{col}" stroke="{HAIR_LO}" stroke-width="1.6"/>')
        out.append(f'<path d="M{cx-w*0.34:.1f},{cy-w*0.08:.1f} q{w*0.34:.1f},{-w*0.22:.1f} {w*0.62:.1f},0" transform="rotate({a+38:.1f} {cx:.1f} {cy:.1f})" stroke="{hi}" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".8"/>')
    return ''.join(out)

GOLD = '#E8A33D'

BODY = 'M200,64 C292,64 346,150 352,258 C358,356 300,412 200,412 C100,412 42,356 48,258 C54,150 108,64 200,64Z'

def body(c, shade, light, uid):
    fib = []
    for k in range(-9, 10):
        x = 200 + k * 17
        fib.append(f'<path d="M{x},50 C{x+18},150 {x-14},280 {x+8},430" stroke="{light}" stroke-width="3" fill="none" opacity=".22" stroke-linecap="round"/>')
        fib.append(f'<path d="M{x+8},50 C{x-6},170 {x+20},300 {x},430" stroke="{shade}" stroke-width="2" fill="none" opacity=".18" stroke-linecap="round"/>')
    return f'''<defs>
<radialGradient id="g{uid}" cx="38%" cy="30%" r="80%"><stop offset="0" stop-color="{light}"/><stop offset=".55" stop-color="{c}"/><stop offset="1" stop-color="{shade}"/></radialGradient>
<clipPath id="c{uid}"><path d="{BODY}"/></clipPath></defs>
<ellipse cx="200" cy="420" rx="120" ry="12" fill="#3A1A0C" opacity=".14"/>
<ellipse cx="150" cy="408" rx="30" ry="14" fill="{shade}"/><ellipse cx="250" cy="408" rx="30" ry="14" fill="{shade}"/>
<path d="{BODY}" fill="url(#g{uid})"/>
<g clip-path="url(#c{uid})">{''.join(fib)}</g>'''

def face(mood='oi', blush='#9A3F1A'):
    e = []
    if mood == 'dormindo':
        for x in (166, 234):
            e.append(f'<path d="M{x-13},236 q13,10 26,0" stroke="{EYE}" stroke-width="6" fill="none" stroke-linecap="round"/>')
    elif mood == 'comemorando':
        for x in (166, 234):
            e.append(f'<path d="M{x-13},240 q13,-16 26,0" stroke="{EYE}" stroke-width="6.5" fill="none" stroke-linecap="round"/>')
    else:
        dx = 5 if mood == 'pensando' else 0
        dy = -5 if mood == 'pensando' else 0
        for x in (166, 234):
            e.append(f'<ellipse cx="{x}" cy="234" rx="13" ry="17" fill="{EYE}"/>')
            e.append(f'<circle cx="{x+4+dx}" cy="{227+dy}" r="4.6" fill="#FFF6EC"/>')
    mouths = {
        'oi': '<path d="M186,268 q14,13 28,0" stroke="#24100A" stroke-width="6" fill="none" stroke-linecap="round"/>',
        'pensando': '<path d="M190,272 h20" stroke="#24100A" stroke-width="6" stroke-linecap="round"/>',
        'comemorando': '<path d="M180,262 q20,0 40,0 q-2,24 -20,24 q-18,0 -20,-24z" fill="#24100A"/><path d="M190,276 q10,8 20,0" fill="#C2553A"/>',
        'dormindo': '<ellipse cx="200" cy="272" rx="6" ry="7" fill="#24100A"/>',
        'avisando': '<ellipse cx="200" cy="272" rx="9" ry="10" fill="#24100A"/>',
        'cuidando': '<path d="M184,266 q16,16 32,0" stroke="#24100A" stroke-width="6" fill="none" stroke-linecap="round"/>',
    }
    e.append(mouths.get(mood, mouths['oi']))
    e.append(f'<ellipse cx="140" cy="262" rx="15" ry="9" fill="{blush}" opacity=".35"/><ellipse cx="260" cy="262" rx="15" ry="9" fill="{blush}" opacity=".35"/>')
    return ''.join(e)

def cap(top=56, low=178, col=HAIR):
    # hair cap that hugs the top of the body
    return f'<path d="M48,{low+40} C50,{top+70} 110,{top} 200,{top} C290,{top} 350,{top+70} 352,{low+40} C330,{low-6} 280,{low-30} 200,{low-30} C120,{low-30} 70,{low-6} 48,{low+40}Z" fill="{col}"/>'

# ---------------- hairstyles: (behind, front)
def hairline(x):  # front hairline y for a given x (scalp shows below the rows' start)
    return 168 + ((x - 200) / 150) ** 2 * 44

def top_y(x):     # top contour of the body for x
    t = (x - 200) / 152
    return 64 + 150 * t * t

def h_nago():
    bh = []
    fr = []
    for x in range(68, 336, 26):
        y0 = hairline(x); xt = 200 + (x - 200) * 0.42
        fr.append(tube(((x, y0), (x + (x-200)*0.02, y0 - 50), (xt + (x-200)*0.25, top_y(xt) + 10), (xt, top_y(xt) - 6)), w=20, end='none'))
    return ''.join(bh), ''.join(fr)

def boxcap(top=50):
    return (f'<path d="M50,230 C46,140 110,{top} 200,{top} C290,{top} 354,140 350,230 C330,196 290,178 200,176 C110,178 70,196 50,230Z" fill="{HAIR}"/>')

def h_box():
    bh = []
    xs = [56, 70, 84, 98, 302, 316, 330, 344]
    for i, x in enumerate(xs):
        s = -1 if x < 200 else 1
        bh.append(tube(((x, 170), (x + s*14, 260), (x + s*8, 360), (x + s*12, 458 - (i % 2)*10)), w=15))
    fr = [boxcap(), '<clipPath id="boxclip"><path d="M50,230 C46,140 110,50 200,50 C290,50 354,140 350,230 C330,196 290,178 200,176 C110,178 70,196 50,230Z"/></clipPath><g clip-path="url(#boxclip)">']
    # the boxes: square partings in scalp colour
    for r, y in enumerate([84, 112, 140]):
        span = [150, 118, 96][r]
        for x in range(200 - span, 200 + span + 1, 34):
            fr.append(f'<rect x="{x-12}" y="{y-10}" width="24" height="20" rx="5" fill="none" stroke="{HAIR_HI}" stroke-width="2.2" opacity=".75"/>')
    fr.append('</g>')
    for x, s in [(116, -1), (142, -1), (258, 1), (284, 1)]:
        fr.append(tube(((x, 172), (x + s*8, 240), (x + s*2, 330), (x + s*10, 412 + (6 if x in (142, 258) else 0))), w=15, end='bead' if x in (116, 284) else 'tip'))
    return ''.join(bh), ''.join(fr)

def h_fulani():
    bh = []
    for x in (62, 80, 320, 338):
        s = -1 if x < 200 else 1
        bh.append(tube(((x, 170), (x + s*12, 220), (x + s*8, 270), (x + s*6, 318)), w=14, end='bead'))
    fr = []
    # side cornrows sweeping back, centre crown row, scalp between
    for x in (78, 104, 130):
        y0 = hairline(x)
        fr.append(tube(((x, y0), (x + 6, y0 - 50), (x + 40, top_y(x+40) + 18), (x + 58, top_y(x+58) - 4)), w=18, end='none'))
        X = 400 - x
        fr.append(tube(((X, y0), (X - 6, y0 - 50), (X - 40, top_y(X-40) + 18), (X - 58, top_y(X-58) - 4)), w=18, end='none'))
    fr.append(tube(((200, 166), (200, 120), (200, 90), (200, 54)), w=24, end='none'))
    fr.append(f'<rect x="188" y="150" width="24" height="20" rx="7" fill="{GOLD}"/><rect x="192" y="154" width="6" height="12" rx="2" fill="#FFF1C9" opacity=".75"/>')
    # the signature front braid with a bead
    fr.append(tube(((156, 176), (142, 220), (132, 262), (136, 300)), w=14, end='bead'))
    return ''.join(bh), ''.join(fr)

def h_twist():
    bh = []
    for i, x in enumerate((54, 74, 94, 306, 326, 346)):
        s = -1 if x < 200 else 1
        bh.append(twist(((x, 150), (x + s*26, 210), (x + s*22, 270), (x + s*14, 330 + (i % 2)*16)), w=20))
    fr = [f'<path d="M48,236 C40,120 110,40 200,40 C290,40 360,120 352,236 C330,196 290,180 200,178 C110,180 70,196 48,236Z" fill="{HAIR}"/>']
    for x in range(84, 330, 30):
        y0 = 70 + abs(x - 200) * 0.32
        fr.append(twist(((x, y0), (x - 6, y0 + 40), (x + 6, y0 + 80), (x, 186 + abs(x-200)*0.12)), w=18))
    return ''.join(bh), ''.join(fr)

COPPER, COPPER_HI = '#7A3417', '#C8703F'

def h_knotless():
    bh = []
    for x in range(52, 124, 12):
        bh.append(tube(((x, 160), (x - 26, 270), (x + 8, 370), (x - 10, 474)), w=12, col=COPPER, hi=COPPER_HI))
    for x in range(276, 350, 12):
        bh.append(tube(((x, 160), (x + 22, 270), (x - 8, 370), (x + 12, 474)), w=12, col=COPPER, hi=COPPER_HI))
    fr = []
    for x in range(62, 342, 16):  # fine knotless braids swept up to the bun, scalp shows between
        y0 = hairline(x); xt = 200 + (x - 200) * 0.18
        fr.append(tube(((x, y0), (x + (x-200)*0.04, y0 - 60), (200 + (x-200)*0.5, top_y(200 + (x-200)*0.5) + 6), (xt, 58)), w=11, col=COPPER, hi=COPPER_HI, end='none', step=8))
    # bun: one braid coiled in a spiral
    pts = []
    for i in range(0, 200):
        t = i / 199; a = t * math.pi * 5.2; r = 6 + 30 * t
        pts.append((200 + r * math.cos(a), 36 + r * math.sin(a) * 0.86))
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts[::-1])
    fr.append(f'<path d="{d}" stroke="#4A1C0A" stroke-width="15" fill="none" stroke-linecap="round"/><path d="{d}" stroke="{COPPER}" stroke-width="12" fill="none" stroke-linecap="round"/><path d="{d}" stroke="{COPPER_HI}" stroke-width="2" stroke-dasharray="5 6" fill="none" opacity=".9"/>')
    return ''.join(bh), ''.join(fr)

CHARS = [
    ('nago',     'Nagô',        h_nago,     '#D3602A', '#8E3A14', '#F08A52'),
    ('box',      'Box Braids',  h_box,      '#A65A33', '#62290F', '#D28655'),
    ('fulani',   'Fulani',      h_fulani,   '#E07B3C', '#9C4618', '#FBA56C'),
    ('twist',    'Twist',       h_twist,    '#C0612F', '#7C3514', '#E68C55'),
    ('knotless', 'Knotless',    h_knotless, '#B5683D', '#6E3417', '#DE9563'),
]

def char(key, mood='oi'):
    k, name, h, c, sh, li = next(x for x in CHARS if x[0] == key)
    behind, front = h()
    fig = f'{behind}{body(c, sh, li, k + mood)}{front}{face(mood)}'
    T = {'pensando': 'rotate(-7 200 400)', 'comemorando': 'translate(0 -26)', 'dormindo': 'rotate(6 200 400)',
         'avisando': 'translate(0 -6)', 'cuidando': 'rotate(-4 200 400)'}.get(mood, '')
    P = {
     'pensando': '<g fill="#D3602A"><circle cx="300" cy="44" r="9"/><circle cx="328" cy="44" r="9"/><circle cx="356" cy="44" r="9"/></g>',
     'comemorando': ''.join(f'<path d="M{x},{y-s} Q{x},{y} {x+s},{y} Q{x},{y} {x},{y+s} Q{x},{y} {x-s},{y} Q{x},{y} {x},{y-s}Z" fill="#E8A33D"/>' for x, y, s in [(48, 86, 18), (360, 70, 14), (342, 150, 9), (70, 170, 10)]),
     'dormindo': '<g fill="#96441E" font-family="Roboto Condensed, Arial" font-weight="700"><text x="300" y="70" font-size="40">z</text><text x="334" y="42" font-size="28">z</text></g>',
     'avisando': '<g transform="translate(336 54)"><rect x="-22" y="-30" width="44" height="60" rx="14" fill="#D3602A"/><rect x="-4" y="-20" width="8" height="26" rx="4" fill="#FFF8F1"/><circle cx="0" cy="16" r="5" fill="#FFF8F1"/></g>',
     'cuidando': '<path d="M330,86 C330,66 356,58 362,78 C368,58 394,66 394,86 C394,108 362,124 362,124 C362,124 330,108 330,86Z" fill="#D3602A" transform="translate(-24 -40)"/>',
    }.get(mood, '')
    shadow_fix = '' if mood != 'comemorando' else ''
    return f'<g><g transform="{T}">{fig}</g>{P}</g>'


def svg(inner, w=400, h=480, vb='0 0 400 480'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}">{inner}</svg>'

os.makedirs(O, exist_ok=True)
for k, *_ in CHARS:
    open(f'{O}/{k}.svg', 'w').write(svg(char(k)))
moods = ['oi', 'pensando', 'comemorando', 'dormindo', 'avisando', 'cuidando']
for m in moods:
    open(f'{O}/nago-{m}.svg', 'w').write(svg(char('nago', m)))
# lineup preview
row = ''.join(f'<g transform="translate({i*420},0)">{char(k)}</g>' for i, (k, *_ ) in enumerate(CHARS))
open(f'{O}/_lineup.svg', 'w').write(svg(f'<rect width="2100" height="500" fill="#FFF8F1"/>{row}', 2100, 500, '0 -10 2100 500'))
row = ''.join(f'<g transform="translate({i*420},0)">{char("nago", m)}</g>' for i, m in enumerate(moods))
open(f'{O}/_moods.svg', 'w').write(svg(f'<rect width="2520" height="500" fill="#FFF8F1"/>{row}', 2520, 500, '0 -10 2520 500'))
print('ok')
