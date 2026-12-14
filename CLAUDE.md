# Portfolio Visual — erickteixeira.art

Erick Teixeira's portfolio. The site is generated from Figma snapshots: `python3 build/assets.py` (media → `site/`)
then `python3 build/build.py` (HTML). Developed on branch `claude/tender-fermi-wwwi2p`. Erick uploads
`site/` to Hostinger by hand.

## Standing rules
- **Never lazy work, in anything.** Everything for Erick is done at a very high level (AAA): plan before
  executing (storyboard, references, QA), never "speed up" or simplify without redesigning. Goal: show that
  Erick + Claude Code deliver work of the best possible level. (Dec 2026: the first versions of the branding case
  motion were rejected as improvised; the approved version came from a written storyboard + the JOVI pipeline.)
- Never invent facts or numbers. Flag estimates. ("não quero que minta")
- Never change or delete Figma originals: read-only work or new sections only.
- No pills or fake buttons, text 12 px minimum, no decoration behind text, never squash logos.
- No pull request unless asked.
- On neganago.com, never click or trigger "Finalizar e enviar no Zap" / `enviarZap()`; build the message from the template in the site's code.
- No third-party brands as decoration (e.g. the YouTube logo): use generic interfaces.
- Canaltech envelopamento (site takeover) sizes: top desktop 768×250, side panels 140×350 (left and right), **top mobile 426×100** (never 320×100). Solid flat background, nothing touching the edges.
- Social media and takeover pieces are AAA level: light, glow, gradients and contrast in the Canaltech social style; never a simple, plain piece.

## Done in the Dec 2026 HTML update
- Never cut text in any language. (Case pages: a Figma one-line sentence over 40 characters hugs its width and wraps with `text-wrap: balance` instead of overflowing; rule in the Renderer in `build.py`.)
- The Figma button ("Ver protótipo", frames named `cta` / `ver o case`) was removed from every case, in the JSX and in the portfolio Figma file (V3, V4 and the CT v5 frames). Don't bring it back.

## Award and Home photo (Dec 2026)
- Erick won **Profissional do Ano em Inovação e Tecnologia** (Canaltech, Grupo Magalu, Dec 2026), for the year's AI and innovation work (not for one specific case). Also Destaque do mês (Sep 2026).
- Home hero shows it under the subtitle: Phosphor `trophy` (regular, v2.1.1, inline in `build.py` icons) + "Profissional do Ano em Inovação e Tecnologia" / "Canaltech · Grupo Magalu · 2026" (now in `build/home.py` COPY, PT and EN).
- Home photo = Erick with the trophy (portfolio Figma `4210:44`, 1200×899) in `assets/home/hero/foto-perfil.jpg`.
- Base CV has the award (PT/EN). Since Jan 2027 the site links its own resume PDFs: `LINKS['cv']` = `Erick-Teixeira-Resume.pdf` (EN) / `pt/Erick-Teixeira-Curriculo.pdf` (PT); the old Drive CV `1mZw9yVKrNZ0_J1DJngmNKSUkGXpfxWwy` is no longer on the site.

## "A documentação" videos on the cases (Dec 2026)
- Nega Nagô `13-documentacao.mp4` (script `build/motion/ds_docs/doc_nega.py`) and ThumbDrop `09-documentacao.mp4` (`doc_thumb.py`): block "A documentação, no próprio arquivo." in 05 · Sistema, right after the numbers, before the existing DS video. On Nega Nagô the old DS video block (`2230:7304` / mobile `2247:2039`, `08-design-system`) was removed from the JSX (Erick, Dec 2026: redundant with the documentation video); don't bring it back. Portfolio Figma blocks 4215:42 / 4215:47 (Nega) and 4216:42 / 4216:47 (ThumbDrop). PT-only videos for now (doc pages are in PT).

## Analytics (GA4, done Dec 2026)
GA4 `G-TM34J12CLE` with custom events in `SITE_JS` (build.py), no extra libraries: `click_linkedin`, `click_contato`
(copy e-mail / mailto), `download_curriculo` (resume PDF link), and on case pages `video_capa_play` (first play of the
page's first video, autoplay included) and `scroll_50` / `scroll_90`. Every event carries `page_path`; case pages
also carry `case` from `<body data-case>` (`CASE_SLUG` in build.py).

## Portfolio 2027 upgrade (Jan 2027, international remote roles)
- **The Home is a handwritten single responsive page, `build/home.py`** (one DOM for every width; `COPY` holds PT and EN).
  `d_home.jsx` / `m_home.jsx` are no longer used and stay only as reference. Case pages keep the Figma JSX two-view build.
- Hero layout (Erick, Dec 2026, "espremido / logos mal distribuídos"): 8-pt rhythm (name → sub 24, sub 20 px → award 32,
  award → CTAs 40, contacts pinned to the column bottom so they line up with the bio under the photo); award 16/14 px so it
  does not compete with the subtitle. Logo band = label left + the 5 logos spread edge to edge on the content grid
  (space-between), centered wrap below 1024 px. Hero photo = `assets/home/hero/foto-perfil.jpg` (new graded photo, Dec 2026).
- Home order: ThumbDrop, JOVI, CT em Campo, Nega Nagô, Branding ("five end-to-end case studies"). **Hub de links is unpublished**
  (Erick, Jan 2027): out of the Home, not built (commented out in `PAGES`), its media not copied (`assets.py`); source kept. Copy, metrics
  and tags per case in `COPY`; metrics in tabular numbers; tags are plain text (no pills).
- Sticky blurred nav: role label "SENIOR PRODUCT DESIGNER · GROWTH, SYSTEMS & AI" / "…GROWTH, SISTEMAS & IA", links
  Work/Playground/About/Resume (PT Cases/Playground/Sobre/Currículo) + EN/PT. Hero CTAs "Selected work ↓" / "View Resume".
- Logo bar "BRANDS & ECOSYSTEMS": **only brands documented in the portfolio** (Erick, Jan 2027): Magalu, Canaltech, KaBuM!,
  Netshoes, JOVI. No Apple, Samsung, Google, Nike or Motorola logos. Monochrome #39332e at .65 opacity (1 on hover), centered
  row, optical heights in `BRANDS`; PNGs from `build/logos_mono.py`, `jovi.svg` = official wordmark from the JOVI Figma
  (`v6usTb6kkYVZR6bszMThq1`, component "Logo / JOVI", node 7:23), letters only: no blue box, no "SMARTPHONE" line. Mobile: centered wrap (2 + 3).
- Playground (5 items): Lu do Magalu (wide tile; "one of the world's largest virtual influencers, 8M+ Instagram followers"),
  Gold Life UE5 (rich-boy video), Short Film AI, Gold Life AI brand content (gold-life video, the "G" logo explorations;
  replaced the Tyler study at Erick's request), physical paper craft. The school T-shirt illustration is gone; don't bring it back.
- About: "Built for cross-functional scale." / "Feito para escalar entre times.", disciplines row, journey, 3 photos with distinct alts.
  Footer: "© 2026–2027 Erick Teixeira" on every page; subtext = remote availability (same text on the case pages).
- Metadata "solo" always carries the real collaboration context (CT: aligned with sales, marketing and technology; JOVI: built on
  the design team's rules; ThumbDrop: being validated with marketing, sales and video; Hub: handed to the team that publishes).
- JOVI case says JOVI is a smartphone brand. Branding EN uses US spelling and "The breaking-news palette" (PT "Paleta de notícia urgente").
- `build.py` writes `site/sitemap.xml` (EN + PT with hreflang) and `site/robots.txt`. The old Home reveal on scroll is gone (the Home strips
  `.reveal`; see the v7 section); case pages: 2 px reading progress, scrollspy, 65ch paragraphs, accessible lightbox
  (focus moves in, Tab trapped, Esc closes, focus returns).
- QA script pattern (Playwright, 1440/1280/390, EN+PT): overflow, text ≥ 12 px, logos not clipped or squashed, links and anchors,
  EN/PT switch, resume language, LinkedIn, button contrast, reduced motion, lightbox.

## The official Home is v7 (Dec 2026, approved: "Incrível, sensacional… vamos fechar ele como novo padrão")
v7 = v6 (below, approved "Incrível, gostei muito") + row thumbnails, pointer-guided scroll and the screening-room Playground.
- No visible "Selected work" label or rule on the Home (Erick, Dec 2026: redundant; the cases start right under the brand band).
  The h2 stays for screen readers (visually hidden) and `#work` stays the anchor.
- `index.html` / `pt/index.html` = **v7**. `home_body(lang, prefix, icons, page_url, cv_url)` always writes it (no `variant`);
  `build.py` adds `data-type="service"`, the page-type/site-kind metas, `body.v2.v6.v7` and links `build/v2/v2.css`, `v2.js`,
  `v6.css`, `v7.css`, `v7.js` (copied to `site/assets/`; `v7.js` is a fork of the former `v6.js`, which was removed). Plans and
  research: `build/v2/PLANO-v6.md`, `build/v2/PLANO-v7.md`. No other test pages exist any more (v2-v7 test pages removed; Erick:
  "não precisa gerar mais nenhuma outra versão"); if old `v2.html`…`v7.html` were uploaded to Hostinger they can be deleted there.
- TASTE layer (tasteskill 2.5.1, skill "design-taste-frontend"; only its SKILL.md is synced, so its kit scripts/gate never ran; QA
  is ours): kind = service; first screen = hero + brand band alone; hero enters once on load; no scroll reveals; hover layer
  (underlines draw, buttons step/press, case media lift + zoom); moments: the theatre + word-highlight on the closing line.
- Case theatre (`v6.css` + `v7.js`): the work section pins (native scroll, no scroll-jacking); the first film opens at full content
  width and steps aside while the index comes in; the index is a fixed table (thumbnail, title, result, discipline) as tall as the
  film and never grows (the first version opened the active row and spilled into the Playground: don't bring that back); the active
  case's facts (01 / 05, summary, result + caption, tags, "View case study →") sit under the film; chapter change = clip-path curtain
  with a cream light blade, outgoing film recedes 5% and darkens; a knob on the rail rides to the active row; pointer or keyboard
  focus on a row previews its film and facts; the whole row opens the case; only the visible film plays. Mounts at >= 1024 x 620
  only when the measured layout fits (short screens such as 1366 x 657 get compact facts: summary + result); otherwise, and with
  reduced motion, the v2 chapters. The case focus ring shows for keyboard focus only (`.case:has(.case-link:focus-visible)`).
- Theatre index (v7): a still thumbnail per row (approved cover poster at 256 x 144, `video/capas/<slug>-thumb.jpg` from `assets.py`)
  takes the place of the row number (the count stays in the facts, "02 / 05"), so the index keeps the film's height; the row of
  the film on stage is lit and carries a progress line. Running thumbnails were proposed by Erick and declined with reasons
  (they compete with the big film, duplicate it and cost CPU/bandwidth; Netflix/Apple TV lists are still).
- Pointer-guided scroll (v7): a row under the pointer previews at once, then after 90 ms the page glides to that chapter on a
  critically damped spring, so the knob rides the rail; target = end of the chapter's still stretch, and for the last case the
  end of the theatre (the next scroll leaves into the Playground). Wheel/touch/scroll keys/click take over at once and release the
  preview; rows entered only because the page scrolled under a still pointer do nothing; keyboard focus on a row glides too.
- Playground = "screening room" (v7): full-bleed #202020; header unchanged; on >= 1024 when screen + reel fit the height: 5:4
  screen (native format of the pieces, never cropped) with ambient light (40 x 32 canvas from the film, smoothed, blurred, kept off
  the text: measured <= 2/255 behind the header and credits), credits as a title card (count · category, title, description,
  "Made with" from the existing copy: `pg7`, `pg7_with` in `COPY`), a reel of 5 hand-picked artwork stills (`PG_STILLS` in
  `assets.py`, `video/playground/<v>-still.jpg`) as tabs (click, arrows/Home/End, or the pointer resting 220 ms), change = cut to
  black + push-in + credits rise. **The reel runs on its own** (Erick, Dec 2026: "uma esteira de vídeos", like Netflix trailers):
  when the piece has had its time the next comes on, 5 → 1 wraps; the films are 6-7 s loops, so each piece plays whole passes
  until it has had `SHOW` = 10 s (2 passes, ~12-14.5 s; one number in `v7.js` if Erick wants it faster); the poster's line fills
  over the piece's whole time. Pause/Play button (WCAG 2.2.2) stops it, paused state persists, reduced motion starts paused;
  keyboard focus inside the reel holds it (WAI carousel pattern); a mouse click or hover pick does not. Below 1024 or when it does
  not fit: stacked screenings (film + credits, each looping). The sticky nav, the back-to-top button (its icon has an inline fill,
  hence `!important`), the scrollbar and the gutter take the room's colours while the dark section is under the nav (`body.dk`).
- Testing videos locally: `python3 -m http.server` has no HTTP range support, so seeking a video jumps back to 0 s; test timing
  with `playbackRate` instead (Hostinger serves ranges).

## Case pages: the fluidity layer (Dec 2026)
Erick asked for the Home's fluidity (the text "pulozinho" of the theatre) inside the cases, "no que faz sentido". Plan and audit:
`build/v2/PLANO-cases.md`; code `build/v2/case.css` + `case.js` (linked on case pages only) plus shared parts in `build.py`.
- Renderer marks (case pages only): `data-m="head"` on each Figma `cabeçalho` (chapter opener: number, title, line), chapter title
  `role="heading" aria-level="2"`, hero title `role="heading" aria-level="1" data-m="title"`, `data-m="media"` on picture/video wrappers.
- Head script (`HEAD_JS` in build.py): `html.cm` only on case pages with motion allowed, removed after 2.5 s if `case.js` never ran
  (`window.__cm`); without JS, with reduced motion and in print everything is simply there.
- Cover, once on load: label → title lines rise out of a mask (split by measured lines, original markup put back after 1.7 s) →
  the cover opens with the clip-path curtain + cream light blade (its own clock: 240 ms after the words or when the picture is
  decoded, max 900 ms; the visible hero img is switched to eager/high priority because the curtain's clip stopped the lazy loader)
  → what sits under the cover follows it.
- Chapter openers (`[data-m=head]`) rise 10 px in an 80 ms cascade, once, when they reach 90% of the screen. Only the opener moves:
  cards, numbers and pictures stay still (TASTE: no fade-in on every block).
- Menus: an ink line slides to the current chapter (desktop: hosted on the top bar, because some cases' link row clips; phone: inside
  the strip so it scrolls with it).
- Hover: zoomable pictures 1.025 inside their 12 px frame, "Outros projetos" cards lift 2 px and their film zooms 1.03, contact
  buttons step and press. Closing line lights word by word (largest line in `#contato`; words aria-hidden + a hidden full copy).
- Lightbox (desktop, with `cm`): the picture grows out of its exact crop and rounded frame into the lightbox (WAAPI transform +
  clip-path) and flies back on close; phone keeps the scrollable lightbox.
- Page to page (BASE_CSS + SITE_JS `pageswap` + HEAD_JS `pagereveal`, Chrome/Edge/Safari with cross-document view transitions; off
  with reduced motion): old page steps out, the new one rises 10 px, the desktop top bar stays (`site-nav`); a clicked case film (Home
  theatre stage, Home chapter media, or an "Outros projetos" card) is named `case-hero` and grows into the case cover (target path
  passed in `sessionStorage` `vt-hero`). `html{scrollbar-gutter:stable}` keeps the page still when the lightbox locks scroll.
- QA (Dec 2026): 5 cases × EN/PT × 1440/1280/1024/390/360 + reduced motion: no overflow, nothing left hidden after a full scroll, menu
  line aligned and not clipped, 0 console errors; known and older than this layer: between 1024 and 1399 px the zoomed desktop
  layout renders some 12 px labels below 12 px (zoom 0.73-0.99).

## Site v5 (Dec 2026)
- (Home order of v5 superseded by the 2027 upgrade above.)
- Branding case page `canaltech-branding.html` (page key `brand`): desktop = Figma draft `4133:91`, mobile = `4183:114`
  (built from the desktop with the mobile rules; the old `4133:301` is an unadapted JOVI copy, ignore it), both in section
  "07 · Case Canaltech Branding v4". Media in `assets/cases/canaltech-branding/` (01–10 PNG from Figma at 2×; 06 Figma Motion
  loops; `07-patterns.mp4` = both pattern loops side by side, 60 s seamless). EN in `build/src/i18n/en_brand.py`.
- Lab & Experimentos, Lu do Magalu card: "Animação com Seedance, no Higgsfield" (version not confirmed yet).
- CT em Campo case v5 mirrors Figma section 4171:98 via `build/v5_transform.py`: media 01-hero, 04-design-system,
  05-cta-correcao, 07-fluxo-ia, 07-motion, 08-funil (videos in `assets/cases/ct-em-campo/`, posters `-poster.jpg`)
  and the results static `09-resultado(-en).png` (`build/motion/ct_em_campo/resultado/resultado.py`).
  Sections: 03 Pesquisa, 04 Sistema, 05 IA, 06 Alcance, 07 Resultado (template reused). **Numbers, exact meaning (Erick, Dec 2026):**
  +63% = average time on the campaign page (before: about 51 s); 27% = visitors who arrived already decided reached the
  **buy click** 27% faster (before: 42 s on average). Checkout happens after the click on Netshoes' domain, outside our analytics,
  so there is no final conversion rate: never say "completed the purchase", "conversion" or "engagement" (Erick, Jan 2027).
  The case states this in "Sobre os números" and in 07 · Resultado; the static's label is "mais rápido até o clique de compra".
- Branding case slot `02-origem` plays the approved cover (`video/canaltech-branding/02-origem.mp4`, from `00-capa.mp4`).
- Home skills row (6 cards): Produto, Design system, IA aplicada (Figma + Higgsfield via MCP), Marca e campanha, Motion, Protótipo em código.
- Erick works alongside marketing, sales (comercial), video and **journalism**; Podcast Canaltech and CT News were requests from the journalism team.
- **Resume 2027 (international, ATS):** source `resume/build_resume.py` (EN + PT, 1 column, Inter TTF embedded so the PDF has TrueType text, never Type 3) → `node resume/render.js` → `resume/out/`; `build.py` copies them to `site/Erick-Teixeira-Resume.pdf` and `site/pt/Erick-Teixeira-Curriculo.pdf`. Validate: 2 pages, `AI` never extracted as `Al`, 4 links (mailto, site, LinkedIn, neganago.com).
- **Positioning (Dec 2026):** "Senior Product Designer · AI-Native Product Builder" (resume role line, EN and PT). Erick ships end-to-end
  by directing AI agents (never "writes code", never "full stack engineer", no database claims). Real stack facts: Gemini + PhotoRoom APIs
  (ThumbDrop, keys only in the browser), PHP endpoint → Google Calendar freeBusy (Nega Nagô, chosen over a database for cost and her
  routine), Hostinger + custom domains, GA4 custom events (portfolio). Research, target titles and the portfolio follow-up plan:
  `resume/PLANO-posicionamento-2027.md`.
- CV: base in `cv/base_cv.py` → `cv/out/Erick_Teixeira_CV_Base_{PT,EN}.pdf` (2 pages each; `node cv/render.js`).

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
11. **Visual narrative: the animation explains what happened.** Every case shows the transformation visibly,
    so the visitor understands what was done without reading. Validated in an observational test (Dec 2026) and
    approved by Erick as the standard: on JOVI the "running dots" (the AI working, pieces taking shape) stopped the
    scroll; on Nega Nagô the grayscale/wireframe vs original comparison was the most praised moment. Each case
    finds its own transformation (e.g. Podcast Canaltech: the episode photo dissolving into the brand LEDs),
    keeping principle 9.

## Approved covers (use in every HTML update)
- ThumbDrop: `assets/home/capas/thumbdrop.mp4` (+ `-en`, same video; poster = frame at 4.2 s, unchanged image), 13.7 s, script `build/motion/capa_td.py`. v3 (Dec 2026): Passo 1 = Erick's real upload (Rime on green screen, `build/motion/thumbdrop/passo1_fundo_verde.jpg`, Figma 2066:1132), "Remover fundo" blade wipes the green away; the filter step holds on the product's real "IA processando" progress card (Figma 1:804, `cartao_progresso_4x.png`, bar animated) with the AI ring on the chosen Dramático tile; ends in the feed with a BYD coda: the BYD thumb comes forward with "Publieditorial · BYD Song Pro Flex DM-i / No ar no Canaltech" + green check (say "no ar", not "aprovado", until Erick confirms the approval).
- Nega Nagô: `assets/home/capas/nega-nago.mp4` (+ `-en`, same video): frontal phone with lifted components, 9 s.
- JOVI: `assets/cases/jovi/00-capa.mp4` (+ `-en`, same video; poster `00-capa*.jpg` from 8.3 s): agent → design system → Story / takeover edges / Display → wall of the 30 pieces → "30 peças em 11 min 9 s", 10 s. Script `build/motion/capa_jovi.py`.
- Canaltech Branding (Podcast + CT News): `assets/cases/canaltech-branding/00-capa.mp4` (+ `-en`; poster from 4.5 s): a dot comes out of the Canaltech balloon and draws its own path → hand-made core (logo, colours, fonts) gives it the brand colour → the AI sparkle catches it, turns 90° and throws it → one dot becomes many and each blooms into a real piece; 8 s loop. Script `build/motion/branding/capa_branding.py` (layers exported from Figma frame "Motion · Origem", portfolio file).
- CT em Campo: `assets/home/capas/ct-em-campo.mp4` (+ `-en`, same video; poster `ct-em-campo-poster.jpg` from 8.6 s, the lifted countdown): "A Jogada" on a tactical board: Canaltech × Netshoes lockup (official logos from the project Figma) → CT em Campo is born (lockup stays as its signature) → ball through the design-system contrast fix (3,84:1 → 4,55:1) → ✦ AI unfolds the KV into the 12 real pieces → WhatsApp community → exclusive page, countdown lifts and runs → COMPRAR AGORA → goal → full-board pullback → back to the lockup; 13 s loop. Script `build/motion/ct_em_campo/capa_ct_em_campo.py`.
- CT em Campo, fluxo de IA (case; approved Dec 2026): `build/motion/ct_em_campo/ai/ai_flow.py`, 12 s loop. Campaign chat (generic UI) → the real prompt of generation fa9ada73 typed (logo + 2 references) → MCP `generate_image` → each of the 6 final KVs (Figma file CT_em_Campo, page Projeto, left column) revealed from colour dots by a light blade → each lands exactly in its real feed piece (KV at 1171×659, offset (-50,136) in the 1080×1350 piece). No raw (pre-Photoshop) versions exist in Figma: don't fake a before/after; ask Erick for the raw files.
- Nega Nagô case videos: `assets/cases/nega-nago/02…07` (frontal mockups, PT and EN versions).
- Nega Nagô `04-whatsapp.mp4` "O pedido viaja" (Dec 2026, awaiting approval; replaces the old one), 12 s loop, 16:9 slot (desktop 1160×653, mobile 336×189; was 1160×440): real neganago.com captures (`build/motion/nega_zap/cap.js`, 360×780 DPR 3, ViaCEP mocked, never clicks Zap) → each choice (crown, size, name, address, day, period, PIX, total) lifts off the screen and parks → tap "Finalizar" → the pieces fly to the second phone and fold into the lines of the real message template (generic chat UI) → ticks → loop. Demo data: Luana, Rua das Palmeiras 123 (fictitious), 19/12/2026 Manhã, PIX, Box Braids Meio das costas R$ 380,00. Script `zap_nega.py`, storyboard `PLANO.md`. Same video for EN (message stays in PT).
- Awaiting approval (Dec 2026), all from real captures, 16:9 slots (desktop 1160×653, mobile 336×189):
  - Nega Nagô `08-design-system(-en).mp4` "Do token à tela", 12 s loop: opt and button lift and fan into their real states with token tags → three screens pulse where `--terracota` is used. Script `build/motion/nega_ds/ds_nega.py` (+ `cap.js`, Playwright 360×780 DPR 3, never clicks Zap). The opt's Pressed state equals Hover, so it is left out.
  - ThumbDrop `02-quatro-estados(-en).mp4` v2 "Uma thumb, quatro camadas" (Dec 2026, replaces the v1 that looked too much like the cover), 16 s loop: the real BYD thumb as an isometric stack of real layers next to the product's real Trilha (Figma panels 1:332/1:363/1:412/1:457/1:915) → green-screen layer scanned into dots → the Gemini Dramático output descends and lands (blade) → title lines + guide → Canaltech frame line draws from the logo → stack closes into the exact final (Figma 2015:1125) → delivery card (generic UI, product tokens; EN card via LANGV=en) → empties back into the dashed dropzone. Scripts `build/motion/thumbdrop/camadas_extrair.py` (layers from Figma exports in `camadas/`) + `quatro_estados_v2.py`. Old v1 script `quatro_estados.py` kept.
  - ThumbDrop `04-biblioteca(-en).mp4` "A biblioteca vira o produto", 12 s loop: 13 components from the real library (Trilha / Moldura / Créditos / Botões) fly into the empty editor. Script `build/motion/thumbdrop/biblioteca.py`.
- **What the MCP build produced, per case (Erick, Dec 2026; use this wording in every case text):** Nega Nagô and ThumbDrop =
  the **final product** (built from Figma via MCP). CT em Campo = a **live, interactive prototype** (HTML) delivered to the
  technology team inside the project, to present it and to be used by them; don't claim the tech team used it to ship the
  campaign (unknown). The original CT prototype files are not in this repo: the CT animation uses a rebuild of the landing
  from the Figma frame (`build/motion/ct_build/page`); the ThumbDrop one likewise uses a rebuild of Passo 1 from its Figma.
- **Build animations ("Figma → MCP → código"), one per coded case. Standard character: the approved orange pixel robot**
  (from the JOVI LinkedIn post, `#D57657`, white square eyes, 4 legs) as a programmer: yellow headset instead of the hard hat,
  laptop with `</>`, code bits flying while it types, magnifier for QA. Approved layout: Figma window left (real frame + real
  layer names), code window right (editor with the site's real CSS + preview page), robot walking along the floor between them,
  MCP dotted path; story Figma read → blocks one by one (copy → pixels → laptop → pixels → page) → QA (Figma over code,
  difference goes black, real measurements) → live (page → phone, real tap) → pixels back, loop.
  - Nega Nagô `12-construcao(-en).mp4` (approved Dec 2026), 14 s: frame `415:514` of Nega_Nago_Final, 24/24 measurements
    Figma × site, tap on Long Bob (total R$ 340,00). Scripts `build/motion/nega_build/` (`cap.js`, `build_nega.py`). On the case
    it is a short block after the measurement card in 05 ("Do Figma ao ar, pelo MCP.", Figma 4194:42 / mobile 4194:47).
  - CT em Campo `10-construcao(-en).mp4` (approved Dec 2026), 16 s: tactical-board world, rebuild of frame 23:2695 coded via MCP
    (`build/motion/ct_build/`), 13/13 measurements, phone with tap on the sticky CTA. On the case: block at the end of 04 · Sistema
    ("Do Figma a um protótipo vivo, pelo MCP.", Figma 4203:42 / mobile 4203:47; v3 JSX ids). Wording: a live interactive prototype delivered to the tech team.
  - ThumbDrop `08-construcao(-en).mp4` (approved Dec 2026), 16 s: the robot follows the file's own handoff order ("PARA O CLAUDE CODE":
    tokens → componentes → telas → canvas) drawn as the product's Trilha/Passo; MCP path = the dropzone's blue dashed line; QA 15/15
    vs Figma 1:324; live part = the page's real file input placing a photo on the canvas. Scripts `build/motion/thumb_build/`
    (`cap.js`, `build_thumb.py`, `page/`). On the case: block after the two videos in 02 ("Do handoff ao editor, pelo MCP.", Figma 4202:42 / mobile 4202:47).
- Canaltech Branding, section 06 · Motion (mobile takeover 426×100, made **natively in Figma Motion** via MCP; approved Dec 2026):
  - Podcast `06-motion-podcast.mp4` (+ `-en`, poster `.jpg`), 10 s loop, Podcast file frame `84:25183` ("v2"): LEDs → episode photo, headline letter by letter **with no glow** (white→ice gradient), horizontal push to the logo screen, PODCAST/CANALTECH letter by letter, the symbol's VU acting as an equalizer. (v1 with glow, `77:25183`, was rejected.)
  - CT News `06-motion-ctnews.mp4` (+ `-en`, poster `.jpg`), 7.2 s loop, CT News file frame `91:54`: seal stamped, balloon types, NEWS box opens, letters stamped one by one, headline letter by letter.
  - In the portfolio Figma file the slots `4139:115/116` hold the poster (the Figma canvas doesn't render GIF fills); the site uses the MP4.

## Figma Motion via MCP (what we learned)
- Load the `figma-use-motion` skill. Render with `export_video` (top-level frame) and download from `blobs.figma.com` (already allowed in the environment).
- TextStagger: `timelineOffset` is ignored; the start goes in `props.delay`. One application for "in" and another for "out" on the same text works.
- Instance sublayers can't be animated: detach **only in the motion copy**, never the component.
- Vectors with a white base (e.g. the CT News NEWS letters) show a grey block at partial opacity: use opacity with `HOLD` + scale.
- QA: contact sheet + crops of the critical moments + a first-vs-last-frame diff (the loop must be ≈0).

## Podcast Canaltech: approved visual standard (Figma page 7:2)
Approved by Erick on the episode pieces (feed, story, takeover); applied to the whole project and deck.
- Episode photo dissolving into the brand LED grid (cells take the photo's colours), contrast on the photo, bloom on the LEDs.
- Midnight #0A1033 background with blue and violet ambient light.
- Headline in Big Shoulders Display Black, white→blue gradient with a glow; kicker with a cyan LED VU. Body text in Barlow.
- Deck (presentation) titles, divider titles and big numbers: soft white #FFFFFF → ice #D9EEFD gradient, **no glow** (option V2, chosen by Erick). The glow stays only on social and takeover pieces.
- Deck slides live on their own Figma page "Apresentação · PDF", 01 at the top of the layers panel, so File > Export frames to PDF gives the whole deck.
- Desktop takeover with a 100% flat border in #0A1033 (the same colour as in the site code); both side panels; mobile 426×100.
- The 16:9 cover is for the Canaltech site (not YouTube). Credit "Identidade visual por Erick Teixeira" on every deck slide.
- Lean deck: don't add slides that only repeat what a mockup already shows.

