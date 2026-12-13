#!/usr/bin/env python3
"""Copies and optimizes repo assets into site/ (images -> webp/jpg, videos -> muted h264 + poster)."""
import os
import shutil
import subprocess
import sys
import urllib.request

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'assets')
OUT = os.path.join(ROOT, 'site')

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    FFMPEG = 'ffmpeg'

# canaltech-link-hub (and its cover video/capas/ct-links) is unpublished since Jan 2027 (Erick): media not copied
UNPUBLISHED_COVERS = ('ct-links',)
# frame (s) of each Playground piece used as its artwork in the v7 screening room reel (expressive face / finished piece)
PG_STILLS = {'lu_magalu': 3.0, 'rich-boy': 0.2, 'avdc': 0.5, 'gold-life': 0.5, 'will': 6.8}
CASES = ['nega-nago', 'thumbdrop', 'ct-em-campo', 'jovi', 'canaltech-branding']
FONTS = {
    'sofia-sans-latin.woff2': 'https://fonts.gstatic.com/s/sofiasans/v20/Yq6R-LCVXSLy9uPBwlATrOF6kg.woff2',
    'sofia-sans-latin-ext.woff2': 'https://fonts.gstatic.com/s/sofiasans/v20/Yq6R-LCVXSLy9uPBwlATrO96kigt.woff2',
}


def need(src, dst):
    return not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src)


def img(src, dst, fmt, quality, max_w=None):
    if not need(src, dst):
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(src)
    if max_w and im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    if fmt == 'jpg':
        im.convert('RGB').save(dst, 'JPEG', quality=quality, optimize=True, progressive=True)
    elif fmt == 'webp':
        im.save(dst, 'WEBP', quality=quality, method=6)
    else:
        im.save(dst, 'PNG', optimize=True)
    print('img', os.path.relpath(dst, OUT), im.size, os.path.getsize(dst) // 1024, 'KB')


def video(src, dst_base, max_w, crf, poster=None):
    mp4, jpg = dst_base + '.mp4', dst_base + '.jpg'
    if not need(src, mp4) and os.path.exists(jpg):
        return
    os.makedirs(os.path.dirname(mp4), exist_ok=True)
    vf = "scale='min(%d,iw)':-2" % max_w
    subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-i', src, '-an', '-vf', vf, '-c:v', 'libx264',
                    '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                    '-movflags', '+faststart', mp4], check=True)
    if poster and os.path.exists(poster):
        img(poster, jpg, 'jpg', 86, max_w)
    else:
        subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-i', mp4, '-frames:v', '1', '-q:v', '3', jpg], check=True)
    print('vid', os.path.relpath(mp4, OUT), os.path.getsize(mp4) // 1024, 'KB')


def main():
    # fonts
    fd = os.path.join(OUT, 'fonts')
    os.makedirs(fd, exist_ok=True)
    for name, url in FONTS.items():
        p = os.path.join(fd, name)
        if not os.path.exists(p):
            urllib.request.urlretrieve(url, p)
            print('font', name)

    # shared
    for f in ('favicon.svg', 'og-image.jpg'):
        src = os.path.join(A, 'shared', f)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(OUT, f))
    shutil.copy2(os.path.join(ROOT, 'build', 'htaccess'), os.path.join(OUT, '.htaccess'))

    # home
    h = os.path.join(A, 'home')
    img(os.path.join(h, 'hero', 'foto-perfil.jpg'), os.path.join(OUT, 'img/home/foto-perfil.jpg'), 'jpg', 86, 1200)
    for n in ('premio', 'grupo', 'time'):
        img(os.path.join(h, 'sobre', 'foto-%s.png' % n), os.path.join(OUT, 'img/home/foto-%s.jpg' % n), 'jpg', 86, 1200)
    for n in ('kabum', 'netshoes', 'canaltech', 'motorola', 'magalu'):
        img(os.path.join(h, 'logos', 'logo-%s.png' % n), os.path.join(OUT, 'img/home/logo-%s.png' % n), 'png', None)
    # one-colour logo set for the Home brands bar (build/logos_mono.py)
    os.makedirs(os.path.join(OUT, 'img/home/logos'), exist_ok=True)
    for f in sorted(os.listdir(os.path.join(h, 'logos', 'mono'))):
        shutil.copy2(os.path.join(h, 'logos', 'mono', f), os.path.join(OUT, 'img/home/logos', f))

    # cases
    for c in CASES:
        d = os.path.join(A, 'cases', c)
        for f in sorted(os.listdir(d)):
            if f.endswith('.png') and f[:2].isdigit():
                img(os.path.join(d, f), os.path.join(OUT, 'img', c, f[:-4].replace('-TEMP', '') + '.webp'), 'webp', 90, 2400)

    # videos
    pg = os.path.join(h, 'playground')
    for f in sorted(os.listdir(pg)):
        if f.endswith('.mp4'):
            video(os.path.join(pg, f), os.path.join(OUT, 'video/playground', f[:-4]), 1000, 24)
    video(os.path.join(A, 'cases/thumbdrop/video-v1.mp4'), os.path.join(OUT, 'video/thumbdrop/video-v1'), 1200, 24)
    video(os.path.join(A, 'cases/thumbdrop/video-v2.mp4'), os.path.join(OUT, 'video/thumbdrop/video-v2'), 1200, 24)
    # ThumbDrop: animated versions of case images (same name as the PNG; '-en' = English labels)
    td = os.path.join(A, 'cases/thumbdrop')
    for f in sorted(os.listdir(td)):
        if f.endswith('.mp4') and f[:2].isdigit():
            base = f[:-4]
            video(os.path.join(td, f), os.path.join(OUT, 'video/thumbdrop', base), 1920, 23, os.path.join(td, base + '-poster.jpg'))
    video(os.path.join(A, 'cases/ct-em-campo/07-motion.mp4'), os.path.join(OUT, 'video/ct-em-campo/motion'), 1920, 23)
    # CT em Campo: case animations (same name as the image layer they replace; poster = <name>-poster.jpg)
    c = os.path.join(A, 'cases/ct-em-campo')
    for f in sorted(os.listdir(c)):
        if f.endswith('.mp4') and f[:2].isdigit() and f != '07-motion.mp4':
            base = f[:-4]
            video(os.path.join(c, f), os.path.join(OUT, 'video/ct-em-campo', base), 1920, 23, os.path.join(c, base + '-poster.jpg'))
    # Canaltech Branding: Figma Motion loops (06, mobile takeover) and the two patterns side by side (07)
    c = os.path.join(A, 'cases/canaltech-branding')
    for base in ('06-motion-podcast', '06-motion-ctnews', '07-patterns'):
        video(os.path.join(c, base + '.mp4'), os.path.join(OUT, 'video/canaltech-branding', base), 1920, 23, os.path.join(c, base + '.png'))
    # 02 · origem: the approved Branding cover (Motion · Origem flow) plays in place of the static flow
    video(os.path.join(c, '00-capa.mp4'), os.path.join(OUT, 'video/canaltech-branding', '02-origem'), 1920, 20, os.path.join(c, '00-capa.jpg'))
    # JOVI: looping animations (desktop + vertical mobile versions), each with its own poster
    j = os.path.join(A, 'cases/jovi')
    for f in sorted(os.listdir(j)):
        if f.endswith('.mp4') and f[:2].isdigit() and not f.startswith('00-'):
            base = f[:-4]
            mob = '-mobile' in base   # '-en' = English version (texts inside the animation)
            poster = os.path.join(j, base + ('.jpg' if mob else '-poster.jpg'))
            video(os.path.join(j, f), os.path.join(OUT, 'video/jovi', base), 672 if mob else 1920, 23, poster)
    for sfx in ('', '-en'):
        video(os.path.join(j, '00-capa%s.mp4' % sfx), os.path.join(OUT, 'video/capas/jovi' + sfx), 1300, 24, os.path.join(j, '00-capa%s.jpg' % sfx))
    # Nega Nagô: animated versions of case images (same name as the PNG; '-en' = English texts)
    n = os.path.join(A, 'cases/nega-nago')
    for f in sorted(os.listdir(n)):
        if f.endswith('.mp4') and f[:2].isdigit():
            base = f[:-4]
            w = 1920 if base.startswith(('04-', '05-')) else 1600
            video(os.path.join(n, f), os.path.join(OUT, 'video/nega-nago', base), w, 23, os.path.join(n, base + '-poster.jpg'))
    capas = os.path.join(h, 'capas')
    if os.path.isdir(capas):
        for f in sorted(os.listdir(capas)):
            if f.startswith(UNPUBLISHED_COVERS):
                continue
            if f.endswith('.mp4'):
                poster = os.path.join(capas, f[:-4] + '-poster.jpg')
                video(os.path.join(capas, f), os.path.join(OUT, 'video/capas', f[:-4]), 1300, 24, poster)
            elif f.endswith(('-poster.png', '-poster.jpg')) and not os.path.exists(os.path.join(capas, f.rsplit('-poster', 1)[0] + '.mp4')):
                img(os.path.join(capas, f), os.path.join(OUT, 'video/capas', f.rsplit('-poster', 1)[0] + '.jpg'), 'jpg', 88, 1300)

    # v7 test Home: small stills of the approved cover posters for the case index (256 x 144), and the hand-picked
    # artwork frame of each Playground piece for the screening room's reel (480 x 384; Netflix: artwork drives choice)
    for slug in ('thumbdrop', 'jovi', 'ct-em-campo', 'nega-nago', 'canaltech-branding'):
        src = os.path.join(OUT, 'video/capas', slug + '.jpg')
        if os.path.exists(src):
            img(src, os.path.join(OUT, 'video/capas', slug + '-thumb.jpg'), 'jpg', 84, 256)
    for v, t in PG_STILLS.items():
        src, dst = os.path.join(pg, v + '.mp4'), os.path.join(OUT, 'video/playground', v + '-still.jpg')
        if need(src, dst):
            subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-ss', str(t), '-i', src, '-frames:v', '1',
                            '-vf', 'scale=480:-2:flags=lanczos', '-q:v', '3', dst], check=True)
            print('still', os.path.relpath(dst, OUT))


if __name__ == '__main__':
    main()
