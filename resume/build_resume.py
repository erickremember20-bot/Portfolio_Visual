#!/usr/bin/env python3
"""International resume (EN) + Brazilian version (PT), ATS-friendly, 1 column.

    python3 resume/build_resume.py          # writes resume/resume-en.html and resume/resume-pt.html
    node resume/render.js                   # -> resume/out/Erick-Teixeira-Resume.pdf, Erick-Teixeira-Curriculo.pdf
build/build.py copies the PDFs to site/ (EN at the root, PT in /pt/).
Rule: content is fact-checked against the portfolio; never add claims.
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))

CSS = """
@font-face{font-family:'InterR';src:url(fonts/inter-latin-ext-400-normal.woff2) format('woff2');font-weight:400;font-style:normal}
@font-face{font-family:'InterR';src:url(fonts/inter-latin-400-normal.woff2) format('woff2');font-weight:400;font-style:normal}
@font-face{font-family:'InterR';src:url(fonts/inter-latin-ext-600-normal.woff2) format('woff2');font-weight:600;font-style:normal}
@font-face{font-family:'InterR';src:url(fonts/inter-latin-600-normal.woff2) format('woff2');font-weight:600;font-style:normal}
@font-face{font-family:'InterR';src:url(fonts/inter-latin-ext-700-normal.woff2) format('woff2');font-weight:700;font-style:normal}
@font-face{font-family:'InterR';src:url(fonts/inter-latin-700-normal.woff2) format('woff2');font-weight:700;font-style:normal}
@page{size:A4;margin:15mm 15mm 14mm}
*{box-sizing:border-box;margin:0;padding:0}
html{background:#FFFFFF}
body{font-family:'InterR','Liberation Sans',Arial,sans-serif;color:#111111;background:#FFFFFF;font-size:8.9pt;line-height:1.42;
  font-variant-ligatures:no-common-ligatures no-discretionary-ligatures;
  -webkit-print-color-adjust:exact;print-color-adjust:exact}
a{color:inherit;text-decoration:none}
h1{font-size:21pt;font-weight:700;letter-spacing:.02em;line-height:1.1}
.role{font-size:11pt;font-weight:600;margin-top:4px}
.focus{color:#444444;margin-top:2px}
.contact{color:#444444;margin-top:5px}
h2{font-size:9pt;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#111111;
  border-bottom:1px solid #111111;padding-bottom:3px;margin:13px 0 6px;break-after:avoid}
.job{break-inside:avoid-page}
.job-h{margin-top:9px;break-after:avoid}
.job-t{font-weight:700}
.job-r{font-style:italic}
.job-m{color:#444444;font-variant-numeric:tabular-nums}
.num{font-variant-numeric:tabular-nums}
.job-d{color:#444444;font-style:italic;margin-top:1px}
ul{padding-left:13px;margin-top:3px}
li{margin:2.4px 0;break-inside:avoid}
li b{font-weight:600}
p.sk{margin:2.4px 0}
.edu p{margin:2px 0}
@media print{body{font-size:8.9pt}}
"""

def esc(s):
    return s

def build(T):
    h = ['<!doctype html><html lang="%s"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>'
         % (T['lang'], T['title'], CSS)]
    h.append('<header><h1>ERICK TEIXEIRA</h1><div class="role">%s</div><div class="focus">%s</div>' % (T['role'], T['focus']))
    h.append('<div class="contact">%s</div>' % T['loc'])
    h.append('<div class="contact"><a href="mailto:oerickteixeira@gmail.com">oerickteixeira@gmail.com</a> · '
             '<a href="https://erickteixeira.art">erickteixeira.art</a> · '
             '<a href="https://www.linkedin.com/in/erick-teixeira-031b3a213/">linkedin.com/in/erick-teixeira-031b3a213</a></div></header>')
    h.append('<h2>%s</h2><p>%s</p>' % (T['h_sum'], T['sum']))
    h.append('<h2>%s</h2>' % T['h_exp'])
    for j in T['jobs']:
        h.append('<section class="job"><div class="job-h"><span class="job-t">%s</span> — <span class="job-r">%s</span>'
                 '<div class="job-m">%s</div>' % (j['co'], j['role'], j['meta']))
        if j.get('desc'):
            h.append('<div class="job-d">%s</div>' % j['desc'])
        h.append('</div><ul>' + ''.join('<li>%s</li>' % b for b in j['bullets']) + '</ul></section>')
    h.append('<h2>%s</h2>' % T['h_sk'] + ''.join('<p class="sk"><b>%s:</b> %s</p>' % s for s in T['skills']))
    h.append('<h2>%s</h2><div class="edu">' % T['h_edu'] + ''.join('<p>%s</p>' % e for e in T['edu']) + '</div>')
    h.append('<h2>%s</h2><p>%s</p>' % (T['h_lang'], T['langs']))
    h.append('</body></html>')
    return ''.join(h)

NEGA = '<a href="https://neganago.com">neganago.com</a>'

EN = {
 'lang': 'en', 'title': 'Erick Teixeira — Resume',
 'role': 'Senior Product Designer · AI-Native Product Builder',
 'focus': 'End-to-end with AI coding agents (Claude Code &amp; Figma MCP): UX/UI · Design Systems · Front-End · API Integrations · Analytics &amp; Deploy',
 'loc': 'São Paulo, Brazil (UTC-3 · US Eastern &amp; European overlap) · Open to Global Remote',
 'h_sum': 'Summary',
 'sum': ('Senior Product Designer with 13 years of experience across digital products, growth surfaces, brand systems, and coded '
         'prototypes — the last 5 at Canaltech (Magalu Group, one of Latin America\'s largest retail and tech media ecosystems). '
         'Named <b>Professional of the Year in Innovation &amp; Technology (2026)</b> for building agentic AI workflows (Claude Code + '
         'Figma MCP), internal AI tools, and generative pipelines adopted across Design, Video, Marketing, Sales, and Journalism. '
         'I design products and ship them working: design system, front-end, third-party APIs (Google Calendar, Gemini, PhotoRoom), '
         'analytics, and deploy to production on custom domains. I build by directing AI coding agents and verify with automated QA '
         '(Playwright), so engineers join to review and extend, not to start from scratch. Also directed multi-channel content '
         'exceeding 50M+ views for global brands including Apple, Samsung, Motorola, and Huawei.'),
 'h_exp': 'Work Experience',
 'jobs': [
  {'co': 'Canaltech (Magalu Group)', 'role': 'Visual &amp; Product Designer (Growth &amp; AI)', 'meta': 'Sep 2021 – Present · São Paulo, Brazil',
   'desc': 'Brazil\'s leading tech media platform (3.7M+ YouTube, 500K+ Instagram, 400K+ WhatsApp), part of Magazine Luiza (Magalu Group).',
   'bullets': [
    '<b>Award &amp; Cross-Functional Leadership:</b> Named <i>Professional of the Year in Innovation &amp; Technology (Dec 2026)</i> and '
    '<i>Highlight of the Month (Sep 2026)</i> for building AI tools and design systems that accelerated delivery across Design, Marketing, '
    'Sales, Video, Journalism, and Engineering.',
    '<b>ThumbDrop (Internal AI Product):</b> Led end-to-end discovery, 2 usability testing rounds (6 participants each), a 49-variable '
    'Figma design system, and the front-end (HTML/CSS/JS) integrating the Gemini and PhotoRoom APIs, with cost shown before each call '
    'and API keys kept only in the user\'s browser (publishable with no exposed credentials) — cutting recorded thumbnail production from a 30-min Photoshop average to <b>3&nbsp;min</b> (piloted across Canaltech and '
    'Canaltech Eletro, including BYD sponsored content).',
    '<b>Agentic Campaign Rollout Skill (Claude Code + Figma MCP):</b> Codified team design specs, quality rules, and review history into a '
    'reusable AI skill rolling out key visuals into Meta, Google Display, Performance Max, and site takeovers directly inside Figma via '
    'design system tokens. Measured scale test: <b>30 ad pieces in 11m&nbsp;09s</b> (vs. 5–7.5&nbsp;h manually); validated on the JOVI Y21 Black '
    'Friday smartphone campaign (full takeover in 27&nbsp;min, client-approved with zero revisions).',
    '<b>CT em Campo (Canaltech × Netshoes Sponsorship Product):</b> Replaced a cluttered shared portal template with a dedicated commercial '
    'surface — delivering brandbook, 2-mode tokenized design system (fixing WCAG AA contrast at the token level), motion, and a live coded '
    'landing-page prototype for Engineering in 15&nbsp;days. Increased average time on campaign page by <b>+63%</b> (from ~51s); visitors who '
    'arrived ready to buy reached the buy click <b>27% faster</b> (from&nbsp;42s); established Canaltech\'s standard sponsorship model.',
    '<b>Generative AI Video Pipeline &amp; Global Brand Campaigns:</b> Designed the Higgsfield generative AI production workflow adopted by '
    'Design and Video teams (reducing complex image manipulations from hours to ~30&nbsp;min and shipping the Black Friday AI campaign featuring '
    'virtual influencer <i>Lu do Magalu</i>). Directed visual storytelling passing <b>50M+ views</b> across campaigns for <b>Apple, Samsung, '
    'Huawei, and Motorola</b>.',
    '<b>Brand Systems, Figma Motion &amp; Shipped Front-End:</b> Designed hand-drawn brand cores for <i>Podcast Canaltech</i> and '
    '<i>CT News</i> (launching early 2027), scaling patterns, site takeovers, and native <i>Figma Motion</i> animations via Claude MCP. '
    'Built <i>Canaltech Link Hub</i>, a 55&nbsp;KB zero-dependency HTML page with LGPD consent and <b>176 automated Playwright assertions</b>.']},
  {'co': 'Petiskko Studio', 'role': 'Founder &amp; Independent Product / Brand Designer', 'meta': '2020 – Present · São Paulo, Brazil (Freelance)',
   'bullets': [
    '<b>Nega Nagô (%s, 2026):</b> Designed and shipped, end to end, a WhatsApp booking product replacing a static DM price image. '
    'Availability comes from a PHP endpoint querying the Google Calendar freeBusy API, chosen over a database for running cost and '
    'because the owner already ran her schedule in Google Calendar; deployed on Hostinger with a custom domain. Led 2 usability testing rounds across 4 user profiles (grayscale wireframe + high-fidelity), '
    'built a 36-variant design system, and verified Figma-to-code fidelity via Playwright — reducing booking steps from 6 to 3 and lifting '
    'monthly bookings <b>2.5×</b> (16&nbsp;→&nbsp;40/month; 95%% CI 1.37–4.78, p&nbsp;=&nbsp;0.002).' % NEGA,
    '<b>erickteixeira.art (portfolio, 2026):</b> Designed and shipped a bilingual (EN/PT) site built with AI agents: generated static pages, '
    'GA4 custom events, sitemap with hreflang, accessible lightbox and motion that respects reduced-motion, checked with Playwright QA '
    'at 5 screen widths.',
    '<b>Vitrine do Artesanato:</b> Weekly conversion-focused campaign landing pages synchronized with national TV broadcasts (RedeTV).']},
  {'co': 'Tudo em Acrílico', 'role': 'Web Designer &amp; 3D Artist', 'meta': 'Mar 2018 – Oct 2019 · São Paulo, Brazil',
   'bullets': ['Managed Magento e-commerce interface updates, banners, and seasonal campaigns; modeled and delivered custom 3D-to-physical '
               'awards and trophies for <b>Nike, Google, and TOTVS</b>.']},
  {'co': 'OMG Camisetas', 'role': 'Web &amp; Graphic Designer', 'meta': 'May 2013 – Feb 2018 · São Paulo, Brazil',
   'bullets': ['Designed storefront UI, seasonal campaigns, and product assets for a B2C pop-culture e-commerce, building and scaling a '
               'network of 5+ themed content channels that drove organic store acquisition.']}],
 'h_sk': 'Core Skills',
 'skills': [
  ('End-to-End Building with AI', 'Claude Code (agentic development), HTML5, CSS3, JavaScript, PHP endpoints, REST APIs (Google Calendar, '
   'Gemini, PhotoRoom), GA4 Custom Events, Deploy &amp; Custom Domains (Hostinger), Git/GitHub, Automated QA (Playwright)'),
  ('AI &amp; Agentic Workflows', 'Reusable Agent Skills, MCP (Model Context Protocol — Figma &amp; Higgsfield), Prompt &amp; '
   'Context Engineering, Generative Video/Image Pipelines (Higgsfield, Seedance, Kling, Nano Banana)'),
  ('Product, Growth &amp; UX', 'End-to-End Product Design, Product Discovery, Qualitative &amp; Quantitative Research, Usability Testing, '
   'Information Architecture, Conversion Funnels, First-Party Telemetry &amp; GA4 Custom Events, Consent UX (LGPD/GDPR)'),
  ('Design Systems &amp; Brand', 'Figma (Components, Variants, Variables &amp; Multi-Brand Modes, Auto Layout), Design Tokens &amp; '
   'Token-to-CSS Mapping, WCAG AA Accessibility, Visual Identity Systems, Brand Guidelines'),
  ('Motion &amp; 3D', 'Figma Motion (via MCP), Code-Generated Motion, After Effects, Premiere Pro, Blender, Unreal Engine 5'),
  ('Collaboration &amp; Methods', 'Cross-Functional Execution (Engineering, Product, Marketing, Sales, Video, Journalism), Agile/Scrum, '
   'DesignOps, Developer Handoff')],
 'h_edu': 'Education &amp; Teaching',
 'edu': ['<b>Degree in Graphic Design</b> — Centro Universitário Senac · 2016 – 2018',
         '<b>Associate Coursework in Information Technology Management (4 semesters)</b> — FMU · 2013 – 2015',
         '<b>Instructor, AI Workflows for Designers</b> — <i>Visão de Cria</i> (Social Impact Project, Belo Horizonte) · Apr 2026'],
 'h_lang': 'Languages',
 'langs': '<b>Portuguese:</b> Native · <b>English:</b> Professional Working Proficiency',
}

PT = {
 'lang': 'pt-BR', 'title': 'Erick Teixeira — Currículo',
 'role': 'Senior Product Designer · AI-Native Product Builder',
 'focus': 'Produto de ponta a ponta com agentes de IA (Claude Code e Figma MCP): UX/UI · Design system · Front-end · Integração de APIs · Analytics e deploy',
 'loc': 'São Paulo, SP · Remoto, híbrido ou presencial',
 'h_sum': 'Resumo',
 'sum': ('Senior Product Designer com 13 anos de experiência em produtos digitais, superfícies de growth, sistemas de marca e protótipos '
         'em código — os últimos 5 no Canaltech (Grupo Magalu, um dos maiores ecossistemas de varejo e mídia de tecnologia da América '
         'Latina). Eleito <b>Profissional do Ano em Inovação e Tecnologia (2026)</b> por criar fluxos agênticos com IA (Claude Code + Figma '
         'MCP), ferramentas internas de IA e pipelines generativos adotados por Design, Vídeo, Marketing, Comercial e Jornalismo. '
         'Desenho produtos e entrego eles funcionando: design system, front-end, APIs de terceiros (Google Agenda, Gemini, PhotoRoom), '
         'analytics e deploy em produção com domínio próprio. Construo dirigindo agentes de IA e verifico com QA automatizado (Playwright), '
         'então engenheiros entram para revisar e evoluir, não para começar do zero. Também dirigi conteúdo multicanal com mais de 50 '
         'milhões de visualizações para marcas globais como Apple, Samsung, Motorola e Huawei.'),
 'h_exp': 'Experiência profissional',
 'jobs': [
  {'co': 'Canaltech (Grupo Magalu)', 'role': 'Visual &amp; Product Designer (Growth e IA)', 'meta': 'Set 2021 – Atual · São Paulo, SP',
   'desc': 'Principal plataforma de mídia de tecnologia do Brasil (3,7M+ no YouTube, 500K+ no Instagram, 400K+ no WhatsApp), parte do Magazine Luiza (Grupo Magalu).',
   'bullets': [
    '<b>Prêmio e liderança transversal:</b> eleito <i>Profissional do Ano em Inovação e Tecnologia (dez 2026)</i> e <i>Destaque do mês '
    '(set 2026)</i> por criar ferramentas de IA e design systems que aceleraram as entregas de Design, Marketing, Comercial, Vídeo, '
    'Jornalismo e Engenharia.',
    '<b>ThumbDrop (produto interno com IA):</b> conduzi o discovery de ponta a ponta, 2 rodadas de teste de usabilidade (6 participantes '
    'cada), um design system de 49 variáveis no Figma e o front-end (HTML/CSS/JS) integrando as APIs Gemini e PhotoRoom, com o custo '
    'visível antes de cada chamada e as chaves de API guardadas só no navegador do usuário (publicável sem expor credenciais) — a produção registrada de uma thumb caiu da média de 30 min no Photoshop para '
    '<b>3&nbsp;min</b> (piloto no Canaltech e no Canaltech Eletro, incluindo conteúdo patrocinado da BYD).',
    '<b>Skill agêntica de desdobramento de campanha (Claude Code + Figma MCP):</b> transformei as specs, as regras de qualidade e o '
    'histórico de revisão do time em uma skill de IA reutilizável que desdobra KVs em Meta, Google Display, Performance Max e envelopamento '
    'de site direto no Figma, usando os tokens do design system. Teste de escala medido: <b>30 peças em 11&nbsp;min&nbsp;09&nbsp;s</b> (contra 5 a 7,5 h na '
    'mão); validada na campanha de Black Friday do smartphone JOVI Y21 (envelopamento completo em 27&nbsp;min, aprovado pelo cliente sem ajustes).',
    '<b>CT em Campo (produto do patrocínio Canaltech × Netshoes):</b> troquei um template genérico e poluído do portal por uma superfície '
    'comercial dedicada — com brandbook, design system tokenizado em 2 modos (contraste WCAG AA corrigido no token), motion e um protótipo '
    'vivo da landing em código para a Engenharia, em 15&nbsp;dias. O tempo médio na página da campanha subiu <b>63%</b> (de ~51&nbsp;s); quem chegou '
    'decidido chegou ao clique de compra <b>27% mais rápido</b> (antes, 42&nbsp;s); virou o modelo padrão de patrocínio do Canaltech.',
    '<b>Pipeline de vídeo com IA generativa e campanhas de marcas globais:</b> concebi o fluxo de produção com IA generativa (Higgsfield) '
    'adotado pelos times de Design e Vídeo (manipulações complexas de imagem passaram de horas para ~30&nbsp;min) e fiz a campanha de Black '
    'Friday com IA estrelada pela influenciadora virtual <i>Lu do Magalu</i>. Dirigi narrativas visuais que passam de <b>50 milhões de '
    'visualizações</b> em campanhas para <b>Apple, Samsung, Huawei e Motorola</b>.',
    '<b>Sistemas de marca, Figma Motion e front-end publicado:</b> desenhei à mão o núcleo das marcas <i>Podcast Canaltech</i> e <i>CT '
    'News</i> (lançamento no início de 2027), escalando patterns, envelopamentos de site e animações nativas no <i>Figma Motion</i> via '
    'Claude MCP. Construí o <i>Canaltech Link Hub</i>, um HTML de 55&nbsp;KB sem dependências, com consentimento LGPD e <b>176 asserções '
    'automatizadas em Playwright</b>.']},
  {'co': 'Petiskko Studio', 'role': 'Fundador e Product / Brand Designer independente', 'meta': '2020 – Atual · São Paulo, SP (Freelance)',
   'bullets': [
    '<b>Nega Nagô (%s, 2026):</b> desenhei e publiquei, de ponta a ponta, um produto de agendamento que termina no WhatsApp, no lugar de '
    'uma imagem de preços enviada por direct. A disponibilidade vem de um endpoint PHP que consulta a API freeBusy do Google Agenda, '
    'escolhida no lugar de um banco de dados pelo custo e porque a dona já organizava a agenda no Google Agenda; publicado na Hostinger '
    'com domínio próprio. Conduzi 2 rodadas de teste de usabilidade com 4 '
    'perfis (wireframe em cinza + alta fidelidade), construí um design system com 36 variantes e verifiquei a fidelidade Figma × código '
    'com Playwright — os passos do agendamento caíram de 6 para 3 e os agendamentos mensais subiram <b>2,5×</b> (16&nbsp;→&nbsp;40/mês; IC 95%% '
    '1,37–4,78, p&nbsp;=&nbsp;0,002).' % NEGA,
    '<b>erickteixeira.art (portfólio, 2026):</b> desenhei e publiquei um site bilíngue (PT/EN) construído com agentes de IA: páginas '
    'estáticas geradas, eventos personalizados no GA4, sitemap com hreflang, lightbox acessível e motion que respeita movimento reduzido, '
    'verificado com QA em Playwright em 5 larguras de tela.',
    '<b>Vitrine do Artesanato:</b> landing pages semanais de campanha, focadas em conversão e sincronizadas com a exibição em TV aberta (RedeTV).']},
  {'co': 'Tudo em Acrílico', 'role': 'Web Designer e 3D Artist', 'meta': 'Mar 2018 – Out 2019 · São Paulo, SP',
   'bullets': ['Cuidei das atualizações de interface, banners e campanhas sazonais do e-commerce em Magento; modelei e entreguei troféus e '
               'premiações personalizados, do 3D à peça física, para <b>Nike, Google e TOTVS</b>.']},
  {'co': 'OMG Camisetas', 'role': 'Web Designer e Designer Gráfico', 'meta': 'Mai 2013 – Fev 2018 · São Paulo, SP',
   'bullets': ['Desenhei a interface da loja, campanhas sazonais e peças de produto de um e-commerce B2C de cultura pop, criando e escalando '
               'uma rede de 5+ canais temáticos de conteúdo que gerava aquisição orgânica para a loja.']}],
 'h_sk': 'Competências',
 'skills': [
  ('Construção de ponta a ponta com IA', 'Claude Code (desenvolvimento agêntico), HTML5, CSS3, JavaScript, endpoints PHP, APIs REST '
   '(Google Agenda, Gemini, PhotoRoom), eventos personalizados no GA4, deploy e domínios (Hostinger), Git/GitHub, QA automatizado (Playwright)'),
  ('IA e fluxos agênticos', 'skills reutilizáveis para agentes, MCP (Model Context Protocol — Figma e Higgsfield), engenharia de prompt '
   'e de contexto, pipelines de vídeo e imagem com IA generativa (Higgsfield, Seedance, Kling, Nano Banana)'),
  ('Produto, growth e UX', 'product design de ponta a ponta, product discovery, pesquisa qualitativa e quantitativa, testes de usabilidade, '
   'arquitetura da informação, funis de conversão, telemetria first-party e eventos personalizados no GA4, UX de consentimento (LGPD/GDPR)'),
  ('Design system e marca', 'Figma (componentes, variantes, variáveis e modos multimarca, auto layout), design tokens e mapeamento de '
   'tokens para CSS, acessibilidade WCAG AA, sistemas de identidade visual, guias de marca'),
  ('Motion e 3D', 'Figma Motion (via MCP), motion gerado por código, After Effects, Premiere Pro, Blender, Unreal Engine 5'),
  ('Colaboração e métodos', 'execução multidisciplinar (Engenharia, Produto, Marketing, Comercial, Vídeo, Jornalismo), Agile/Scrum, '
   'DesignOps, handoff para desenvolvimento')],
 'h_edu': 'Formação e docência',
 'edu': ['<b>Design Gráfico</b> — Centro Universitário Senac · 2016 – 2018',
         '<b>Gestão da Tecnologia da Informação (tecnólogo, 4 semestres cursados)</b> — FMU · 2013 – 2015',
         '<b>Instrutor, fluxos com IA para designers</b> — <i>Visão de Cria</i> (projeto de impacto social, Belo Horizonte) · Abr 2026'],
 'h_lang': 'Idiomas',
 'langs': '<b>Português:</b> nativo · <b>Inglês:</b> proficiência profissional',
}

# Tailored version for a "Senior Designer" role (visual + UI/UX + design systems + marketing assets + AI).
# Same facts as EN, reordered and reframed for that job. Not published on the site.
import copy
SD = copy.deepcopy(EN)
SD.update({
 'title': 'Erick Teixeira — Resume (Senior Designer)',
 'role': 'Senior Designer · UI/UX, Brand &amp; Design Systems',
 'focus': 'Websites &amp; Apps · Design Systems from Scratch · Marketing &amp; Brand Assets · Figma Prototyping · AI Workflows',
 'sum': ('Senior Designer with 13 years across websites, digital products, brand identities, and marketing campaigns — the last 5 at '
         'Canaltech (Magalu Group, one of Latin America\'s largest retail and tech media ecosystems). I own design from concept to '
         'execution: wireframes, high-fidelity UI, interactive prototypes, design systems built from scratch, and the marketing assets '
         'that launch them (social, ads, site takeovers, presentations, motion). Named <b>Professional of the Year in Innovation &amp; '
         'Technology (2026)</b> for bringing AI into the design workflow (Claude Code + Figma MCP, Higgsfield), adopted across Design, '
         'Video, Marketing, Sales, and Journalism. Directed visual storytelling passing 50M+ views for global brands including Apple, '
         'Samsung, Motorola, and Huawei. I also take my designs to production with AI coding agents, so what ships matches what was designed.'),
})
_ct = SD['jobs'][0]
_ct['role'] = 'Visual &amp; Product Designer (Brand, Growth &amp; AI)'
_ct['bullets'] = [
 EN['jobs'][0]['bullets'][0],
 '<b>Brand Identities &amp; Launch Systems:</b> Designed hand-drawn brand cores (logo, color, typography) for <i>Podcast Canaltech</i> '
 'and <i>CT News</i> (launching early 2027) and scaled them into patterns, social pieces, site takeovers, a launch presentation deck, '
 'and native <i>Figma Motion</i> animations built via Claude MCP.',
 '<b>Marketing Assets at Scale with AI:</b> Codified team design specs, quality rules, and review history into a reusable AI skill '
 '(Claude Code + Figma MCP) that rolls key visuals out into Meta, Google Display, Performance Max, and site takeovers directly inside '
 'Figma via design system tokens. Measured scale test: <b>30 ad pieces in 11m&nbsp;09s</b> (vs. 5–7.5&nbsp;h manually); validated on the '
 'JOVI Y21 Black Friday smartphone campaign (full takeover in 27&nbsp;min, client-approved with zero revisions).',
 '<b>CT em Campo (Canaltech × Netshoes Sponsorship):</b> Designed the campaign from concept to launch in 15&nbsp;days — brandbook, a '
 '2-mode tokenized design system (fixing WCAG AA contrast at the token level), AI-generated key visuals rolled into 12 campaign pieces, '
 'motion, and a live coded landing-page prototype for Engineering. Average time on the campaign page rose <b>+63%</b> (from ~51s); '
 'visitors who arrived ready to buy reached the buy click <b>27% faster</b> (from&nbsp;42s); it became Canaltech\'s standard sponsorship model.',
 '<b>ThumbDrop (Internal AI Product):</b> Led discovery, 2 usability testing rounds (6 participants each), wireframes to high-fidelity '
 'UI, and a 49-variable Figma design system, then shipped the front-end with the Gemini and PhotoRoom APIs — cutting recorded thumbnail '
 'production from a 30-min Photoshop average to <b>3&nbsp;min</b> (piloted across Canaltech and Canaltech Eletro, including BYD sponsored content).',
 '<b>Global Brand Campaigns &amp; Generative AI Pipeline:</b> Directed visual storytelling passing <b>50M+ views</b> across campaigns '
 'for <b>Apple, Samsung, Huawei, and Motorola</b>. Designed the Higgsfield generative AI workflow adopted by the Design and Video teams '
 '(complex image manipulations from hours to ~30&nbsp;min) and shipped the Black Friday AI campaign featuring virtual influencer '
 '<i>Lu do Magalu</i>.']
_pk = SD['jobs'][1]
_pk['bullets'] = [
 '<b>Nega Nagô (%s, 2026):</b> Designed and shipped, end to end, a mobile booking website replacing a static price image sent by DM. '
 'Led 2 usability testing rounds across 4 user profiles (grayscale wireframe + high-fidelity) and built a 36-variant design system; '
 'live availability from Google Calendar, deployed on a custom domain. Booking steps fell from 6 to 3 and monthly bookings rose '
 '<b>2.5×</b> (16&nbsp;→&nbsp;40/month; 95%% CI 1.37–4.78, p&nbsp;=&nbsp;0.002).' % NEGA,
 '<b>erickteixeira.art (portfolio, 2026):</b> Designed and shipped a bilingual (EN/PT) portfolio with case-study motion, an accessible '
 'lightbox, reduced-motion support, and GA4 custom events, built with AI agents.',
 EN['jobs'][1]['bullets'][2]]
SD['skills'] = [
 ('Visual &amp; Brand Design', 'Typography, Layout &amp; Grids, Color, Composition, Art Direction, Visual Identity Systems, Brand '
  'Guidelines, Social Media &amp; Ad Creatives (Meta, Google Display, Performance Max), Site Takeovers, Presentation Decks'),
 ('UI/UX &amp; Product', 'Websites, Web &amp; Mobile Apps, Wireframing, High-Fidelity UI, Interactive Prototyping, Product Discovery, '
  'Usability Testing, Information Architecture, Conversion Funnels, WCAG AA Accessibility'),
 ('Figma &amp; Design Systems', 'Components, Variants, Auto Layout, Variables &amp; Multi-Brand Modes, Prototyping, Figma Motion, '
  'Design Tokens &amp; Token-to-CSS Mapping, Design Systems Built from Scratch'),
 ('AI in the Design Workflow', 'Claude Code &amp; Figma MCP, Reusable Agent Skills, Prompt &amp; Context Engineering, Generative Image '
  '&amp; Video (Higgsfield, Seedance, Kling, Nano Banana)'),
 ('Motion, 3D &amp; Production', 'After Effects, Premiere Pro, Photoshop, Blender, Unreal Engine 5'),
 ('Front-End &amp; Delivery', 'HTML5, CSS3, JavaScript, API Integrations, GA4, Deploy &amp; Custom Domains, Automated QA (Playwright), Developer Handoff'),
 ('Collaboration', 'Product, Engineering, Marketing, Sales, Video, and Journalism teams; Agile/Scrum, DesignOps')]


if __name__ == '__main__':
    for name, T in (('resume-en.html', EN), ('resume-pt.html', PT), ('resume-senior-designer.html', SD)):
        open(os.path.join(HERE, name), 'w', encoding='utf-8').write(build(T))
        print('resume/' + name)
