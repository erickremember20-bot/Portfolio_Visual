"""Nagô as a plush 'dot': a terracotta felt gumdrop, button eyes, emoji-style braids
(centre part, rows hugging the head that fall as loose braids both sides of the face), one gold cuff and one bead.
usage: python3 dot.py OUTDIR  -> dot-1.svg (pure dot), dot-2.svg (smile + blush), dot-3.svg (shoulder braids + lashes)
Every part is its own <g id> for animation."""
import math, os, sys
from nago2d import bez, resample, frame, catmull, taper

O = sys.argv[1] if len(sys.argv) > 1 else 'out'
FELT, FELT_LI, FELT_SH = '#D3602A', '#F4925A', '#7E2E0E'
BR, BR_DK, BR_LI = '#3A2218', '#0C0503', '#9A7260'

BODY = 'M200,78 C292,78 346,160 348,262 C350,338 296,372 200,372 C104,372 50,338 52,262 C54,160 108,78 200,78Z'

DEFS = f'''<defs>
<filter id="plush" filterUnits="userSpaceOnUse" x="-50" y="-50" width="500" height="540">
  <feTurbulence type="fractalNoise" baseFrequency="0.022" numOctaves="2" seed="4" result="w"/>
  <feDisplacementMap in="SourceGraphic" in2="w" scale="5" xChannelSelector="R" yChannelSelector="G" result="d"/>
  <feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="1" seed="9" result="f"/>
  <feDisplacementMap in="d" in2="f" scale="3.2" xChannelSelector="R" yChannelSelector="G" result="fz"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.95" numOctaves="3" seed="21" result="g"/>
  <feColorMatrix in="g" type="saturate" values="0" result="gg"/>
  <feBlend in="gg" in2="fz" mode="soft-light" result="b"/>
  <feComposite in="b" in2="fz" operator="in"/>
</filter>
<filter id="yarn" filterUnits="userSpaceOnUse" x="-50" y="-50" width="500" height="540">
  <feTurbulence type="fractalNoise" baseFrequency="1.6" numOctaves="1" seed="5" result="f"/>
  <feDisplacementMap in="SourceGraphic" in2="f" scale="2.2" xChannelSelector="R" yChannelSelector="G" result="fz"/>
  <feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="13" result="g"/>
  <feColorMatrix in="g" type="saturate" values="0" result="gg"/>
  <feBlend in="gg" in2="fz" mode="soft-light" result="b"/>
  <feComposite in="b" in2="fz" operator="in"/>
</filter>
<filter id="soft" filterUnits="userSpaceOnUse" x="-50" y="-50" width="500" height="540"><feGaussianBlur stdDeviation="3"/></filter>
<filter id="blur12" filterUnits="userSpaceOnUse" x="-50" y="-50" width="500" height="540"><feGaussianBlur stdDeviation="12"/></filter>
<filter id="blur24" filterUnits="userSpaceOnUse" x="-50" y="-50" width="500" height="540"><feGaussianBlur stdDeviation="24"/></filter>
<radialGradient id="felt" cx="36%" cy="28%" r="80%"><stop offset="0" stop-color="{FELT_LI}"/><stop offset=".5" stop-color="{FELT}"/><stop offset="1" stop-color="{FELT_SH}"/></radialGradient>
<radialGradient id="lobe" cx="38%" cy="28%" r="78%"><stop offset="0" stop-color="#6E4A38"/><stop offset=".55" stop-color="{BR}"/><stop offset="1" stop-color="{BR_DK}"/></radialGradient>
<radialGradient id="eye" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#3A2A24"/><stop offset=".6" stop-color="#0E0705"/><stop offset="1" stop-color="#000"/></radialGradient>
<radialGradient id="blush" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#F0645A" stop-opacity=".7"/><stop offset="1" stop-color="#F0645A" stop-opacity="0"/></radialGradient>
<radialGradient id="gold" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#FFF0C2"/><stop offset=".45" stop-color="#E8AE4A"/><stop offset="1" stop-color="#8A5410"/></radialGradient>
<linearGradient id="cuff" x1="0" x2="1"><stop offset="0" stop-color="#8A5410"/><stop offset=".28" stop-color="#FFE7A8"/><stop offset=".55" stop-color="#E2A23E"/><stop offset="1" stop-color="#7A4A0C"/></linearGradient>
<radialGradient id="wood" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#F2C894"/><stop offset=".5" stop-color="#C68A52"/><stop offset="1" stop-color="#6E3E1A"/></radialGradient>
<linearGradient id="rimfade" x1="0" x2="1"><stop offset=".5" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>
<mask id="rim"><rect width="400" height="440" fill="url(#rimfade)"/></mask>
<clipPath id="bodyclip"><path d="{BODY}"/></clipPath>
</defs>'''

# ---------------------------------------------------------------- chunky plait (emoji-size lobes)
def plait(pts, w, taper_end=True, wf=None):
    """chunky plait; wf(u) scales the width along the braid (thin where it lies flat on the head, full where it hangs)."""
    S = resample(pts, 2.0)
    # place lobes by the local width so they stay packed
    L = [S[0]]; acc = 0.0; nxt = 0.0; idx = [0]
    tot = len(S)
    for i in range(1, tot):
        acc += math.dist(S[i], S[i-1])
        u = i / (tot - 1); W = w * (wf(u) if wf else 1)
        if acc >= nxt + W * 0.31: nxt = acc; idx.append(i)
    n = len(idx); out = []
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in S[::2])
    wm = w * (wf(0.7) if wf else 1)
    out.append(f'<path d="{d}" stroke="#000" stroke-opacity=".35" stroke-width="{wm*1.0:.1f}" fill="none" stroke-linecap="round" filter="url(#soft)" transform="translate(1.5 3.5)"/>')
    for k, i in enumerate(idx):
        x, y = S[i]; ux, uy, a = frame(S, i); nx, ny = -uy, ux
        sd = 1 if k % 2 else -1
        u = i / (tot - 1); g = wf(u) if wf else 1
        if taper_end and k > n - 4: g *= 0.6 + 0.13 * (n - 1 - k)
        W = w * g
        cx, cy = x + nx * sd * W * 0.17, y + ny * sd * W * 0.17
        ang = math.degrees(a) + sd * 32
        rx, ry = W * 0.5, W * 0.3
        out.append(f'<g transform="rotate({ang:.1f} {cx:.1f} {cy:.1f})"><ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#lobe)" stroke="{BR_DK}" stroke-width="1.3"/>'
                   f'<ellipse cx="{cx - rx*0.12:.1f}" cy="{cy - ry*0.42:.1f}" rx="{rx*0.6:.1f}" ry="{ry*0.2:.1f}" fill="{BR_LI}" opacity=".7"/></g>')
    return ''.join(out)

def tip(x, y, a, w):
    out = []
    for k in (-1, 0, 1):
        aa = a + k * 0.28
        P = [(x, y), (x + math.cos(aa) * w * 0.5, y + math.sin(aa) * w * 0.5), (x + math.cos(aa) * w * 0.85 + k, y + math.sin(aa) * w * 0.85)]
        out.append(taper(catmull(P, 6), w * 0.3, 0.8, BR))
    return ''.join(out)

def cuff(x, y, w, a=0):
    return (f'<g transform="rotate({a:.1f} {x:.1f} {y:.1f})"><rect x="{x - w*0.52:.1f}" y="{y - w*0.34:.1f}" width="{w*1.04:.1f}" height="{w*0.68:.1f}" rx="{w*0.16:.1f}" fill="url(#cuff)"/>'
            f'<rect x="{x - w*0.32:.1f}" y="{y - w*0.26:.1f}" width="{w*0.14:.1f}" height="{w*0.52:.1f}" rx="2" fill="#FFF6DA" opacity=".8"/></g>')

def bead(x, y, r, fill='url(#wood)'):
    return (f'<ellipse cx="{x+1.5:.1f}" cy="{y+3:.1f}" rx="{r:.1f}" ry="{r*0.9:.1f}" fill="#2A1006" opacity=".3" filter="url(#soft)"/>'
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{r*0.9:.1f}" fill="{fill}"/>'
            f'<ellipse cx="{x - r*0.35:.1f}" cy="{y - r*0.38:.1f}" rx="{r*0.32:.1f}" ry="{r*0.2:.1f}" fill="#fff" opacity=".8"/>')

# ---------------------------------------------------------------- hair: rows leave the centre part, hug the head, fall as loose braids
def braids(n=3, w=30, drop=(356, 344, 330), short=False, deco=True):
    """returns (back, front): back = the cap under the rows, front = the braids. drop = end y per braid, outer to inner."""
    cap = (f'<g id="cap" filter="url(#yarn)"><path d="M54,262 C54,144 110,74 200,74 C290,74 346,144 346,262 '
           f'C330,196 296,170 256,168 C230,166 212,168 200,172 C188,168 170,166 144,168 C104,170 70,196 58,262Z" fill="#1C0B05"/></g>')
    front = []
    for side in (-1, 1):
        for i in range(n):  # i = 0 outer (top of the head) ... n-1 inner (along the hairline)
            t = i / (n - 1)
            rx, ry = 134 - 46 * t, 158 - 62 * t
            y_top = 248 - ry
            arc = []
            for k in range(0, 41):
                th = math.pi / 2 + (math.pi / 2 - 0.05) * k / 40
                arc.append((200 + side * 6 + side * rx * math.cos(math.pi - th) * -1 if False else 200 + side * (8 + (rx - 8) * math.sin((th - math.pi/2) / (math.pi/2) * math.pi/2)),
                            248 - ry * math.cos((th - math.pi/2) / (math.pi/2) * math.pi/2)))
            x_side, y_side = arc[-1]
            y_end = (drop[i] if not short else 286 - 10 * i)
            fall = catmull([(x_side, y_side), (x_side + side * 3, y_side + (y_end - y_side) * 0.45), (x_side + side * (6 + 3 * i), y_end)], 14)
            P = arc + fall[1:]
            front.append((i, side, P, (x_side + side * (6 + 3 * i), y_end)))
    # draw outer braids first, inner (closest to the face) last
    front.sort(key=lambda q: q[0])
    out = []
    for i, side, P, end in front:
        na = 41.0 / len(P)   # share of the path lying on the head
        out.append(plait(P, w, wf=lambda u, na=na: 0.5 + 0.5 * min(1, u / na)))
        S = resample(P, 2); _, _, a = frame(S, len(S) - 1)
        out.append(tip(end[0], end[1], a, w))
    # the signature: a gold cuff and one wooden bead near the ends of the inner braids
    if deco:
        for i, side, P, end in front:
            if i == n - 1:
                S = resample(P, 2)
                j = len(S) - int(w * 1.3)
                x, y = S[j]
                if side < 0:
                    out.append(cuff(x, y, w * 0.86))
                    out.append(bead(x, y + w * 0.62, w * 0.36))
                else:
                    out.append(bead(x, y, w * 0.38, 'url(#gold)'))
    # thin lines of the centre part and a few front rows (the emoji's little curved partings)
    part = f'<path d="M200,88 C201,118 200,146 200,170" stroke="#8A5A40" stroke-width="3" fill="none" stroke-linecap="round" opacity=".9"/>'
    return cap, part + ''.join(out)

# ---------------------------------------------------------------- body and face
def body():
    return f'''<g id="body">
<ellipse cx="200" cy="378" rx="150" ry="14" fill="#3A1A0C" opacity=".22" filter="url(#soft)"/>
<g filter="url(#plush)">
  <path d="{BODY}" fill="url(#felt)"/>
  <g clip-path="url(#bodyclip)">
    <ellipse cx="300" cy="320" rx="120" ry="150" fill="{FELT_SH}" opacity=".45" filter="url(#blur24)"/>
    <ellipse cx="110" cy="360" rx="90" ry="34" fill="#FFA46A" opacity=".35" filter="url(#blur24)"/>
    <path d="{BODY}" fill="none" stroke="#FFD0A8" stroke-width="12" opacity=".55" mask="url(#rim)" filter="url(#soft)"/>
    <path d="M60,250 C90,190 140,170 200,176 C260,170 310,190 340,250" fill="none" stroke="#4A1806" stroke-width="26" opacity=".38" filter="url(#blur12)"/>
  </g>
</g></g>'''

def face(smile=False, lashes=False):
    o = ['<g id="face">']
    if smile:
        o.append('<g id="cheeks"><ellipse cx="136" cy="286" rx="24" ry="14" fill="url(#blush)"/><ellipse cx="264" cy="286" rx="24" ry="14" fill="url(#blush)"/></g>')
    o.append('<g id="eyes">')
    for s, x in ((-1, 166), (1, 234)):
        o.append(f'<g id="eye-{"l" if s < 0 else "r"}"><ellipse cx="{x + 1}" cy="{262 + 3}" rx="14" ry="17" fill="#3A1406" opacity=".35" filter="url(#soft)"/>'
                 f'<ellipse cx="{x}" cy="262" rx="13.5" ry="16.5" fill="url(#eye)"/>'
                 f'<ellipse cx="{x - 4}" cy="255" rx="4.6" ry="5.6" fill="#fff" opacity=".92" transform="rotate(-20 {x-4} 255)"/>'
                 f'<circle cx="{x + 5}" cy="269" r="1.8" fill="#fff" opacity=".6"/>')
        if lashes:
            o.append(taper(catmull([(x + s * 11, 251), (x + s * 17, 245), (x + s * 21, 244)], 6), 3.0, 0.6, '#0E0705'))
            o.append(taper(catmull([(x + s * 13, 256), (x + s * 20, 252.5), (x + s * 24, 253)], 6), 2.6, 0.6, '#0E0705'))
        o.append('</g>')
    o.append('</g>')
    if smile:
        o.append('<g id="mouth">' + taper(catmull([(190, 291), (195, 296.5), (200, 297.5), (205, 296.5), (210, 291)], 6), 3.2, 3.2, '#2A0E06') + '</g>')
    o.append('</g>')
    return ''.join(o)

VARIANTS = {
    '1': dict(smile=False, lashes=False, short=False, title='Dot puro'),
    '2': dict(smile=True, lashes=False, short=False, title='Com sorriso'),
    '3': dict(smile=True, lashes=True, short=True, title='Tranças no ombro'),
}

def character(v):
    o = VARIANTS[v]
    cap, front = braids(short=o['short'])
    return f'{body()}<g id="hair-cap">{cap}</g>{face(o["smile"], o["lashes"])}<g id="hair" filter="url(#yarn)">{front}</g>'

def svg(inner, w=400, h=440):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 400 440">{DEFS}{inner}</svg>'

if __name__ == '__main__':
    os.makedirs(O, exist_ok=True)
    for v in VARIANTS:
        open(f'{O}/dot-{v}.svg', 'w').write(svg(character(v)))
    print('ok')
