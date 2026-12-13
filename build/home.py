"""Home page (EN at the root, PT under /pt/): one responsive markup for every screen size.

Since the Jan 2027 update the Home no longer comes from the Figma JSX snapshots (build/src/fig/*_home.jsx stay as
reference). Same editorial identity: off-white #fbf7f4, Sofia Sans, brown neutrals, dark Playground and contact panels.
Copy lives here in both languages. Facts follow CLAUDE.md (never invent numbers; estimates are labelled).
"""
import html
import os
import re

E = html.escape

# ------------------------------------------------------------------ copy

COPY = {
    'en': {
        'skip': 'Skip to work',
        'role': 'Senior Product Designer', 'role_x': '· Growth, Systems & AI',
        'nav': [('Work', '#work'), ('Playground', '#playground'), ('About', '#about')],
        'nav_cv': 'Resume', 'nav_label': 'Main',
        'sub': 'I design digital products, brand systems, and AI workflows at scale — shipping from concept to tested code.',
        'award_t': 'Professional of the Year in Innovation & Technology',
        'award_s': 'Canaltech (Magalu Group) · 2026',
        'cta_work': 'Selected work', 'cta_cv': 'View Resume',
        'copy_label': 'Copy email address',
        'loc': 'São Paulo, Brazil (UTC-3 · US Eastern overlap) · Open to Global Remote',
        'photo_alt': 'Erick Teixeira holding his Canaltech award in front of the company’s wall of plaques, including the YouTube Gold Play Button',
        'bio': ('13 years bridging product, brand, and engineering — the last 5 at Canaltech (Magalu Group, one of LatAm’s '
                'largest retail and media ecosystems). I build agentic AI tools with Claude Code + Figma MCP and ship '
                'production front-end. Five end-to-end case studies below — including where AI decided nothing.'),
        'brands': 'Brands & ecosystems',
        'work': 'Selected work', 'view_case': 'View case study',
        'cases': {
            'thumb': ('ThumbDrop',
                      'Built and piloted an internal AI thumbnail editor so Canaltech’s teams can make on-brand YouTube '
                      'thumbnails without the design queue. Two usability rounds (6 people each), Gemini & PhotoRoom APIs, '
                      'and the credit cost shown before every click.',
                      '30 → 3 min', 'recorded production vs. Photoshop average',
                      ['Product Design', 'Usability Testing', 'Design System', 'AI APIs', 'Front-end']),
            'jovi': ('JOVI Y21 · AI Skill in Figma',
                     'Codified our design team’s specs and review rules into a reusable Claude Code + Figma MCP skill that '
                     'rolls out full campaigns from our design system. Validated on the Black Friday campaign of JOVI, a '
                     'smartphone brand: approved with zero revisions.',
                     '11 min', 'for 30 ad pieces, measured & recorded',
                     ['AI Skill', 'Claude Code', 'Figma MCP', 'Design System', 'Scale']),
            'ct': ('CT em Campo · Canaltech × Netshoes',
                   'Replaced a cluttered portal template with a dedicated World Cup sponsorship surface. Brandbook, 2-mode '
                   'design system, motion, and a live coded prototype — adopted as Canaltech’s standard format.',
                   '+63%', 'time on campaign page · 27% faster to the buy click',
                   ['Growth', 'Design System', 'Brand & Motion', 'WCAG AA', 'Front-end']),
            'nega': ('Nega Nagô',
                     'Turned a solo beauty entrepreneur’s screenshot price list, sent by DM, into a 3-step WhatsApp booking '
                     'flow live at neganago.com. Grayscale usability testing, live Google Calendar availability, and '
                     'Playwright-verified code.',
                     '2.5×', 'monthly bookings: 16 → 40 (p = 0.0018)',
                     ['UX Research', '0→1 Product', 'Design System', 'Playwright', 'Front-end']),
            'brand': ('Podcast Canaltech & CT News · Brand Systems',
                      'Two Canaltech audio and YouTube sub-brands built from a shared speech-balloon DNA. Hand-drawn cores '
                      'unfolded into patterns, social, site takeovers, and native Figma Motion via Claude MCP.',
                      '~1 day vs. ~1 wk', 'to scale an identity with AI vs. by hand (my estimate) · live in 2027',
                      ['Brand Systems', 'Figma Motion', 'Claude MCP', 'Visual Identity']),
            'links': ('Canaltech · Link Hub',
                      'Designed and coded an owned Canaltech page to replace a third-party link-in-bio: design system, LGPD '
                      'consent dialog, keyboard accessibility, and first-party telemetry in a single zero-build HTML file. '
                      'Tested and ready; not live yet.',
                      '55 KB', 'single HTML · 176 Playwright assertions · 0 dependencies',
                      ['Design System', 'Accessibility', 'Telemetry', 'Front-end']),
        },
        'pg7': {'lu_magalu': ('AI Campaign', 'Lu do Magalu'), 'rich-boy': ('3D Animation', 'Gold Life · Black Flag'),
                'avdc': ('Short Film', 'Generative AI'), 'gold-life': ('AI Animation', 'Gold Life Brand Content'),
                'will': ('Physical Craft', 'Layered Paper Art')},
        'pg7_made': 'Made with',
        'pg7_with': {'lu_magalu': 'Seedance · Higgsfield', 'rich-boy': 'Unreal Engine 5', 'avdc': 'Nano Banana 2 · Kling 3.0',
                     'gold-life': 'Nano Banana 2 · Kling 3.0', 'will': 'Paper · craft knife'},
        'pg7_pause': 'Pause', 'pg7_play': 'Play', 'pg7_list': 'Choose a piece',
        'pg_kicker': 'Playground', 'pg_title': 'Lab &<br>Experiments',
        'pg_lead': 'Testing the limits between digital and tactile. From cut paper to AI animation, the repertoire behind my design vision.',
        'tiles': [
            ('lu_magalu', 'AI Campaign · Lu do Magalu',
             'Generative AI video for Canaltech’s Black Friday featuring Lu do Magalu (one of the world’s largest virtual '
             'influencers, with 8M+ followers on Instagram) introducing Canaltech Ofertas on WhatsApp. Animated with '
             'Seedance in Higgsfield.'),
            ('rich-boy', '3D Animation · Gold Life (Unreal Engine 5)',
             '3D animation in Unreal Engine 5 for the launch of Gold Life’s Black Flag collection, highlighting how the '
             'garments wear and drape.'),
            ('avdc', 'Short Film · Generative AI',
             'Experimental short film testing a complete AI production pipeline. Concept generation with Nano Banana 2 '
             'and animation with Kling 3.0.'),
            ('gold-life', 'AI Animation · Gold Life Brand Content',
             'Gold Life brand storytelling and logo exploration with AI. Nano Banana 2 and Kling 3.0 combined to create '
             'dynamic visual narratives.'),
            ('will', 'Physical Craft · Layered Paper Art',
             'A handmade piece cut from layers of paper with a craft knife. A portrait of Will Smith as a study in volume '
             'and physical art.'),
        ],
        'about_kicker': 'About', 'about_title': 'Built for <span class="nw">cross-functional</span> scale.',
        'about_p': [
            'Over the past 5 years at Canaltech (Magalu Group), I’ve worked as the bridge between Design, Marketing, Sales, '
            'Video, Journalism, and Engineering — turning commercial constraints and editorial needs into repeatable '
            'systems. Campaigns and content I’ve directed across YouTube (3.7M), Instagram (500K+), and WhatsApp (400K+) '
            'have crossed 50M+ views, spanning global brands like Apple, Samsung, Motorola, and Huawei.',
            'Beyond shipping interfaces and design systems, I build the AI infrastructure that multiplies the team’s '
            'output — from Figma MCP skills to internal tools and hands-on workshops (including teaching AI design '
            'workflows at Visão de Cria). I work async-first: specs, tokens, and handoff notes live in the file, so a team '
            'in another time zone can pick up exactly where I left off.',
        ],
        'disc': [('Product', 'UX, UI and flow through handoff'),
                 ('Design system', 'Tokens, variants and documented states'),
                 ('Applied AI', 'AI skills and agents connected to Figma and Higgsfield via MCP'),
                 ('Brand & campaign', 'Identity, concept and rollout per channel'),
                 ('Motion', 'Figma Motion, motion graphics and AI video'),
                 ('Code prototyping', 'HTML, CSS and JS with AI, tested')],
        'traj_k': 'Journey',
        'traj': ['Art direction', 'Brand', 'Campaign', 'Product & UX/UI', 'Design system', 'AI prototyping', 'AI skills'],
        'photos': [('premio', 'Erick, in an orange shirt, with three other guests on stage at the Prêmio Canaltech awards night'),
                   ('grupo', 'Group photo of about fifty people from the team, standing and sitting on artificial grass in the office'),
                   ('time', 'Erick smiling beside a woman in a coral blouse, wearing his company badge')],
        'avail': 'Available for work',
        'contact_t': 'I design, I prototype with AI, and I tell you what didn’t work.',
        'contact_s': 'Open to international remote roles (Senior Product, Growth, Design Systems & AI) starting Q1 2027. '
                     'Based in São Paulo (UTC-3 · US Eastern overlap).',
        'copy': 'Copy email', 'cv': 'View Resume',
        'copyright': '© 2026–2027 Erick Teixeira',
        'see_case': 'Read the case study',
    },
    'pt': {
        'skip': 'Pular para os cases',
        'role': 'Senior Product Designer', 'role_x': '· Growth, Sistemas & IA',
        'nav': [('Cases', '#work'), ('Playground', '#playground'), ('Sobre', '#about')],
        'nav_cv': 'Currículo', 'nav_label': 'Principal',
        'sub': 'Desenho produtos digitais, sistemas de marca e fluxos de IA em escala — entregando do conceito ao código testado.',
        'award_t': 'Profissional do Ano em Inovação e Tecnologia',
        'award_s': 'Canaltech (Grupo Magalu) · 2026',
        'cta_work': 'Ver cases', 'cta_cv': 'Ver Currículo',
        'copy_label': 'Copiar endereço de e-mail',
        'loc': 'São Paulo, Brasil (UTC-3) · Remoto internacional e Brasil',
        'photo_alt': 'Erick Teixeira segurando o troféu do Canaltech diante da parede de placas da empresa, entre elas a placa dourada do YouTube',
        'bio': ('13 anos conectando produto, marca e engenharia — os últimos 5 no Canaltech (Grupo Magalu). Construo '
                'ferramentas e agentes de IA com Claude Code + Figma MCP e entrego front-end em produção. Abaixo, os cases '
                'documentados de ponta a ponta — inclusive onde a IA não decidiu nada.'),
        'brands': 'Marcas e ecossistemas',
        'work': 'Cases selecionados', 'view_case': 'Ver o case',
        'cases': {
            'thumb': ('ThumbDrop',
                      'Editor interno de thumbnails com IA, criado e em piloto no Canaltech, para os times fazerem a thumb '
                      'com a cara da casa sem passar pela fila do design. Duas rodadas de teste (6 pessoas cada), APIs do '
                      'Gemini e do PhotoRoom, e o custo visível antes de cada clique.',
                      '30 → 3 min', 'produção registrada vs. média no Photoshop',
                      ['Design de produto', 'Teste de usabilidade', 'Design system', 'APIs de IA', 'Front-end']),
            'jovi': ('JOVI Y21 · Skill de IA no Figma',
                     'Transformei as regras e o histórico de revisão do time em uma skill de IA reutilizável (Claude Code + '
                     'Figma MCP) que desdobra campanhas inteiras direto do design system. Validada na Black Friday da '
                     'marca de smartphones JOVI: aprovada sem ajustes.',
                     '11 min', 'para 30 peças, cronometrado e gravado',
                     ['Skill de IA', 'Claude Code', 'Figma MCP', 'Design system', 'Escala']),
            'ct': ('CT em Campo · Canaltech × Netshoes',
                   'Substituí o template compartilhado do portal por uma superfície dedicada na ativação de Copa com a '
                   'Netshoes. Brandbook, design system em 2 modos, motion e protótipo vivo em código — virou o formato '
                   'padrão da casa.',
                   '+63%', 'tempo na página · 27% mais rápido até o clique de compra',
                   ['Growth', 'Design system', 'Marca e motion', 'WCAG AA', 'Front-end']),
            'nega': ('Nega Nagô',
                     'Transformei o catálogo em print de uma trancista em um fluxo de agendamento em 3 passos no WhatsApp, '
                     'no ar em neganago.com. Testes em escala de cinza, agenda Google ao vivo e código validado em '
                     'Playwright.',
                     '2,5×', 'agendamentos/mês: 16 → 40 (p = 0,0018)',
                     ['Pesquisa UX', 'Produto 0→1', 'Design system', 'Playwright', 'Front-end']),
            'brand': ('Podcast Canaltech e CT News · Sistemas de marca',
                      'Duas sub-marcas de áudio e YouTube do Canaltech nascidas do mesmo balão. Núcleo desenhado à mão e '
                      'desdobrado em patterns, social, envelopamento e Figma Motion nativo via Claude MCP.',
                      '~1 dia vs. ~1 sem.', 'para escalar uma identidade com IA vs. à mão (estimativa minha) · no ar em 2027',
                      ['Sistemas de marca', 'Figma Motion', 'Claude MCP', 'Identidade visual']),
            'links': ('Canaltech · Hub de links',
                      'Desenhei e codifiquei uma página própria do Canaltech para substituir o link da bio alugado: design '
                      'system, painel de consentimento (LGPD), acessibilidade de teclado e telemetria própria em um único '
                      'HTML sem build. Pronta e testada, ainda não publicada.',
                      '55 KB', 'HTML único · 176 asserções em Playwright · 0 dependências',
                      ['Design system', 'Acessibilidade', 'Telemetria', 'Front-end']),
        },
        'pg7': {'lu_magalu': ('Campanha com IA', 'Lu do Magalu'), 'rich-boy': ('Animação 3D', 'Gold Life · Black Flag'),
                'avdc': ('Short film', 'IA generativa'), 'gold-life': ('Animação com IA', 'Conteúdo de marca Gold Life'),
                'will': ('Craft físico', 'Arte em camadas de papel')},
        'pg7_made': 'Feito com',
        'pg7_with': {'lu_magalu': 'Seedance · Higgsfield', 'rich-boy': 'Unreal Engine 5', 'avdc': 'Nano Banana 2 · Kling 3.0',
                     'gold-life': 'Nano Banana 2 · Kling 3.0', 'will': 'Papel · estilete'},
        'pg7_pause': 'Pausar', 'pg7_play': 'Reproduzir', 'pg7_list': 'Escolha uma peça',
        'pg_kicker': 'Playground', 'pg_title': 'Laboratório &<br>Experimentos',
        'pg_lead': 'Testando limites entre o digital e o tátil. Do papel recortado à animação por inteligência artificial, o repertório que sustenta minha visão de design.',
        'tiles': [
            ('lu_magalu', 'Campanha com IA · Lu do Magalu',
             'Vídeo feito com IA generativa para a Black Friday do Canaltech: a Lu do Magalu (uma das maiores '
             'influenciadoras virtuais do mundo, com mais de 8 milhões de seguidores no Instagram) apresentando o '
             'Canaltech Ofertas no WhatsApp. Animação com Seedance, no Higgsfield.'),
            ('rich-boy', 'Animação 3D · Gold Life (Unreal Engine 5)',
             'Animação 3D na Unreal Engine 5 para o lançamento da coleção Black Flag da Gold Life, destacando o vestir e o '
             'caimento do vestuário.'),
            ('avdc', 'Short Film · IA Generativa',
             'Short film experimental testando o pipeline completo de produção em IA. Geração de conceito com Nano Banana 2 '
             'e animação via Kling 3.0.'),
            ('gold-life', 'Animação com IA · Conteúdo de marca Gold Life',
             'Storytelling de marca e exploração do logo da Gold Life com IA. Combinação de Nano Banana 2 e Kling 3.0 '
             'para criar narrativas visuais dinâmicas.'),
            ('will', 'Craft físico · Arte em camadas de papel',
             'Quadro artesanal feito à mão com recorte em camadas de papel e estilete. Retrato do Will Smith em um estudo de '
             'volume e arte física.'),
        ],
        'about_kicker': 'Sobre', 'about_title': 'Feito para escalar entre times.',
        'about_p': [
            'Nos últimos 5 anos no Canaltech (Grupo Magalu), trabalhei como ponte entre design, marketing, comercial, vídeo, '
            'jornalismo e tecnologia — transformando restrições comerciais e necessidades editoriais em sistemas que se '
            'repetem. Campanhas e conteúdos que dirigi no YouTube (3,7M), Instagram (500K+) e WhatsApp (400K+) passaram de '
            '50 milhões de visualizações, com marcas globais como Apple, Samsung, Motorola e Huawei.',
            'Além de entregar interfaces e design systems, construo a infraestrutura de IA que multiplica a entrega do '
            'time — de skills para o Figma via MCP a ferramentas internas e workshops práticos (incluindo aulas de fluxos '
            'de design com IA no Visão de Cria). Trabalho de forma assíncrona: especificação, tokens e notas de handoff '
            'ficam no próprio arquivo, para quem está em outro fuso continuar exatamente de onde parei.',
        ],
        'disc': [('Produto', 'UX, UI e fluxo até o handoff'),
                 ('Design system', 'Tokens, variantes e estados documentados'),
                 ('IA aplicada', 'Skills e agentes de IA ligados ao Figma e ao Higgsfield via MCP'),
                 ('Marca e campanha', 'Identidade, conceito e desdobramento por canal'),
                 ('Motion', 'Figma Motion, motion graphics e vídeo com IA'),
                 ('Protótipo em código', 'HTML, CSS e JS com IA, testados')],
        'traj_k': 'Trajetória',
        'traj': ['Direção de arte', 'Marca', 'Campanha', 'Produto e UX/UI', 'Design system', 'Prototipagem com IA', 'Skills de IA'],
        'photos': [('premio', 'Erick, de camisa laranja, com outros três convidados no palco da noite do Prêmio Canaltech'),
                   ('grupo', 'Foto de grupo com cerca de cinquenta pessoas do time, em pé e sentadas sobre a grama sintética do escritório'),
                   ('time', 'Erick sorrindo ao lado de uma mulher de blusa coral, com o crachá da empresa')],
        'avail': 'Disponível para trabalhar',
        'contact_t': 'Desenho, prototipo com IA e digo o que não deu certo.',
        'contact_s': 'Disponível para projetos e oportunidades remotas (Brasil e internacional) em Design de Produto, '
                     'Growth, Sistemas e IA.',
        'copy': 'Copiar e-mail', 'cv': 'Ver Currículo',
        'copyright': '© 2026–2027 Erick Teixeira',
        'see_case': 'Ler o case',
    },
}

ORDER = ['thumb', 'jovi', 'ct', 'nega', 'brand']   # Hub de links unpublished (Erick, Jan 2027)
COVER = {'thumb': 'thumbdrop', 'jovi': 'jovi', 'ct': 'ct-em-campo', 'nega': 'nega-nago',
         'brand': 'canaltech-branding', 'links': 'ct-links'}

# Brands & ecosystems: only brands documented in the portfolio's cases (Erick, Jan 2027): the Magalu ecosystem
# (Magalu, Canaltech, KaBuM!), Netshoes (CT em Campo) and JOVI (JOVI Y21 case). Heights are optical (area-balanced),
# in px at desktop size; PNGs from build/logos_mono.py, jovi.svg = official wordmark from the campaign Figma.
BRANDS = [('magalu', 'Magalu', 'png', 22), ('canaltech', 'Canaltech', 'png', 24), ('kabum', 'KaBuM!', 'png', 25),
          ('netshoes', 'Netshoes', 'png', 18), ('jovi', 'JOVI', 'svg', 22)]
BRAND_SIZE = {'magalu': (613, 132), 'canaltech': (616, 131), 'kabum': (616, 147), 'netshoes': (616, 97),
              'jovi': (526.21, 141.73)}


def _icon(svg):
    """Figma-exported icon -> 24px box that takes the text colour."""
    svg = re.sub(r'fill="#[0-9A-Fa-f]{3,6}"', 'fill="currentColor"', svg)
    svg = re.sub(r'stroke="#[0-9A-Fa-f]{3,6}"', 'stroke="currentColor"', svg)
    return '<span class="i24" aria-hidden="true">%s</span>' % svg


def home_body(lang, prefix, icons, page_url, cv_url, variant='v6'):
    """The official Home (v6, Dec 2026): the TASTE layer of v2 (build/v2/v2.css, v2.js: hero entrance, hover layer, closing
    line) + the case theatre (build/v2/v6.css, v6.js; plan in build/v2/PLANO-v6.md). No scroll reveals.
    variant='v7' (test page, plan in build/v2/PLANO-v7.md): case rows carry a still thumbnail (data-thumb) and the
    Playground is the screening room markup (stacked screenings; build/v2/v7.js mounts the room on wide screens)."""
    c = COPY[lang]
    L = lambda s: E(s, quote=False)
    vid = lambda name: (prefix + 'video/capas/' + name + ('-en' if lang == 'en' and os.path.exists(
        os.path.join(OUT_DIR, 'video/capas/%s-en.mp4' % name)) else ''))
    ic_copy, ic_pin, ic_cv = _icon(icons['Copy:dark']), _icon(icons['MapPinSimpleArea']), _icon(icons['ReadCvLogo'])
    ic_in, ic_trophy = _icon(icons['LinkedIn_icon 1']), icons['Trophy'].replace('fill="#39332e"', 'fill="currentColor"')
    out = []

    # -- nav
    links = ''.join('<a href="%s" class="hnav-l">%s</a>' % (h, L(t)) for t, h in c['nav'])
    links += '<a href="%s" class="hnav-l" target="_blank" rel="noopener">%s</a>' % (E(cv_url), L(c['nav_cv']))
    en, pt = page_url('home', 'en'), page_url('home', 'pt')
    lang_sel = ('<div class="langsel hlang" role="group" aria-label="Language">'
                '<a href="%s" hreflang="en" lang="en" class="lang%s"%s>EN</a>'
                '<a href="%s" hreflang="pt-BR" lang="pt-BR" class="lang%s"%s>PT</a></div>') % (
        en, ' lang-on' if lang == 'en' else '', ' aria-current="true"' if lang == 'en' else '',
        pt, ' lang-on' if lang == 'pt' else '', ' aria-current="true"' if lang == 'pt' else '')
    out.append('<a class="skip" href="#work">%s</a>' % L(c['skip']))
    out.append('<header class="hnav"><div class="wrap hnav-in">'
               '<a class="hnav-role" href="#top">%s <span class="hnav-role-x">%s</span></a>'
               '<nav class="hnav-nav" aria-label="%s">%s</nav>%s</div></header>' % (
                   L(c['role']), L(c['role_x']), L(c['nav_label']), links, lang_sel))

    # -- hero (no reveal: visible at first paint)
    out.append('<main class="home" id="top">')
    out.append('<div class="first">')  # first screen = hero + brand band, alone
    out.append(
        '<section class="hero wrap rule">'
        '<div class="hero-l">'
        '%(avail)s<p class="hero-kick">%(role)s %(rolex)s</p>'
        '%(name)s'
        '<p class="hero-sub">%(sub)s</p>'
        '<div class="award"><span class="award-i" aria-hidden="true">%(trophy)s</span>'
        '<p><strong>%(at)s</strong><span>%(as)s</span></p></div>'
        '<div class="hero-cta"><a class="btn btn-p" href="#work">%(cw)s <span class="btn-arr" aria-hidden="true">↓</span></a>'
        '<a class="btn btn-s" href="%(cv)s" target="_blank" rel="noopener">%(ccv)s</a></div>'
        '<div class="hero-meta"><button type="button" class="mail" data-copy="oerickteixeira@gmail.com" aria-label="%(cl)s">'
        '%(icopy)s<span>oerickteixeira@gmail.com</span></button>'
        '<p class="loc">%(ipin)s<span>%(loc)s</span></p></div>'
        '</div>'
        '<div class="hero-r">'
        '<div class="hero-photo"><img src="%(p)simg/home/foto-perfil.jpg" alt="%(alt)s" width="1200" height="899" '
        'fetchpriority="high" decoding="async"></div>'
        '<p class="hero-bio">%(bio)s</p>'
        '</div></section>' % dict(
            name='<h1 class="hero-name"><span class="ln"><span>ERICK</span></span> <span class="ln"><span>TEIXEIRA</span></span></h1>',
            avail='',
            role=L(c['role']), rolex=L(c['role_x']), sub=L(c['sub']), trophy=ic_trophy, at=L(c['award_t']),
            **{'as': L(c['award_s'])}, cw=L(c['cta_work']), cv=E(cv_url), ccv=L(c['cta_cv']), cl=E(c['copy_label']),
            icopy=ic_copy, ipin=ic_pin, loc=L(c['loc']), p=prefix, alt=E(c['photo_alt']), bio=L(c['bio'])))

    # -- brands
    items = []
    for key, name, ext, h in BRANDS:
        w0, h0 = BRAND_SIZE[key]
        w = round(h * w0 / h0, 1)
        items.append('<li style="--w:%gpx;--h:%gpx"><img src="%simg/home/logos/%s.%s" alt="%s" width="%g" height="%g" '
                     'loading="lazy" decoding="async"></li>' % (w, h, prefix, key, ext, E(name), w, h))
    out.append('<section class="brands wrap" aria-labelledby="brands-t"><h2 class="kicker" id="brands-t">%s</h2>'
               '<ul class="brands-row">%s</ul></section>' % (L(c['brands']), ''.join(items)))
    out.append('</div>')

    # -- work
    rows = []
    for key in ORDER:
        t, d, n, cap, tags = c['cases'][key]
        v = vid(COVER[key])
        small = ' case-sm' if key == 'links' else ''
        head, _, last = t.rpartition(' ')
        title = (L(head) + ' ' if head else '') + '<span class="nw">%s <span class="case-arr" aria-hidden="true">→</span></span>' % L(last)
        rows.append(
            '<article class="case reveal%s"%s><div class="case-a">'
            '<div class="case-txt"><div class="case-top"><h3 class="case-t"><a class="case-link" href="%s">%s</a></h3>'
            '<p class="case-d">%s</p></div>'
            '<div class="case-m"><p class="case-n">%s</p><p class="case-c">%s</p></div>'
            '<ul class="case-tags">%s</ul></div>'
            '<div class="case-media"><video class="fill" muted loop playsinline autoplay preload="none" data-src="%s.mp4" '
            'poster="%s.jpg" aria-hidden="true"></video></div></div></article>' % (
                small, ' data-thumb="%svideo/capas/%s-thumb.jpg"' % (prefix, COVER[key]) if variant == 'v7' else '',
                page_url(key), title, L(d), L(n), L(cap), ''.join('<li>%s</li>' % L(x) for x in tags), v, v))
    out.append('<section class="work wrap" id="work" aria-labelledby="work-t"%s><h2 class="kicker work-k" id="work-t">%s</h2>%s</section>'
               % (' data-view="%s"' % E(c['view_case']), L(c['work']), ''.join(rows)))

    # -- playground (5 pieces: a wide first tile + a 2x2 grid, no holes)
    if variant == 'v7':
        # the screening room: stacked screenings (film 5:4 + credits) that v7.js turns into a screen + reel on wide screens
        pcs, n = [], len(c['tiles'])
        for i, (v, t, d) in enumerate(c['tiles']):
            pv = prefix + 'video/playground/' + v
            cat, name = c['pg7'][v]
            pcs.append('<article class="pc" data-still="%s-still.jpg"><div class="pc-media"><video class="fill" muted loop playsinline '
                       'autoplay preload="none" data-src="%s.mp4" poster="%s.jpg" aria-hidden="true"></video></div>'
                       '<div class="pc-cr"><p class="pc-k"><span class="pc-n">%02d / %02d</span><span class="pc-sep" aria-hidden="true">·</span>'
                       '<span>%s</span></p><h3 class="pc-t">%s</h3><p class="pc-d">%s</p>'
                       '<p class="pc-w"><span class="pc-wk">%s</span> <span>%s</span></p></div></article>' % (
                           pv, pv, pv, i + 1, n, L(cat), L(name), L(d), L(c['pg7_made']), L(c['pg7_with'][v])))
        out.append('<section class="pg pg7" id="playground" aria-labelledby="pg-t" data-pause="%s" data-play="%s" data-list="%s">'
                   '<div class="wrap"><div class="pg-head"><div><h2 class="kicker kicker-d" id="pg-t">%s</h2><p class="pg-title">%s</p></div>'
                   '<p class="pg-lead">%s</p></div><div class="pg-list">%s</div></div></section>' % (
                       E(c['pg7_pause']), E(c['pg7_play']), E(c['pg7_list']),
                       L(c['pg_kicker']), c['pg_title'], L(c['pg_lead']), ''.join(pcs)))
    else:
      tiles = []
      for i, (v, t, d) in enumerate(c['tiles']):
        pv = prefix + 'video/playground/' + v
        tiles.append('<article class="tile reveal%s"><div class="tile-media"><video class="fill" muted loop playsinline autoplay '
                     'preload="none" data-src="%s.mp4" poster="%s.jpg" aria-hidden="true"></video></div>'
                     '<div class="tile-txt"><h3>%s</h3><p>%s</p></div></article>' % (
                         ' tile-xl' if i == 0 else '', pv, pv, L(t), L(d)))
      out.append('<section class="pg wrap" id="playground" aria-labelledby="pg-t"><div class="pg-in">'
               '<div class="pg-head reveal"><div><h2 class="kicker kicker-d" id="pg-t">%s</h2><p class="pg-title">%s</p></div>'
               '<p class="pg-lead">%s</p></div><div class="pg-grid">%s</div></div></section>' % (
                   L(c['pg_kicker']), c['pg_title'], L(c['pg_lead']), ''.join(tiles)))

    # -- about
    disc = ''.join('<li><strong>%s</strong><span>%s</span></li>' % (L(a), L(b)) for a, b in c['disc'])
    traj = '<span class="traj-sep" aria-hidden="true">›</span>'.join('<span>%s</span>' % L(x) for x in c['traj'])
    photos = ''.join('<figure class="ph reveal"><img src="%simg/home/foto-%s.jpg" alt="%s" loading="lazy" decoding="async" '
                     'width="1200" height="800"></figure>' % (prefix, k, E(a)) for k, a in c['photos'])
    out.append('<section class="about wrap rule" id="about" aria-labelledby="about-t">'
               '<div class="about-head reveal"><div><h2 class="kicker" id="about-t">%s</h2><p class="about-title">%s</p></div>'
               '<div class="about-p">%s</div></div>'
               '<ul class="disc reveal">%s</ul>'
               '<p class="traj reveal"><span class="traj-k">%s</span>%s</p>'
               '<div class="photos">%s</div></section>' % (
                   L(c['about_kicker']), c['about_title'], ''.join('<p>%s</p>' % L(p) for p in c['about_p']),
                   disc, L(c['traj_k']), traj, photos))

    # -- contact
    out.append('<footer class="contact wrap" id="contact"><div class="contact-in reveal">'
               '<p class="avail"><span class="avail-dot" aria-hidden="true"></span>%s</p>'
               '<p class="contact-t">%s</p><p class="contact-s">%s</p>'
               '<div class="contact-a"><button type="button" class="btn btn-l" data-copy="oerickteixeira@gmail.com">%s<span>%s</span></button>'
               '<a class="btn btn-o" href="%s" target="_blank" rel="noopener">%s<span>%s</span></a>'
               '<a class="btn btn-o" href="https://www.linkedin.com/in/erick-teixeira-031b3a213/" target="_blank" rel="noopener">%s<span>LinkedIn</span></a></div>'
               '<div class="contact-b"><p>%s</p><p>oerickteixeira@gmail.com · São Paulo</p></div>'
               '</div></footer></main>' % (
                   L(c['avail']), L(c['contact_t']), L(c['contact_s']), ic_copy, L(c['copy']), E(cv_url),
                   ic_cv, L(c['cv']), ic_in, L(c['copyright'])))
    # no scroll reveals (TASTE: nothing fades in on scroll; the hero enters once, two dealt moments)
    return ''.join(out).replace(' reveal', '').replace('class="reveal"', '')


OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')

HOME_CSS = r"""
/* ---------- Home (single responsive markup) ---------- */
.skip{position:absolute;left:16px;top:-48px;z-index:80;background:#232323;color:#fbf7f4;padding:10px 16px;border-radius:999px;font-size:14px}
.skip:focus{top:12px}
.wrap{--pad:120px;width:100%;max-width:1400px;margin-inline:auto;padding-inline:var(--pad)}
@media (max-width:1199.98px){.wrap{--pad:64px}}
@media (max-width:1023.98px){.wrap{--pad:32px}}
@media (max-width:639.98px){.wrap{--pad:16px}}
.rule{position:relative}
.rule::after{content:"";position:absolute;left:var(--pad);right:var(--pad);bottom:0;height:1px;background:rgba(208,205,202,.55)}
.i24{position:relative;display:inline-block;width:24px;height:24px;flex-shrink:0}
.kicker{font-weight:700;font-size:14px;line-height:1.5;letter-spacing:.28px;text-transform:uppercase;color:#675d54}
.kicker-d{color:#a39383}
.nw{white-space:nowrap}
.hnav{position:sticky;top:0;z-index:40;background:rgba(251,247,244,.86);-webkit-backdrop-filter:saturate(1.2) blur(12px);backdrop-filter:saturate(1.2) blur(12px);border-bottom:1px solid transparent;transition:border-color .25s,background .25s}
.hnav.on{border-bottom-color:rgba(208,205,202,.7);background:rgba(251,247,244,.78)}
.hnav-in{display:flex;align-items:center;justify-content:space-between;gap:24px;min-height:60px}
.hnav-role{font-weight:700;font-size:14px;line-height:1.5;letter-spacing:.28px;text-transform:uppercase;color:#39332e;white-space:nowrap}
.hnav-nav{display:flex;align-items:center;gap:28px;margin-left:auto}
.hnav-l{font-size:15px;line-height:1.5;letter-spacing:.3px;color:#675d54;transition:color .2s;padding:6px 0}
.hnav-l:hover,.hnav-l[aria-current="true"]{color:#232323}
.hlang{display:flex;border:1px solid #d0cdca;border-radius:999px;padding:2px;flex-shrink:0}
.hlang .lang{color:#675d54}
.hlang .lang.lang-on{color:#fbf7f4}
.home{display:block}
.hero{display:grid;grid-template-columns:minmax(0,1fr) 480px;gap:80px;align-items:stretch;padding-top:56px;padding-bottom:64px}
.hero-l{display:flex;flex-direction:column;min-width:0}
.hero-kick{display:none}
.hero-name{font-weight:900;font-size:clamp(48px,6.15vw,88px);line-height:1;letter-spacing:.02em;color:#39332e}
.hero-sub{margin-top:24px;font-size:20px;line-height:1.5;letter-spacing:.2px;color:#4d453e;max-width:30em;text-wrap:pretty}
.award{display:flex;gap:12px;align-items:flex-start;margin-top:32px;color:#39332e}
.award-i{width:24px;height:24px;flex-shrink:0;display:block;margin-top:1px}
.award p{display:flex;flex-direction:column;gap:2px}
.award strong{font-weight:700;font-size:16px;line-height:1.5;letter-spacing:.32px}
.award span{font-size:14px;line-height:1.5;letter-spacing:.28px;color:#675d54}
.hero-cta{display:flex;flex-wrap:wrap;gap:12px;margin-top:40px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;height:48px;padding:0 24px;border-radius:999px;font-weight:700;font-size:16px;line-height:1.5;letter-spacing:.32px;white-space:nowrap;transition:background .2s,color .2s,border-color .2s,transform .2s}
.btn-p{background:#232323;color:#fbf7f4}
.btn-p:hover{background:#39332e}
.btn-arr{display:inline-block;transition:transform .3s cubic-bezier(.22,1,.36,1)}
.btn-p:hover .btn-arr{transform:translateY(3px)}
.btn-s{border:1.5px solid #232323;color:#232323}
.btn-s:hover{background:#232323;color:#fbf7f4}
.hero-meta{display:flex;flex-direction:column;align-items:flex-start;gap:4px;margin-top:auto;padding-top:32px}
.mail{display:inline-flex;align-items:center;gap:8px;font-size:16px;line-height:1.5;letter-spacing:.32px;color:#232323;padding:4px 0;border-bottom:1px solid transparent;transition:border-color .2s}
.mail .i24{width:20px;height:20px;color:#39332e}
.mail:hover{border-bottom-color:#232323}
.loc{display:inline-flex;align-items:center;gap:8px;font-size:15px;line-height:1.5;letter-spacing:.3px;color:#39332e}
.loc .i24{width:20px;height:20px}
.hero-photo{position:relative;aspect-ratio:4/3;border-radius:12px;overflow:hidden;background:#d0cdca}
.hero-photo img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale(1.07);transform-origin:64% 44%;filter:saturate(.92) contrast(1.03)}
.hero-bio{margin-top:24px;font-size:16px;line-height:1.5;letter-spacing:.32px;color:#675d54;text-wrap:pretty}
.brands{display:grid;grid-template-columns:auto minmax(0,1fr);align-items:center;gap:80px;padding-top:40px;padding-bottom:24px}
.brands .kicker{font-size:12px;letter-spacing:.96px;white-space:nowrap}
.brands-row{list-style:none;display:flex;align-items:center;justify-content:space-between;gap:24px}
.brands-row li{display:flex;align-items:center;justify-content:center;height:40px;flex:0 0 auto}
.brands-row img{width:var(--w);height:var(--h);object-fit:contain;opacity:.65;transition:opacity .25s}
.brands-row li:hover img{opacity:1}
.work{position:relative;padding-top:8px;padding-bottom:16px}
.work-k{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}  /* Erick, Dec 2026: no visible 'Selected work' label or rule; the cases start right under the brand band */
.case{position:relative;border-bottom:1px solid rgba(208,205,202,.55)}
.case-link::after{content:"";position:absolute;inset:0;z-index:1}
.case-link:focus-visible{outline:none}
.case:has(.case-link:focus-visible){outline:2px solid #232323;outline-offset:4px;border-radius:6px}
.case-a{display:flex;gap:48px;padding:40px 0;color:#232323}
.case-txt{flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:24px}
.case-top{display:flex;flex-direction:column;gap:10px;max-width:470px}
.case-t{font-weight:700;font-size:20px;line-height:1.2;letter-spacing:.4px}
.case-arr{display:inline-block;margin-left:4px;transition:transform .4s cubic-bezier(.22,1,.36,1)}
.case-d{font-weight:300;font-size:16px;line-height:1.5;letter-spacing:.32px;text-wrap:pretty}
.case-m{margin-top:auto}
.case-n{font-weight:900;font-size:40px;line-height:1.1;letter-spacing:.8px;font-variant-numeric:tabular-nums}
.case-c{margin-top:6px;font-weight:300;font-size:14px;line-height:1.5;letter-spacing:.28px;font-variant-numeric:tabular-nums}
.case-tags{list-style:none;display:flex;flex-wrap:wrap;gap:6px 20px;font-size:12px;line-height:1.5;letter-spacing:.72px;text-transform:uppercase;color:#675d54}
.case-media{position:relative;flex:0 0 56%;aspect-ratio:650/366;border-radius:12px;overflow:hidden;background:#d0cdca;align-self:flex-start}
.case-media video{transition:transform .4s ease}
.case:hover .case-media video,.case:focus-within .case-media video{transform:scale(1.02)}
.case:hover .case-arr,.case:focus-within .case-arr{transform:translateX(4px)}
.case-media{transition:box-shadow .4s ease}
.case:hover .case-media{box-shadow:0 14px 34px -18px rgba(35,35,35,.45)}
.case-sm .case-media{flex-basis:38%}
.case-sm .case-n{font-size:32px}
.case-sm .case-a{padding:32px 0}
.case:last-child{border-bottom:0}
.pg{padding-top:24px;padding-bottom:24px}
.pg-in{background:#202020;border-radius:12px;padding:80px}
.pg-head{display:flex;align-items:flex-end;justify-content:space-between;gap:40px;margin-bottom:48px}
.pg-title{margin-top:12px;font-weight:800;font-size:clamp(36px,4.45vw,64px);line-height:1.1;letter-spacing:.02em;color:#fbf7f4}
.pg-lead{max-width:354px;font-size:16px;line-height:1.5;letter-spacing:.32px;color:#a39383}
.pg-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}
.tile{display:flex;flex-direction:column;border-radius:12px;overflow:hidden;background:linear-gradient(117.8deg,#161616 51%,#323232 100%)}
.tile-media{position:relative;aspect-ratio:5/4;background:#232323;overflow:hidden}
.tile-txt{display:flex;flex-direction:column;gap:12px;padding:20px 24px 24px}
.tile h3{font-weight:700;font-size:20px;line-height:1.2;letter-spacing:.4px;color:#fbf7f4}
.tile p{font-size:16px;line-height:1.5;letter-spacing:.32px;color:#a39383;text-wrap:pretty}
.tile-xl{grid-column:1/-1;flex-direction:row}
.tile-xl .tile-media{flex:0 0 calc(50% - 12px)}
.tile-xl .tile-txt{justify-content:flex-end;padding:40px;gap:16px}
.tile-xl h3{font-size:28px}
.tile-xl p{font-size:18px;max-width:30em}
.about{padding-top:96px;padding-bottom:64px}
.about-head{display:grid;grid-template-columns:minmax(0,1fr) 460px;gap:48px;align-items:start}
.about-title{margin-top:16px;font-weight:800;font-size:clamp(36px,4.45vw,64px);line-height:1.1;letter-spacing:.02em;color:#39332e}
.about-p{display:flex;flex-direction:column;gap:16px;font-size:16px;line-height:1.6;letter-spacing:.32px;color:#675d54;padding-top:40px;text-wrap:pretty}
.disc{list-style:none;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));margin-top:64px;border:1px solid #99928c;border-radius:12px;overflow:hidden}
.disc li{display:flex;flex-direction:column;gap:8px;padding:20px}
.disc li+li{border-left:1px solid #99928c}
.disc strong{font-weight:700;font-size:16px;line-height:1.5;letter-spacing:.32px;color:#39332e}
.disc span{font-size:14px;line-height:1.5;letter-spacing:.28px;color:#675d54}
.traj{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin-top:40px;font-size:15px;line-height:1.5;letter-spacing:.3px;color:#39332e}
.traj-k{font-weight:700;font-size:14px;letter-spacing:.28px;text-transform:uppercase;color:#675d54;margin-right:8px}
.traj-sep{color:#99928c}
.photos{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin-top:48px}
.ph{position:relative;aspect-ratio:3/2;border-radius:8px;overflow:hidden;background:#d0cdca}
.ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.contact{padding-top:64px;padding-bottom:120px}
.contact-in{background:#232323;border-radius:16px;padding:40px 56px;color:#fbf7f4}
.avail{display:flex;align-items:center;gap:9px;font-weight:700;font-size:14px;line-height:1.5;letter-spacing:.28px;text-transform:uppercase;color:#a39383}
.avail-dot{width:8px;height:8px;border-radius:50%;background:#14ff7e}
.contact-t{margin-top:36px;max-width:820px;font-weight:800;font-size:clamp(32px,4.45vw,64px);line-height:1.1;letter-spacing:.02em}
.contact-s{margin-top:36px;max-width:700px;font-weight:700;font-size:20px;line-height:1.35;letter-spacing:.4px}
.contact-a{display:flex;flex-wrap:wrap;gap:12px;margin-top:58px}
.btn-l{background:#fbf7f4;color:#232323}
.btn-l:hover{background:#eeeae2}
.btn-o{border:1px solid #fbf7f4;color:#fbf7f4}
.btn-o:hover{background:#fbf7f4;color:#232323}
.contact-b{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-top:36px;padding-top:36px;border-top:1px solid #39332e;font-size:12px;line-height:1.5;letter-spacing:.24px;color:#a39383}
/* reveal: only when JS runs; reduced motion shows everything at once */
.js .reveal{opacity:0;transform:translateY(14px);transition:opacity 480ms cubic-bezier(.22,1,.36,1),transform 480ms cubic-bezier(.22,1,.36,1);transition-delay:var(--rd,0ms)}
.js .reveal.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){
  .js .reveal{opacity:1;transform:none;transition:none}
  .case-media video,.case-arr,.btn-arr,.brands-row img{transition:none}
  .case:hover .case-media video,.case:hover .case-arr,.case:focus-within .case-media video,.case:focus-within .case-arr{transform:none}
}
@media (min-width:1200px) and (max-width:1359.98px){.hero{grid-template-columns:minmax(0,1fr) 440px;gap:64px}}
@media (max-width:1199.98px){
  .hero{grid-template-columns:minmax(0,1fr) 400px;gap:48px}
  .brands{gap:48px}
  .about-head{grid-template-columns:minmax(0,1fr) 400px}
  .disc{grid-template-columns:repeat(3,minmax(0,1fr))}
  .disc li+li{border-left:0}
  .disc li{border-top:1px solid #99928c}
  .disc li:nth-child(-n+3){border-top:0}
  .disc li:not(:nth-child(3n+1)){border-left:1px solid #99928c}
  .pg-in{padding:56px}
}
@media (max-width:1023.98px){
  .hnav-in{min-height:56px}
  .hnav-role{display:none}
  .hnav-nav{margin-left:0;gap:20px}
  .hero{grid-template-columns:1fr;gap:32px;padding-top:28px;padding-bottom:48px}
  .hero-meta{margin-top:0}
  .brands{grid-template-columns:1fr;gap:20px;padding-top:32px;padding-bottom:32px}
  .brands .kicker{text-align:center}
  .brands-row{justify-content:center;flex-wrap:wrap;gap:20px 48px}
  .hero-kick{display:block;font-weight:700;font-size:12px;line-height:1.5;letter-spacing:.96px;text-transform:uppercase;color:#675d54;margin-bottom:12px}
  .hero-r{display:flex;flex-direction:column}
  .case-a{flex-direction:column-reverse;gap:20px;padding:32px 0}
  .case-media,.case-sm .case-media{flex-basis:auto;width:100%}
  .case-top{max-width:none}
  .pg-head{flex-direction:column;align-items:flex-start;gap:16px}
  .tile-xl{flex-direction:column}
  .tile-xl .tile-media{flex:none}
  .tile-xl .tile-txt{padding:20px 24px 24px}
  .tile-xl h3{font-size:20px}
  .tile-xl p{font-size:16px}
  .about{padding-top:64px}
  .about-head{grid-template-columns:1fr;gap:16px}
  .about-p{padding-top:0}
  .contact-in{padding:32px}
}
@media (max-width:767.98px){
  .brands-row{gap:18px 22px}
  .brands-row img{width:calc(var(--w)*.9);height:calc(var(--h)*.9)}
  .pg-grid{grid-template-columns:1fr}
  .disc{grid-template-columns:1fr 1fr}
  .disc li{border-left:0!important;border-top:1px solid #99928c!important}
  .disc li:nth-child(-n+2){border-top:0!important}
  .disc li:nth-child(2n){border-left:1px solid #99928c!important}
  .photos{grid-template-columns:1fr;gap:12px}
}
@media (max-width:639.98px){
  .hnav-nav{gap:14px}
  .hnav-l{font-size:14px;letter-spacing:.2px}
  .hero-sub{font-size:18px;margin-top:20px}
  .award{margin-top:24px}
  .hero-cta{margin-top:28px}
  .hero-meta{padding-top:24px}
  .case-n{font-size:34px}
  .pg-in{padding:28px 16px 16px}
  .pg-grid{gap:16px}
  .tile-txt,.tile-xl .tile-txt{padding:16px 16px 20px}
  .contact{padding-bottom:80px}
  .contact-in{padding:28px 20px}
  .contact-s{font-size:18px}
  .contact-a{margin-top:32px}
  .contact-a .btn{flex:1 1 100%}
}
@media (max-width:379.98px){
  .hnav-nav{gap:10px}
  .hnav-l{font-size:13px;letter-spacing:0}
}
"""
