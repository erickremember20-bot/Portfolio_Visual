// Coroinha · Nagô — real-time 3D character (three.js). No external software, no textures: everything is generated here.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/addons/RoomEnvironment.js';

const P = new URLSearchParams(location.search);
const MOOD = P.get('mood') || 'oi';
const STILL = P.has('still');                 // fixed pose for QA screenshots
const YAW = parseFloat(P.get('yaw') || '-0.32');

const C = {
  body: '#C9531F', bodyDark: '#A8441A', bodyLight: '#DE6C33',
  hair: '#2A140B', hairSheen: '#8A5236', eye: '#170905', blush: '#B4421A', bg: '#F3E4D2',
};

// ---------------------------------------------------------------- renderer, scene, camera
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.55;

const camera = new THREE.PerspectiveCamera(26, 1, 0.1, 100);
camera.position.set(0, 0.55, 7.4);
camera.lookAt(0, 0.12, 0);

// warm studio light: key (soft shadows), fill, rim
const key = new THREE.DirectionalLight('#FFE2C4', 2.6);
key.position.set(-3.2, 4.2, 4.0);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.radius = 8;
key.shadow.bias = -0.0004;
Object.assign(key.shadow.camera, { left: -2.5, right: 2.5, top: 2.5, bottom: -2.5, near: 1, far: 15 });
scene.add(key);
scene.add(new THREE.HemisphereLight('#FFF1E2', '#7A3A1C', 0.55));
const rim = new THREE.DirectionalLight('#FFC9A0', 2.2);
rim.position.set(3.0, 2.6, -3.5);
scene.add(rim);

// ground: only the shadow, plus a soft contact shadow
const ground = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), new THREE.ShadowMaterial({ opacity: 0.18, color: '#5A2810' }));
ground.rotation.x = -Math.PI / 2; ground.position.y = -1.22; ground.receiveShadow = true;
scene.add(ground);
{
  const g = document.createElement('canvas'); g.width = g.height = 256;
  const x = g.getContext('2d'); const r = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  r.addColorStop(0, 'rgba(70,28,8,.55)'); r.addColorStop(.55, 'rgba(70,28,8,.18)'); r.addColorStop(1, 'rgba(70,28,8,0)');
  x.fillStyle = r; x.fillRect(0, 0, 256, 256);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.3), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(g), transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.y = -1.215; scene.add(m);
}

const sstep = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// ---------------------------------------------------------------- the body shape (same gumdrop as the 2D)
// unit direction -> surface point. Taller than wide, wider at the base.
function shape(d) {
  const y = d.y * 1.16;
  const w = 1 + 0.13 * (-d.y);
  let p = new THREE.Vector3(d.x * w, y, d.z * w * 0.9);
  if (p.y < -1.02) p.y = -1.02 + (p.y + 1.02) * 0.35;  // flattened base
  return p;
}
function surf(d) { return shape(d.clone().normalize()); }
function normalAt(d) {
  const e = 1e-3, n = d.clone().normalize();
  const t1 = new THREE.Vector3(0, 1, 0).cross(n); if (t1.lengthSq() < 1e-6) t1.set(1, 0, 0); t1.normalize();
  const t2 = n.clone().cross(t1).normalize();
  const p = surf(n), a = surf(n.clone().addScaledVector(t1, e)).sub(p), b = surf(n.clone().addScaledVector(t2, e)).sub(p);
  const N = a.cross(b).normalize();
  return N.dot(p) < 0 ? N.negate() : N;
}

// ---------------------------------------------------------------- generated fibre textures (colour + normal)
function fibreTextures(base, dark, light, W = 1024, H = 1024, strands = 210) {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const x = cv.getContext('2d');
  x.fillStyle = base; x.fillRect(0, 0, W, H);
  const hc = document.createElement('canvas'); hc.width = W; hc.height = H;
  const h = hc.getContext('2d'); h.fillStyle = '#000'; h.fillRect(0, 0, W, H);
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const sw = W / strands;
  for (let i = 0; i < strands; i++) {
    const cx = i * sw + sw / 2, amp = 2 + rnd() * 5, ph = rnd() * 6.28, f = 2 + rnd() * 3;
    const tone = rnd();
    x.strokeStyle = tone < 0.33 ? dark : tone < 0.66 ? light : base;
    x.globalAlpha = 0.10 + rnd() * 0.14; x.lineWidth = sw * (0.55 + rnd() * 0.5);
    h.strokeStyle = '#fff'; h.globalAlpha = 0.55 + rnd() * 0.45; h.lineWidth = sw * 0.62;
    for (const c of [x, h]) {
      c.beginPath();
      for (let y = 0; y <= H; y += 8) { const xx = cx + Math.sin(y / H * f * 6.28 + ph) * amp; y ? c.lineTo(xx, y) : c.moveTo(xx, y); }
      c.stroke();
    }
  }
  x.globalAlpha = 1; h.globalAlpha = 1;
  // height -> normal map (Sobel)
  const hd = h.getImageData(0, 0, W, H).data; const nc = document.createElement('canvas'); nc.width = W; nc.height = H;
  const nx = nc.getContext('2d'); const out = nx.createImageData(W, H);
  const at = (i, j) => hd[(((j + H) % H) * W + ((i + W) % W)) * 4] / 255;
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    const dx = (at(i + 1, j) - at(i - 1, j)) * 2.2, dy = (at(i, j + 1) - at(i, j - 1)) * 2.2;
    const l = Math.hypot(dx, dy, 1), k = (j * W + i) * 4;
    out.data[k] = (-dx / l * 0.5 + 0.5) * 255; out.data[k + 1] = (-dy / l * 0.5 + 0.5) * 255; out.data[k + 2] = (1 / l * 0.5 + 0.5) * 255; out.data[k + 3] = 255;
  }
  nx.putImageData(out, 0, 0);
  const map = new THREE.CanvasTexture(cv); map.colorSpace = THREE.SRGBColorSpace;
  const nmap = new THREE.CanvasTexture(nc);
  for (const t of [map, nmap]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; }
  return { map, nmap };
}

const bodyTex = fibreTextures(C.body, C.bodyDark, C.bodyLight, 1024, 1024, 120);
bodyTex.map.repeat.set(3, 1); bodyTex.nmap.repeat.set(3, 1);
const bodyMat = new THREE.MeshPhysicalMaterial({
  map: bodyTex.map, normalMap: bodyTex.nmap, normalScale: new THREE.Vector2(0.18, 0.18),
  roughness: 0.7, sheen: 1, sheenColor: new THREE.Color('#FF9A62'), sheenRoughness: 0.5,
});
const footMat = bodyMat.clone(); footMat.color = new THREE.Color('#7A3E2A');

const hairTex = fibreTextures('#2A140B', '#120804', '#5A321F', 256, 256, 40);
const hairMat = new THREE.MeshPhysicalMaterial({
  color: '#2E2420', map: hairTex.map, normalMap: hairTex.nmap, normalScale: new THREE.Vector2(0.3, 0.3),
  roughness: 0.46, sheen: 0.22, sheenColor: new THREE.Color(C.hairSheen), sheenRoughness: 0.35, clearcoat: 0.25, clearcoatRoughness: 0.5,
});

// ---------------------------------------------------------------- build the character
const coroinha = new THREE.Group();
scene.add(coroinha);
const fig = new THREE.Group();            // squash & stretch pivot at the base
fig.position.y = -1.02; coroinha.add(fig);
const inner = new THREE.Group(); inner.position.y = 1.02; fig.add(inner);

{ // body
  const g = new THREE.SphereGeometry(1, 160, 120);
  const pos = g.attributes.position, v = new THREE.Vector3();
  const col = new Float32Array(pos.count * 4), sp = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i);
    const hl = 0.39 - 0.3 * v.x * v.x - 0.025, edge = -0.06 + (hl + 0.06) * sstep(-0.1, 0.4, v.z);
    const k = sstep(edge - 0.03, edge + 0.012, v.y) * (1 - sstep(0.86, 0.95, Math.abs(v.x)));      // 0 skin -> 1 scalp
    col.set([1, 1, 1, k], i * 4);
    const p = shape(v); pos.setXYZ(i, p.x, p.y, p.z);
    const q = p.clone().addScaledVector(normalAt(v), 0.0025); sp.set([q.x, q.y, q.z], i * 3);
  }
  g.computeVertexNormals();
  // the scalp: a dark shell under the braids, fading out at the hairline, so the partings read as thin lines
  const sg = g.clone(); sg.setAttribute('position', new THREE.BufferAttribute(sp, 3)); sg.setAttribute('color', new THREE.BufferAttribute(col, 4));
  const scalp = new THREE.Mesh(sg, new THREE.MeshStandardMaterial({ color: '#5E2A14', roughness: 0.85, vertexColors: true, transparent: true, depthWrite: false }));
  scalp.receiveShadow = true; scalp.renderOrder = 1; inner.add(scalp);
  const m = new THREE.Mesh(g, bodyMat); m.castShadow = true; m.receiveShadow = true; inner.add(m);
}
for (const s of [-1, 1]) { // feet
  const f = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), footMat);
  f.scale.set(0.3, 0.13, 0.32); f.position.set(s * 0.42, -1.1, 0.12); f.castShadow = true; inner.add(f);
}

// ---------------------------------------------------------------- helpers
function orient(obj, p, tangent, normal, tilt) {
  const z = normal.clone().normalize();
  const x = tangent.clone().addScaledVector(z, -tangent.dot(z)).normalize();
  const y = z.clone().cross(x).normalize();
  obj.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
  obj.rotateZ(tilt);
  obj.position.copy(p);
}
function alignY(obj, p, axis) { obj.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), axis.clone().normalize()); obj.position.copy(p); }

// tube with an elliptical, tapering cross-section; N = reference "up" per point (the head normal), so it never twists
function tube(P, N, rB, rN, radial = 10, vScale = 7) {
  const n = P.length, R = radial + 1;
  const pos = new Float32Array(n * R * 3), nor = new Float32Array(n * R * 3), uv = new Float32Array(n * R * 2);
  let arc = 0; const T = new THREE.Vector3(), B = new THREE.Vector3(), Nn = new THREE.Vector3(), v = new THREE.Vector3();
  for (let i = 0; i < n; i++) {
    if (i) arc += P[i].distanceTo(P[i - 1]);
    T.copy(P[Math.min(i + 1, n - 1)]).sub(P[Math.max(i - 1, 0)]).normalize();
    B.copy(T).cross(N[i]).normalize(); Nn.copy(B).cross(T).normalize();
    const e = Math.sqrt(Math.min(1, i / 3, (n - 1 - i) / 3)) || 0.02;   // rounded ends
    const rb = (typeof rB === 'function' ? rB(i / (n - 1)) : rB) * e, rn = (typeof rN === 'function' ? rN(i / (n - 1)) : rN) * e;
    for (let j = 0; j <= radial; j++) {
      const a = j / radial * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a), k = (i * R + j);
      v.copy(P[i]).addScaledVector(Nn, ca * rn).addScaledVector(B, sa * rb);
      pos.set([v.x, v.y, v.z], k * 3);
      v.copy(Nn).multiplyScalar(ca / Math.max(rn, 1e-4)).addScaledVector(B, sa / Math.max(rb, 1e-4)).normalize();
      nor.set([v.x, v.y, v.z], k * 3);
      uv.set([j / radial, arc * vScale], k * 2);
    }
  }
  const idx = [];
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < radial; j++) {
    const a = i * R + j, b = a + R; idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(idx); return g;
}
function addMesh(g, m, parent = inner) { const o = new THREE.Mesh(g, m); o.castShadow = true; o.receiveShadow = true; parent.add(o); return o; }

// a path over the body: f(u) -> unit direction. Resampled at even arc steps; points sit on the surface
function surfacePath(f, ds = 0.006) {
  const raw = []; let L = 0;
  for (let i = 0; i <= 1600; i++) { const u = i / 1600, p = surf(f(u)); if (i) L += p.distanceTo(raw[i - 1].p); raw.push({ u, p, L }); }
  const P = [], N = [], A = [];
  let j = 0;
  for (let a = 0; a <= L; a += ds) {
    while (j < raw.length - 2 && raw[j + 1].L < a) j++;
    const t = (a - raw[j].L) / Math.max(1e-6, raw[j + 1].L - raw[j].L), u = raw[j].u + (raw[j + 1].u - raw[j].u) * t;
    const d = f(u); P.push(surf(d)); N.push(normalAt(d)); A.push(a);
  }
  return { P, N, A, L };
}

// a real three-strand plait lying along a path. scale(u) feeds the braid in (thin at the hairline)
function plait(path, o, from = 0, to = path.P.length) {
  const { P, N, A } = path, out = [];
  for (let k = 0; k < 3; k++) {
    const Q = [], QN = [];
    for (let i = from; i < to; i++) {
      const u = (i - from) / Math.max(1, to - from - 1), s = o.scale ? o.scale(u) : 1;
      const t = P[Math.min(i + 1, P.length - 1)].clone().sub(P[Math.max(i - 1, 0)]).normalize();
      const b = t.clone().cross(N[i]).normalize();
      const ph = A[i] / o.period * Math.PI * 2 + k * Math.PI * 2 / 3 + (o.phase || 0);
      const D = 1.2 * o.rN;
      Q.push(P[i].clone().addScaledVector(b, o.w * s * Math.sin(ph)).addScaledVector(N[i], s * (o.rN + D + o.lift + D * Math.sin(2 * ph))));
      QN.push(N[i]);
    }
    const sc = u => (o.scale ? o.scale(u) : 1);
    out.push(addMesh(tube(Q, QN, u => o.rB * sc(u), u => o.rN * sc(u), 10, o.vScale || 7), hairMat));
  }
  return out;
}

// ---------------------------------------------------------------- hair: curved feed-in cornrows, hanging braids, beads, baby hair
const beadMat = {
  woodL: new THREE.MeshPhysicalMaterial({ color: '#C08A55', roughness: 0.42, clearcoat: 0.45, clearcoatRoughness: 0.3, sheen: 0.4, sheenColor: new THREE.Color('#F2C089') }),
  woodD: new THREE.MeshPhysicalMaterial({ color: '#5A2E17', roughness: 0.38, clearcoat: 0.55, clearcoatRoughness: 0.25 }),
  cream: new THREE.MeshPhysicalMaterial({ color: '#EFE4D0', roughness: 0.5, sheen: 0.6, sheenColor: new THREE.Color('#FFFFFF') }),
  pearl: new THREE.MeshPhysicalMaterial({ color: '#F7F2E8', roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.08, iridescence: 0.35, iridescenceIOR: 1.3 }),
  gold: new THREE.MeshPhysicalMaterial({ color: '#E0A84A', metalness: 1, roughness: 0.26 }),
};
const HL = c => 0.39 - 0.3 * c * c;   // the front hairline
const ROWS = 19, rowC = r => -0.92 + 1.84 * r / (ROWS - 1);
const rowEnds = {};
for (let r = 0; r < ROWS; r++) {
  const c = rowC(r), R = Math.sqrt(1 - c * c);
  const yFront = HL(c), yBack = -0.05;
  const s0 = Math.asin(Math.min(0.999, yFront / R)), s1 = Math.PI - Math.asin(Math.max(-0.999, yBack / R));
  // every row waves together (an S over the crown), so the partings stay even: the classic curved design
  const f = u => { const s = s0 + (s1 - s0) * u, x = c + 0.06 * Math.sin(Math.PI * 2 * u) * R * R, rr = Math.sqrt(Math.max(0, 1 - x * x));
    return new THREE.Vector3(x, rr * Math.sin(s), rr * Math.cos(s)); };
  const path = surfacePath(f, 0.0055);
  plait(path, { w: 0.016, rB: 0.0235, rN: 0.0142, lift: -0.003, period: 0.062, phase: r * 1.7, scale: u => 0.62 + 0.38 * sstep(0, 0.4, u) });
  rowEnds[r] = { c, end: f(1) };
}

// hanging braids: they leave the rows at the nape; the side ones fall forward around the body like over a shoulder
const HANG = [
  // row, end angle (around y, 0 = front), end height (unit dir), bead string
  [2, -0.8, -0.42, ['gold', 'woodD', 'cream', 'woodL', 'pearl']],
  [4, -0.98, -0.52, ['woodL', 'pearl', 'woodD', 'cream']],
  [6, -1.18, -0.62, ['cream', 'woodD', 'gold', 'woodL', 'pearl']],
  [8, null, -0.66, ['woodD', 'cream', 'woodL']],
  [9, null, -0.72, ['pearl', 'woodL', 'woodD', 'cream']],
  [10, null, -0.66, ['woodL', 'gold', 'cream']],
  [12, 1.18, -0.62, ['woodL', 'cream', 'woodD', 'pearl']],
  [14, 0.98, -0.52, ['pearl', 'woodD', 'gold', 'cream', 'woodL']],
  [16, 0.8, -0.42, ['woodD', 'cream', 'woodL', 'pearl']],
];
const BEAD_R = { woodL: 0.056, woodD: 0.05, cream: 0.047, pearl: 0.04, gold: 0.036 };
const BR = { w: 0.03, rB: 0.031, rN: 0.021, lift: 0.0, period: 0.105 };
const sph = new THREE.SphereGeometry(1, 40, 28), cyl = new THREE.CylinderGeometry(1, 1, 1, 40, 1, true);
HANG.forEach(([row, th1, y1, beads], hi) => {
  const e = rowEnds[row].end, y0 = e.y, th0 = Math.atan2(e.x, e.z);
  const T1 = th1 === null ? th0 + Math.sign(th0) * 0.04 : (Math.sign(th0) === Math.sign(th1) ? th1 : th1);
  const f = u => { const y = y0 + (y1 - y0) * (1 - Math.pow(1 - u, 1.5)), th = th0 + (T1 - th0) * Math.pow(u, 1.6), rr = Math.sqrt(1 - y * y);
    return new THREE.Vector3(Math.sin(th) * rr, y, Math.cos(th) * rr); };
  const path = surfacePath(f, 0.006);
  // beads take the last stretch of the path
  const len = beads.reduce((s, b) => s + BEAD_R[b] * 1.75, 0) + 0.02;
  const stop = path.A.findIndex(a => a > path.L - len);
  const scale = u => 0.75 + 0.25 * sstep(0, 0.25, u);
  plait(path, { ...BR, phase: hi * 2.1, scale }, 0, Math.min(path.P.length, stop + 8));
  let a = path.L - len + 0.006;
  const at = a => { const i = Math.min(path.P.length - 1, Math.max(1, Math.round(a / 0.006))); return { p: path.P[i], n: path.N[i], t: path.P[Math.min(i + 1, path.P.length - 1)].clone().sub(path.P[i - 1]).normalize() }; };
  // a gold cuff on the braid just above the beads
  { const q = at(a - 0.08), m = new THREE.Mesh(cyl, beadMat.gold); alignY(m, q.p.clone().addScaledVector(q.n, BR.rN * 2.6), q.t); m.scale.set(0.05, 0.034, 0.05); m.castShadow = true; inner.add(m); }
  beads.forEach(b => {
    const r = BEAD_R[b]; a += r * 0.86;
    const q = at(a), m = new THREE.Mesh(b === 'gold' ? cyl : sph, beadMat[b]);
    alignY(m, q.p.clone().addScaledVector(q.n, r + 0.006), q.t);
    if (b === 'gold') m.scale.set(r * 1.05, r * 1.1, r * 1.05);
    else if (b === 'cream') m.scale.set(r, r * 1.12, r);
    else m.scale.set(r, r * 0.8, r);
    m.castShadow = true; m.receiveShadow = true; inner.add(m);
    a += r * 0.86 + 0.004;
  });
  // the braid's loose end below the last bead
  const q = at(Math.min(path.L - 0.002, a)), side = q.t.clone().cross(q.n).normalize();
  for (const k of [-1, -0.35, 0.35, 1]) {
    const P = [], N = [];
    for (let i = 0; i <= 10; i++) { const s = i / 10; P.push(q.p.clone().addScaledVector(q.n, 0.03 + 0.006 * s).addScaledVector(q.t, -0.01 + 0.04 * s).addScaledVector(side, k * 0.008 * s)); N.push(q.n); }
    addMesh(tube(P, N, u => 0.012 * (1 - 0.55 * u), u => 0.01 * (1 - 0.55 * u), 8), hairMat);
  }
});

// baby hair: laid edges swirled at the temples, just under the hairline
for (const s of [-1, 1]) {
  const base = new THREE.Vector3(s * 0.66, 0.1, 0.74).normalize(), n0 = normalAt(base);
  const e1 = new THREE.Vector3(0, 1, 0).cross(n0).normalize().multiplyScalar(-s);  // points toward the face
  const e2 = n0.clone().cross(e1).normalize().multiplyScalar(-s);                    // points up
  const curl = [[-0.035, 0.085], [-0.03, 0.035], [-0.012, 0.0], [0.02, -0.02], [0.055, -0.016], [0.068, 0.008], [0.055, 0.026], [0.038, 0.018]];
  [[1, 0, 0], [0.84, 0.018, -0.02]].forEach(([k, ox, oy], w) => {
    const curve = new THREE.CatmullRomCurve3(curl.map(([x, y]) => new THREE.Vector3(ox + x * k, oy + y * k, 0)));
    const P = [], N = [];
    for (let i = 0; i <= 60; i++) { const c = curve.getPoint(i / 60), d = base.clone().addScaledVector(e1, c.x).addScaledVector(e2, c.y).normalize(); P.push(surf(d).addScaledVector(normalAt(d), 0.006)); N.push(normalAt(d)); }
    addMesh(tube(P, N, u => (w ? 0.0062 : 0.0078) * (1 - 0.55 * u), u => 0.0045 * (1 - 0.5 * u), 8, 20), hairMat);
  });
}

// ---------------------------------------------------------------- face
const face = new THREE.Group(); inner.add(face);
const eyeMat = new THREE.MeshPhysicalMaterial({ color: C.eye, roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.03 });
const glintMat = new THREE.MeshBasicMaterial({ color: '#FFF6EC' });
const eyes = [];
for (const s of [-1, 1]) {
  const d = new THREE.Vector3(s * 0.24, 0.05, 1).normalize(), n = normalAt(d), p = surf(d);
  const g = new THREE.Group(); orient(g, p.clone().addScaledVector(n, 0.012), new THREE.Vector3(1, 0, 0), n, 0);
  const e = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), eyeMat); e.scale.set(0.085, 0.112, 0.045); g.add(e);
  const gl = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), glintMat); gl.scale.set(0.026, 0.026, 0.01); gl.position.set(0.03, 0.045, 0.04); g.add(gl);
  // three short lashes at the outer top of the eye, flicking up and out
  [0.95, 0.62, 0.3].forEach((a, i) => {
    const ang = s > 0 ? a : Math.PI - a, ca = Math.cos(ang), sa = Math.sin(ang);
    const b = new THREE.Vector3(ca * 0.083, sa * 0.108, 0.012), L = 0.05 - i * 0.008;
    const P = [b, b.clone().add(new THREE.Vector3(ca * L * 0.55, sa * L * 0.5 + 0.004, 0.012)), b.clone().add(new THREE.Vector3(ca * L + s * 0.008, sa * L * 0.7 + 0.016, 0.016))];
    const c = new THREE.CatmullRomCurve3(P), Q = [], N = [];
    for (let k = 0; k <= 12; k++) { Q.push(c.getPoint(k / 12)); N.push(new THREE.Vector3(0, 0, 1)); }
    g.add(new THREE.Mesh(tube(Q, N, u => 0.0085 * (1 - 0.75 * u), u => 0.0065 * (1 - 0.75 * u), 8), eyeMat));
  });
  face.add(g); eyes.push(g);
}
{ // smile: smaller and softer
  const mouthMat = new THREE.MeshPhysicalMaterial({ color: '#43130A', roughness: 0.6 });
  const pts = []; for (let i = 0; i <= 24; i++) { const t = i / 24 * 2 - 1; const d = new THREE.Vector3(t * 0.085, -0.17 - 0.042 * (1 - t * t), 1).normalize(); pts.push(surf(d).addScaledVector(normalAt(d), 0.011)); }
  const N = pts.map((p, i) => normalAt(new THREE.Vector3((i / 24 * 2 - 1) * 0.085, -0.19, 1).normalize()));
  face.add(new THREE.Mesh(tube(pts, N, u => 0.017 * (0.55 + 0.45 * Math.sin(Math.PI * u)), u => 0.013 * (0.55 + 0.45 * Math.sin(Math.PI * u)), 10), mouthMat));
}
for (const s of [-1, 1]) { // cheeks: a warmer, rosier blush
  const d = new THREE.Vector3(s * 0.45, -0.11, 1).normalize(), n = normalAt(d);
  const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d');
  const gr = x.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(214,74,62,1)'); gr.addColorStop(0.6, 'rgba(214,74,62,.55)'); gr.addColorStop(1, 'rgba(214,74,62,0)');
  x.fillStyle = gr; x.fillRect(0, 0, 128, 128);
  const g = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, opacity: 0.42, depthWrite: false }));
  orient(g, surf(d).addScaledVector(n, 0.006), new THREE.Vector3(1, 0, 0), n, 0); g.scale.set(0.13, 0.085, 1); face.add(g);
}

coroinha.rotation.y = YAW;

// ---------------------------------------------------------------- life: breathing, blink, gentle look
function resize() {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
}
addEventListener('resize', resize); resize();

const clock = new THREE.Clock();
function blinkAmount(t) { const T = 3.6, x = t % T; return x < 0.14 ? Math.sin(x / 0.14 * Math.PI) : 0; }
function frame() {
  const t = STILL ? 0 : clock.getElapsedTime();
  const b = Math.sin(t * 2.1) * 0.016;
  fig.scale.set(1 - b * 0.6, 1 + b, 1 - b * 0.6);
  if (!STILL) coroinha.rotation.y = YAW + Math.sin(t * 0.5) * 0.18;
  const k = 1 - 0.9 * blinkAmount(t);
  eyes.forEach(e => e.scale.y = k);
  renderer.render(scene, camera);
  if (!STILL) requestAnimationFrame(frame);
}
frame();
window.renderAt = (yaw, t) => {
  const b = Math.sin(t * 2.1) * 0.016; fig.scale.set(1 - b * 0.6, 1 + b, 1 - b * 0.6);
  coroinha.rotation.y = yaw; const k = 1 - 0.9 * blinkAmount(t); eyes.forEach(e => e.scale.y = k);
  renderer.render(scene, camera);
};
window.__ready = true;
