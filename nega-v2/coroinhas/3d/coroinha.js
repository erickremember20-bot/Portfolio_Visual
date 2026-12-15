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
  map: bodyTex.map, normalMap: bodyTex.nmap, normalScale: new THREE.Vector2(0.28, 0.28),
  roughness: 0.7, sheen: 1, sheenColor: new THREE.Color('#FF9A62'), sheenRoughness: 0.5,
});
const footMat = bodyMat.clone(); footMat.color = new THREE.Color('#7A3E2A');

const hairTex = fibreTextures('#2A140B', '#120804', '#5A321F', 256, 256, 40);
const hairMat = new THREE.MeshPhysicalMaterial({
  color: '#FFFFFF', map: hairTex.map, normalMap: hairTex.nmap, normalScale: new THREE.Vector2(0.22, 0.22),
  roughness: 0.38, sheen: 1, sheenColor: new THREE.Color(C.hairSheen), sheenRoughness: 0.35, clearcoat: 0.25, clearcoatRoughness: 0.5,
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
  for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i); const p = shape(v); pos.setXYZ(i, p.x, p.y, p.z); }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, bodyMat); m.castShadow = true; m.receiveShadow = true; inner.add(m);
}
for (const s of [-1, 1]) { // feet
  const f = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), footMat);
  f.scale.set(0.3, 0.13, 0.32); f.position.set(s * 0.42, -1.1, 0.12); f.castShadow = true; inner.add(f);
}

// cornrows: one plait per row, built from interleaved segments along the head
function orient(obj, p, tangent, normal, tilt) {
  const z = normal.clone().normalize();
  const x = tangent.clone().addScaledVector(z, -tangent.dot(z)).normalize();
  const y = z.clone().cross(x).normalize();
  const m = new THREE.Matrix4().makeBasis(x, y, z);
  obj.quaternion.setFromRotationMatrix(m);
  obj.rotateZ(tilt);
  obj.position.copy(p);
}
{
  const ROWS = 13, A = 1.38, S0 = 0.5, S1 = Math.PI - 0.45, W = 0.19, L = 0.12;
  const seg = new THREE.SphereGeometry(1, 20, 14);
  const parts = [];
  for (let r = 0; r < ROWS; r++) {
    // straight-back cornrows: each row lies in a plane parallel to the face's centre line (x = c)
    const c = -0.9 + 1.8 * r / (ROWS - 1), R = Math.sqrt(1 - c * c);
    const dir = s => new THREE.Vector3(c, R * Math.sin(s), R * Math.cos(s));
    const yFront = 0.5 - 0.42 * c * c, yBack = -0.05;          // hairline drops at the sides, rows run to the nape
    const s0 = Math.asin(Math.min(0.999, Math.max(-0.999, yFront / R)));
    const s1 = Math.PI - Math.asin(Math.min(0.999, Math.max(-0.999, yBack / R)));
    if (yFront / R >= 0.999) continue;
    const pts = []; for (let i = 0; i <= 400; i++) { const s = s0 + (s1 - s0) * i / 400; pts.push({ s, p: surf(dir(s)) }); }
    let acc = 0, next = 0, k = 0;
    for (let i = 1; i < pts.length; i++) {
      acc += pts[i].p.distanceTo(pts[i - 1].p);
      if (acc >= next) {
        const d = dir(pts[i].s), n = normalAt(d), p = pts[i].p.clone().addScaledVector(n, W * 0.05);
        const t = pts[Math.min(i + 1, pts.length - 1)].p.clone().sub(pts[i - 1].p).normalize();
        const taper = 1 - 0.18 * (i / pts.length);
        const side = (k % 2 ? 1 : -1);
        parts.push({ p: p.addScaledVector(n.clone().cross(t).normalize(), side * W * 0.16 * taper), t, n, tilt: side * 0.62, sx: L * 0.62, sy: W * 0.27 * taper, sz: W * 0.24 * taper });
        next += L * 0.36; k++;
      }
    }
  }
  const inst = new THREE.InstancedMesh(seg, hairMat, parts.length);
  const o = new THREE.Object3D();
  parts.forEach((q, i) => { orient(o, q.p, q.t, q.n, q.tilt); o.scale.set(q.sx, q.sy, q.sz); o.updateMatrix(); inst.setMatrixAt(i, o.matrix); });
  inst.castShadow = true; inst.receiveShadow = true;
  inner.add(inst);
  // scalp between the rows reads as the body fibre; a thin darker underlay keeps the rows grounded
}

// face
const face = new THREE.Group(); inner.add(face);
const eyeMat = new THREE.MeshPhysicalMaterial({ color: C.eye, roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.03 });
const glintMat = new THREE.MeshBasicMaterial({ color: '#FFF6EC' });
const eyes = [];
for (const s of [-1, 1]) {
  const d = new THREE.Vector3(s * 0.24, 0.05, 1).normalize(), n = normalAt(d), p = surf(d);
  const g = new THREE.Group(); orient(g, p.clone().addScaledVector(n, 0.012), new THREE.Vector3(1, 0, 0), n, 0);
  const e = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), eyeMat); e.scale.set(0.085, 0.112, 0.045); g.add(e);
  const gl = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), glintMat); gl.scale.set(0.026, 0.026, 0.01); gl.position.set(0.03, 0.045, 0.04); g.add(gl);
  face.add(g); eyes.push(g);
}
{ // smile: a tube along a small arc on the surface
  const pts = []; for (let i = 0; i <= 24; i++) { const t = i / 24 * 2 - 1; const d = new THREE.Vector3(t * 0.11, -0.16 - 0.05 * (1 - t * t), 1).normalize(); pts.push(surf(d).addScaledVector(normalAt(d), 0.012)); }
  const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 48, 0.021, 12), eyeMat);
  face.add(m);
}
for (const s of [-1, 1]) { // cheeks
  const d = new THREE.Vector3(s * 0.46, -0.12, 1).normalize(), n = normalAt(d);
  const g = new THREE.Mesh(new THREE.CircleGeometry(1, 40), new THREE.MeshBasicMaterial({ color: C.blush, transparent: true, opacity: 0.22, depthWrite: false }));
  orient(g, surf(d).addScaledVector(n, 0.006), new THREE.Vector3(1, 0, 0), n, 0); g.scale.set(0.12, 0.075, 1); face.add(g);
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
