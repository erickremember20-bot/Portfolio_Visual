"""Split the real BYD thumb states (exported from the ThumbDrop Figma file) into layers for "4 estados" v2.

Sources in camadas/ (all 1920x1080 except the Gemini output):
  1_fundo_verde.jpg      Passo 1 image, Rime on green screen (Figma 2066:1132)
  2_recorte.png          after "Remover fundo" (Figma 2017:1128, hash e8d60f9c)
  2_filtro_gemini.png    the Dramático filter, Gemini output 2752x1536 (Figma 2025:1150)
  3_texto.png            Passo 3, title applied (Figma 2031:1125)
  4_moldura.png          Passo 4, final with the Canaltech frame (Figma 2015:1125)
Everything is registered to the final frame (4_moldura) with SIFT (uniform scale + shift).
Outputs (camadas/L_*.png): verde (RGBA, only the green-screen pixels), recorte, filtro, texto (RGBA: letters + the
title's own dark shadow), texto_1..3 (one line each), moldura (RGBA: CT logo + blue line).
"""
import cv2, numpy as np, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'camadas')
rd = lambda f: cv2.imread(os.path.join(D, f))
G, R, F, T, M = rd('1_fundo_verde.jpg'), rd('2_recorte.png'), rd('2_filtro_gemini.png'), rd('3_texto.png'), rd('4_moldura.png')
W, H = 1920, 1080
sift = cv2.SIFT_create(8000)
def reg(a, b):
    ka, da = sift.detectAndCompute(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), None)
    kb, db = sift.detectAndCompute(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None)
    g = [x for x, y in cv2.BFMatcher().knnMatch(da, db, k=2) if x.distance < .7 * y.distance]
    A = np.float32([ka[x.queryIdx].pt for x in g]); B = np.float32([kb[x.trainIdx].pt for x in g])
    h, _ = cv2.findHomography(A, B, cv2.RANSAC, 2); h = h / h[2, 2]; s = (h[0, 0] + h[1, 1]) / 2
    return np.float64([[s, 0, h[0, 2]], [0, s, h[1, 2]], [0, 0, 1]])
FM = reg(F, M); RM = FM @ np.linalg.inv(reg(F, R)); GM = RM @ reg(G, R)
warp = lambda im, h: cv2.warpPerspective(im, h, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
Gm, Rm, Fm = warp(G, GM), warp(R, RM), warp(F, FM)
def save(name, im): cv2.imwrite(os.path.join(D, 'L_%s.png' % name), np.clip(im, 0, 255).astype(np.uint8))

# 1) the green screen alone: chroma key on the Passo 1 image
g = Gm.astype(np.float32); b_, g_, r_ = g[..., 0], g[..., 1], g[..., 2]
key = np.clip((g_ - np.maximum(r_, b_) - 25) / 40, 0, 1)
key = cv2.morphologyEx(key, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
key = cv2.GaussianBlur(key, (0, 0), 1.0)
save('verde', np.dstack([Gm, key * 255])); save('recorte', Rm); save('filtro', Fm); save('fundo_verde_reg', Gm)

# 2) the title: letters (white / yellow) + the title's own soft shadow
t = T.astype(np.float32)
white = (t.min(2) > 215) & (np.ptp(t, 2) < 40)
yellow = (t[..., 2] > 200) & (t[..., 1] > 185) & (t[..., 0] < 90)
core = (white | yellow).astype(np.uint8)
core[:, 1300:] = 0; core[:500] = 0                                          # title block only (bottom-left)
n, lab, st, _ = cv2.connectedComponentsWithStats(core)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] < 400: core[lab == i] = 0
band = cv2.dilate(core, np.ones((7, 7), np.uint8)).astype(bool)
bg = cv2.inpaint(T, band.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA).astype(np.float32)
cols = np.where(yellow[..., None], np.float32([0, 224, 255]), np.float32([255, 255, 255]))   # BGR fill per pixel
near_y = cv2.dilate(yellow.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
cols = np.where(near_y[..., None] & ~white[..., None], np.float32([0, 224, 255]), cols)
dv = cols - bg; a = np.clip(((t - bg) * dv).sum(2) / np.maximum((dv * dv).sum(2), 1), 0, 1) * band
lum = lambda im: cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) + 1
s = np.clip(1 - lum(bg) / lum(Fm), 0, .85)
zone = cv2.GaussianBlur(cv2.dilate(core, np.ones((161, 161), np.uint8)).astype(np.float32), (0, 0), 40)
s = cv2.GaussianBlur(s, (0, 0), 14) * zone
alpha = a + (1 - a) * s
rgb = cols * (a / np.maximum(alpha, 1e-4))[..., None]
save('texto', np.dstack([rgb, alpha * 255]))
# one image per line, by colour: BYD (white, above the yellow), SONG PRO (yellow), FLEX DM-I (white, below)
yc = np.where(yellow & core.astype(bool))[0]; ytop, ybot = yc.min(), yc.max()
lin = np.zeros((H, W), np.uint8)
ny = cv2.dilate((yellow & band).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
yy = np.mgrid[0:H, 0:W][0]
lin[(a > 0) & ny] = 2; lin[(a > 0) & ~ny & (yy < (ytop + ybot) / 2)] = 1; lin[(a > 0) & ~ny & (yy >= (ytop + ybot) / 2)] = 3
for k in (1, 2, 3):
    save('texto_%d' % k, np.dstack([cols, a * (lin == k) * 255]))
save('texto_sombra', np.dstack([np.zeros_like(t), s * 255]))

# 3) the Canaltech frame: what 4_moldura adds over 3_texto
m = M.astype(np.float32)
d = np.abs(m - t).max(2)
d[d < 14] = 0
dl = cv2.dilate(d, np.ones((9, 9), np.uint8))
fa = np.clip(d / np.maximum(dl, 1), 0, 1) * (dl > 60)
fa = np.where(dl > 60, np.clip(d / 140, 0, 1).clip(fa, 1), 0)
frgb = (m - (1 - fa[..., None]) * t) / np.maximum(fa, 1e-3)[..., None]
save('moldura', np.dstack([np.where(fa[..., None] > .02, frgb, 0), fa * 255]))

# check: the layers recompose the real states
over = lambda base, la: base * (1 - la[..., 3:] / 255) + la[..., :3] * (la[..., 3:] / 255)
rd4 = lambda f: cv2.imread(os.path.join(D, f), -1).astype(np.float32)
rT = over(Fm.astype(np.float32), rd4('L_texto.png')); rM = over(t, rd4('L_moldura.png'))
print('recompose err  T %.2f  M %.2f' % (np.abs(rT - t).mean(), np.abs(rM - m).mean()))
