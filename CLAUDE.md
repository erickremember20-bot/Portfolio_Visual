# Portfolio Visual — erickteixeira.art

Erick Teixeira's portfolio. The site is generated from Figma snapshots: `python3 build/assets.py` (media → `site/`)
then `python3 build/build.py` (HTML). Developed on branch `claude/tender-fermi-wwwi2p`. Erick uploads
`site/` to Hostinger by hand.

## Standing rules
- Never invent facts or numbers. Flag estimates. ("não quero que minta")
- Never change or delete Figma originals: read-only work or new sections only.
- No pills or fake buttons, text 12 px minimum, no decoration behind text, never squash logos.
- No pull request unless asked.
- On neganago.com, never click or trigger "Finalizar e enviar no Zap" / `enviarZap()`; build the message from the template in the site's code.
- No third-party brands as decoration (e.g. the YouTube logo): use generic interfaces.

## Motion standard: AAA ("padrão FIFA do motion design")
Every animation (case covers, case videos, mockups) is made at the highest possible level. Reference:
the Home covers for **ThumbDrop** (`assets/home/capas/thumbdrop.mp4`) and **Nega Nagô**
(`assets/home/capas/nega-nago.mp4`), approved as the standard. Scripts in `build/motion/`.

Principles:
1. **Product only.** No stepper or captions at the bottom: real screens, real components, real data.
   Real captures (Playwright, DPR 3) or the project's own video, never a mock that looks fake.
2. **Centred composition** with even breathing room; the screen never touches the edge (camera clamped to the frame).
3. **Virtual camera that follows the action:** zoom and pan towards where something is happening, with
   smootherstep easing, holds while the action runs, and logarithmic zoom interpolation. Gentle moves; no
   back-and-forth whip pans in under ~0.4 s.
4. **Components that lift off the screen:** the element leaves its exact place in the UI, grows with an
   ease-out-back (a light overshoot), and gains a shadow that grows with height; on exit it drifts and fades.
5. **Show the intelligence:** when AI acts, signal it (cyan→violet gradient ring on the AI control,
   a light blade/beam on the effect, ✦ sparkles tied to the product's own symbol).
6. **The story ends with the result in the world** (e.g. the thumb leaving the editor and landing in the feed
   with the published pieces), not just "done".
7. **Seamless loop:** the last frame is identical to the first; the loop transition reuses the piece's own motif.
8. **Polish:** supersampling or Lanczos on zoom, light sharpening when the zoom goes up, short motion blur
   (shutter ~0.3 frame) only on camera moves, grain on generated backgrounds, 1920×1080, 30 fps, x264 crf 17–18.
9. **Each project has its own language.** Don't repeat one piece's motion in another: same quality level,
   different idea.
10. **QA before delivery:** contact sheet of the whole video, a full-resolution frame of every critical
    moment, and a check for edges, mirroring and ghosting.

## Approved covers (use in every HTML update)
- ThumbDrop: `assets/home/capas/thumbdrop.mp4` (+ `-en`, same video): AI version with the feed at the end, 11 s.
- Nega Nagô: `assets/home/capas/nega-nago.mp4` (+ `-en`, same video): frontal phone with lifted components, 9 s.
- JOVI: `assets/cases/jovi/00-capa.mp4` (+ `-en`, same video; poster `00-capa*.jpg` from 8.3 s): agent → design system → Story / takeover edges / Display → wall of the 30 pieces → "30 peças em 11 min 9 s", 10 s. Script `build/motion/capa_jovi.py`.
- Nega Nagô case videos: `assets/cases/nega-nago/02…07` (frontal mockups, PT and EN versions).
