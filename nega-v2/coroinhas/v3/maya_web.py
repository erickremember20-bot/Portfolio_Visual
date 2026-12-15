"""Maya for the web (Dec 2026): one live rig instead of one SVG per pose.

python3 maya_web.py OUT.js

Writes window.MAYA = {base, states, pivots}:
- base: the front view (yaw 0) with every layer the states share (shadow, feet, body, scalp, braids), and empty slots
  for the parts that change: face, hands in the lap, gesture arms, extras. Built from the clean export
  (merged braid layers, no masks), so the page draws a few hundred nodes, not thousands.
- the two front loose braids ("mechinhas") are wrapped with their cuff and beads in <g class="pend"> with their
  pivot (top of the loose part), so the page can swing them like a pendulum (secondary motion on every hop).
- states: per state, the inner SVG of face / arms-under / arms / fx; arms are wrapped per side with the shoulder
  as pivot (data-px/py) so a wave or a cheer can rotate them.
"""
import json
import math
import re
import sys
import xml.etree.ElementTree as ET

import nago_flat as N

N.FIGMA = True
SVGNS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVGNS)
Q = lambda t: f'{{{SVGNS}}}{t}'

STATES = {
    'neutra': dict(),
    'feliz': dict(eyes='happy', mouth='open', brow_raise=4),
    'oi': dict(arms=('lap', 'wave'), mouth='open', brow_raise=3),
    'pensando': dict(arms=('lap', 'cheek'), look=(7, -7), brow_raise=(-1, 6), mouth='soft'),
    'avisando': dict(arms=('lap', 'high'), eyes='wide', brow_raise=7, mouth='o'),
    'comemorando': dict(arms=('up', 'up'), eyes='happy', mouth='open', brow_raise=6),
    'cuidando': dict(arms=('cheek', 'cheek'), eyes='closed', mouth='soft', brow_tilt=0.6),
    'ops': dict(arms=('lap', 'cheek'), lid=0.28, look=(0, 3), brow_tilt=1.1, brow_raise=2, mouth='wavy'),
    'dormindo': dict(eyes='closed', mouth='o', brow_raise=-2),
    'piscando': dict(eyes='closed', mouth='smile'),
}

# extras as separate pieces so the page can animate each one (class fx-<kind>, --i = order)
FX = {
    'oi': [('wave', N.wave_lines(330, 196))],
    'pensando': [('think', N.thought(318, 120))],
    'avisando': [('bang', N.bang(352, 112))],
    'cuidando': [('heart', N.heart(318, 132, 15, '#E2563C')), ('heart', N.heart(346, 98, 10, '#F08A55'))],
    'ops': [('drop', N.drop(306, 184, 13, '#9FD3EE'))],
    'dormindo': [('zee', N.zee(300, 150, 20, '#B47A55')), ('zee', N.zee(330, 112, 15, '#B47A55')),
                 ('zee', N.zee(352, 82, 11, '#B47A55'))],
}


def parse(inner):
    for a, b in N.FIGMA_NAMES.items():
        inner = inner.replace(f'<g id="{a}"', f'<g id="{b}"')
    inner = inner.replace('<ellipse cx="200" cy="384"', '<ellipse id="Sombra no chão" cx="200" cy="384"', 1)
    return ET.fromstring(f'<svg xmlns="{SVGNS}">{inner}</svg>')


def ser(el):
    s = ET.tostring(el, encoding='unicode', short_empty_elements=True)
    return s.replace(f' xmlns="{SVGNS}"', '')


def inner(el):
    return ''.join(ser(c) for c in el)


def group(root, gid):
    for g in root.iter(Q('g')):
        if g.get('id') == gid:
            return g
    raise KeyError(gid)


def xs(el):
    """all x coordinates found in an element (path data, cx, x)."""
    out = []
    for e in el.iter():
        for k in ('cx', 'x'):
            if e.get(k):
                out.append(float(e.get(k)))
        d = e.get('d')
        if d:
            nums = [float(n) for n in re.findall(r'-?\d+(?:\.\d+)?', d)]
            out += nums[0::2]
    return out


def top_point(el):
    """the highest point of a group's outline path (pivot of a hanging braid)."""
    best = None
    for e in el.iter(Q('path')):
        nums = [float(n) for n in re.findall(r'-?\d+(?:\.\d+)?', e.get('d', ''))]
        for x, y in zip(nums[0::2], nums[1::2]):
            if best is None or y < best[1]:
                best = (x, y)
    return best


def shoulder(side):
    return N.surf(N.ARM_Y, side * N.ARM_AL, -10)


def arms_wrapped(g):
    out = []
    for c in list(g):
        x = xs(c)
        side = -1 if (sum(x) / len(x) if x else 200) < 200 else 1
        sx, sy, _ = shoulder(side)
        out.append(f'<g class="arm arm-{"l" if side < 0 else "r"}" data-px="{N.CX + sx:.1f}" data-py="{sy:.1f}">{ser(c)}</g>')
    return ''.join(out)


def build():
    base_svg, _ = N.character()
    root = parse(base_svg)
    # empty the slots that change per state
    for gid in ('Rosto', 'Mãos no colo', 'Braços', 'Na mão', 'Acessório de cabeça'):
        g = group(root, gid)
        for c in list(g):
            g.remove(c)
    # mechinhas: wrap the loose part with its cuff/beads in a pendulum group
    braids = group(root, 'Tranças')
    beads = group(root, 'Miçangas')
    bead_items = list(beads)
    pivots = {}
    for side, label in ((-1, 'esquerda'), (1, 'direita')):
        name = f'Mechinha · {label} · solta'
        g = next(c for c in braids if c.get('id') == name)
        px, py = top_point(g)
        idx = list(braids).index(g)
        pend = ET.Element(Q('g'), {'class': f'pend pend-{label[0]}', 'data-px': f'{px:.1f}', 'data-py': f'{py:.1f}'})
        braids.remove(g)
        pend.append(g)
        for b in bead_items:
            x = xs(b)
            if x and ((sum(x) / len(x) < 200) == (side < 0)):
                beads.remove(b)
                pend.append(b)
        braids.insert(idx, pend)
        pivots[label] = (px, py)
    # move the (now empty or not) beads group after the pendulums to keep their stacking
    for g in root.iter(Q('g')):
        if g.get('id'):
            g.set('data-name', g.get('id'))
            g.attrib.pop('id')
    # class hooks for the page
    hook = {'Maya': 'rig', 'Rosto': 'face', 'Mãos no colo': 'under', 'Braços': 'arms', 'Na mão': 'held',
            'Tranças': 'braids', 'Corpo': 'body', 'Sombra no chão': 'ground'}
    for e in root.iter():
        n = e.get('data-name')
        if n in hook:
            e.set('class', (e.get('class', '') + ' ' + hook[n]).strip())
    # the ground shadow ellipse sits outside the rig
    for e in root:
        if e.tag == Q('ellipse'):
            e.set('class', 'ground')
    base = inner(root)

    states = {}
    for k, opts in STATES.items():
        svg, _ = N.character(**opts)
        r = parse(svg)
        states[k] = {
            'face': inner(group(r, 'Rosto')),
            'under': arms_wrapped(group(r, 'Mãos no colo')),
            'arms': arms_wrapped(group(r, 'Braços')),
            'fx': ''.join(f'<g class="fx fx-{kind}" style="--i:{i}">{s}</g>' for i, (kind, s) in enumerate(FX.get(k, []))),
        }
    return {'viewBox': '-40 -50 480 470', 'base': base, 'states': states, 'pivots': pivots}


if __name__ == '__main__':
    data = build()
    out = sys.argv[1] if len(sys.argv) > 1 else 'maya-data.js'
    with open(out, 'w') as fh:
        fh.write('window.MAYA=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print(out, sum(len(v) for s in data['states'].values() for v in s.values()) // 1024, 'KB states,',
          len(data['base']) // 1024, 'KB base', data['pivots'])
