"""Frontal virtual phone mockup + zoom panel, rendered with OpenCV at 2x."""
import cv2, numpy as np
from warp import ease_out, ease_io, writer, touch

TOP = np.array([7, 29, 75], np.float32)     # BGR of the original case backgrounds
ACC = (45, 98, 212)
BOT = np.array([1, 7, 32], np.float32)

def bg(W, H, seed=3):
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    img = TOP * (1 - y) + BOT * y
    img = np.repeat(img, W, axis=1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * .32) / W) ** 2 + ((yy - H * .45) / H) ** 2)
    img = img * (1 + .22 * np.clip(1 - r * 1.6, 0, 1)[..., None])
    rng = np.random.default_rng(seed)
    img += rng.normal(0, 1.6, img.shape).astype(np.float32)
    return img

def rrect_mask(w, h, r, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8)
    R = r * ss
    cv2.rectangle(m, (R, 0), (w * ss - R - 1, h * ss - 1), 255, -1)
    cv2.rectangle(m, (0, R), (w * ss - 1, h * ss - R - 1), 255, -1)
    for cx, cy in [(R, R), (w * ss - R - 1, R), (R, h * ss - R - 1), (w * ss - R - 1, h * ss - R - 1)]:
        cv2.circle(m, (cx, cy), R, 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255

def blend(img, x, y, layer, mask):
    h, w = mask.shape[:2]
    reg = img[y:y + h, x:x + w]
    img[y:y + h, x:x + w] = reg * (1 - mask) + layer * mask

def shadow(img, x, y, w, h, r, blur=40, alpha=.55, dy=24):
    m = np.zeros(img.shape[:2], np.float32)
    mm = rrect_mask(w, h, r)[..., 0]
    m[y + dy:y + dy + h, x:x + w] = mm
    m = cv2.GaussianBlur(m, (0, 0), blur)[..., None]
    img *= (1 - alpha * m)

class Phone:
    """screen of sw x sh px placed at (x,y); bezel drawn around it."""
    def __init__(s, x, y, sw, sh, bezel=20, radius=78):
        s.x, s.y, s.sw, s.sh, s.b, s.r = x, y, sw, sh, bezel, radius
        s.outer = rrect_mask(sw + 2 * bezel, sh + 2 * bezel, radius + bezel)
        s.ring = rrect_mask(sw + 2 * bezel - 6, sh + 2 * bezel - 6, radius + bezel - 3)
        s.scr = rrect_mask(sw, sh, radius)
        iw, ih = int(sw * .27), int(sw * .075)
        s.isl = (x + (sw - iw) // 2, y + int(sw * .035), iw, ih)
        s.islm = rrect_mask(iw, ih, ih // 2)
    def draw_body(s, img):
        X, Y = s.x - s.b, s.y - s.b
        W, H = s.sw + 2 * s.b, s.sh + 2 * s.b
        shadow(img, X, Y, W, H, s.r + s.b, blur=46, alpha=.6, dy=30)
        blend(img, X, Y, np.full((H, W, 3), (69, 62, 62), np.float32), s.outer)
        blend(img, X + 3, Y + 3, np.full((H - 6, W - 6, 3), (19, 17, 17), np.float32), s.ring)
    def draw_screen(s, img, content):
        c = cv2.resize(content, (s.sw, s.sh), interpolation=cv2.INTER_AREA).astype(np.float32)
        blend(img, s.x, s.y, c, s.scr)
        x, y, w, h = s.isl
        blend(img, x, y, np.zeros((h, w, 3), np.float32), s.islm)
    def css(s, cx, cy, vw=360, vh=780):
        return s.x + cx * s.sw / vw, s.y + cy * s.sh / vh

class Zoom:
    """panel at (px,py,pw,ph) showing region (rx,ry,rw) in content px (rh from aspect)."""
    def __init__(s, px, py, pw, ph, radius=34):
        s.px, s.py, s.pw, s.ph, s.r = px, py, pw, ph, radius
        s.m = rrect_mask(pw, ph, radius)
    def draw(s, img, content, region, phone, vw=360, vh=780, alpha=1.0, ref=None):
        rx, ry, rw = region                     # css units
        rh = rw * s.ph / s.pw
        k = content.shape[1] / vw              # content px per css
        x0, y0 = int(rx * k), int(ry * k)
        crop = content[max(0, y0):y0 + int(rh * k), max(0, x0):x0 + int(rw * k)]
        if crop.shape[0] < 2: return
        crop = cv2.resize(crop, (s.pw, s.ph), interpolation=cv2.INTER_AREA if crop.shape[1] > s.pw else cv2.INTER_CUBIC).astype(np.float32)
        if alpha <= 0: return
        # marker on the phone
        a, b = phone.css(rx, ry, vw, vh); c, d = phone.css(rx + rw, ry + rh, vw, vh)
        ov = img.copy()
        # connector lines
        for (p, q) in [((c, b), (s.px, s.py)), ((c, d), (s.px, s.py + s.ph))]:
            cv2.line(ov, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), ACC, 2, cv2.LINE_AA)
        cv2.rectangle(ov, (int(a), int(b)), (int(c), int(d)), ACC, 4, cv2.LINE_AA)
        img[:] = img * (1 - .9 * alpha) + ov * .9 * alpha
        shadow(img, s.px, s.py, s.pw, s.ph, s.r, blur=36, alpha=.5 * alpha, dy=20)
        ring = rrect_mask(s.pw + 6, s.ph + 6, s.r + 3)
        blend(img, s.px - 3, s.py - 3, np.full((s.ph + 6, s.pw + 6, 3), ACC, np.float32), ring * alpha)
        blend(img, s.px, s.py, crop, s.m * alpha)
