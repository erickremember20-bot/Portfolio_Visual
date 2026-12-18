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

# Tailored version for R/GA "Designer, AI Systems" (Design Engineer, AI Enabled Design Studio, Brazil, hybrid).
# Same facts as EN, reordered toward brand systems as AI context. Not published on the site.
RGA = copy.deepcopy(EN)
RGA.update({
 'title': 'Erick Teixeira — Resume (Design Engineer, AI Systems)',
 'role': 'Senior Product Designer · Design Engineer for AI Brand Systems',
 'focus': 'Brand Design Systems as AI Context · Claude Code &amp; Figma MCP · HTML/CSS/JS Production Formats · Batch Rollout · Motion · Brand QA',
 'loc': 'São Paulo, Brazil · Open to hybrid work and client workshops',
 'sum': ('Designer who builds with AI coding agents: 13 years across brand systems, campaigns, websites, and digital products, the last 5 on the '
         'in-house brand and growth team of Canaltech (Magalu Group). I turn a brand\'s design system, Figma libraries, and review history '
         'into context that AI tools follow (tokens, components, layout and copy rules, annotated examples), then run real briefs through it '
         'and check the output against what the creative team approves. Named <b>Professional of the Year in Innovation &amp; Technology '
         '(2026)</b> for this work, adopted across Design, Video, Marketing, Sales, and Journalism. I use Claude Code, agent skills, and MCP '
         '(Figma, Higgsfield) daily, and ship working results: HTML/CSS/JS front-ends, API integrations, motion, and automated QA with '
         'Playwright. I see AI as a creative partner: I also teach AI workflows to designers.'),
})
_r = RGA['jobs'][0]
_r['role'] = 'Visual &amp; Product Designer (Brand Systems, Growth &amp; AI)'
_r['bullets'] = [
 '<b>Brand System as AI Context (Claude Code + Figma MCP):</b> Codified the team\'s design specs, design-system tokens, quality rules, and '
 'review history into a reusable agent skill that rolls one approved key visual out into Meta, Google Display, Performance Max, and site '
 'takeovers directly inside Figma, as live, editable layers. Measured scale test: <b>30 ad pieces in 11m&nbsp;09s</b> (vs. 5–7.5&nbsp;h '
 'manually); validated on the JOVI Y21 Black Friday smartphone campaign (full takeover in 27&nbsp;min, client-approved with zero revisions).',
 '<b>Award &amp; Team Adoption:</b> Named <i>Professional of the Year in Innovation &amp; Technology (Dec 2026)</i> and <i>Highlight of the '
 'Month (Sep 2026)</i> for AI tools and design systems that sped up delivery across Design, Marketing, Sales, Video, Journalism, and Engineering.',
 '<b>CT em Campo (Canaltech × Netshoes Sponsorship):</b> Delivered in 15&nbsp;days a brandbook, a 2-mode tokenized design system (WCAG AA '
 'contrast fixed at the token level), AI-generated key visuals rolled into 12 campaign pieces, motion, and a live coded landing-page '
 'prototype built from Figma via MCP for Engineering. Average time on the campaign page rose <b>+63%</b> (from ~51s); visitors who arrived '
 'ready to buy reached the buy click <b>27% faster</b> (from&nbsp;42s); it became Canaltech\'s standard sponsorship model.',
 '<b>ThumbDrop (Internal AI Product):</b> Led discovery, 2 usability testing rounds (6 participants each), and a 49-variable Figma design '
 'system, then shipped the HTML/CSS/JS front-end with the Gemini and PhotoRoom APIs (cost shown before each call, API keys kept only in '
 'the user\'s browser), cutting recorded thumbnail production from a 30-min Photoshop average to <b>3&nbsp;min</b>.',
 '<b>Brand Identities &amp; Motion via MCP:</b> Designed hand-drawn brand cores for <i>Podcast Canaltech</i> and <i>CT News</i> (launching '
 'early 2027) and scaled them into patterns, social pieces, site takeovers, a launch deck, and native <i>Figma Motion</i> animations built '
 'through Claude and MCP; documented what works and what fails in Figma Motion for reuse by the team.',
 '<b>Generative AI Pipeline &amp; Global Brand Campaigns:</b> Designed the Higgsfield generative AI workflow adopted by the Design and Video '
 'teams (complex image manipulations from hours to ~30&nbsp;min) and shipped the Black Friday AI campaign with virtual influencer '
 '<i>Lu do Magalu</i>. Directed visual storytelling passing <b>50M+ views</b> for <b>Apple, Samsung, Huawei, and Motorola</b>.']
_p = RGA['jobs'][1]
_p['bullets'] = [
 '<b>Nega Nagô (%s, 2026):</b> Designed and shipped, end to end, a mobile booking product built from Figma via MCP, with Figma-to-code '
 'fidelity checked by Playwright (<b>24/24 measurements</b> matching). Availability comes from a PHP endpoint querying the Google Calendar '
 'freeBusy API; deployed on Hostinger with a custom domain. 2 usability testing rounds, a 36-variant design system; booking steps fell '
 'from 6 to 3 and monthly bookings rose <b>2.5×</b> (16&nbsp;→&nbsp;40/month; 95%% CI 1.37–4.78, p&nbsp;=&nbsp;0.002).' % NEGA,
 '<b>erickteixeira.art (portfolio, 2026):</b> Bilingual (EN/PT) site generated from Figma snapshots by Python build scripts and rendered '
 'case-study motion, all built with AI coding agents; GA4 custom events, hreflang sitemap, accessible lightbox, reduced-motion support, '
 'and Playwright QA at 5 screen widths.',
 EN['jobs'][1]['bullets'][2]]
RGA['skills'] = [
 ('AI Systems for Brand Work', 'Claude Code, Reusable Agent Skills, MCP (Figma &amp; Higgsfield), Prompt &amp; Context Design, Brand Rules '
  '&amp; Annotated Examples as AI Context, Reviewing AI Output against Brand Standards, Generative Image &amp; Video (Higgsfield, Seedance, '
  'Kling, Nano Banana)'),
 ('Figma', 'Components, Variants, Variables &amp; Multi-Brand Modes, Auto Layout, Figma MCP &amp; Plugin API (scripted via agents), Figma Motion'),
 ('Design Systems &amp; Tokens', 'Design Tokens &amp; Token-to-CSS Mapping, Component Libraries, WCAG AA Accessibility, Visual Identity '
  'Systems, Brand Guidelines, Documentation inside the Figma file'),
 ('Code &amp; Automation (built with AI agents)', 'HTML5, CSS3, JavaScript, PHP endpoints, REST APIs (Google Calendar, Gemini, PhotoRoom), '
  'Python and Node build/render scripts, Automated QA (Playwright), GA4, Git/GitHub, Deploy &amp; Custom Domains'),
 ('Formats', 'Paid Social (Meta), Google Display &amp; Performance Max, Site Takeovers, Landing Pages, Presentation Decks, Motion '
  '(After Effects, Premiere Pro, code-rendered video), 3D (Blender, Unreal Engine 5)'),
 ('Collaboration', 'In-house brand team; Marketing, Sales, Video, Journalism, Engineering; developer handoff; teaching AI workflows')]
RGA['langs'] = '<b>Portuguese:</b> Native · <b>English:</b> Professional Working Proficiency'

LETTER_CSS = CSS + """
body{font-size:10pt;line-height:1.5}
.date{margin-top:20px;color:#444444}
.to{margin-top:14px}
.letter p{margin-top:9px}
.letter ul{margin-top:6px;padding-left:15px}
.letter li{margin:4px 0}
.sign{margin-top:16px}
"""

LETTER = {
 'date': 'December 17, 2026',
 'to': 'R/GA · AI Enabled Design Studio<br>Re: Designer, AI Systems (Design Engineer)',
 'body': [
  'Dear Hiring Team,',
  'Your posting describes the work I do today at Canaltech (Magalu Group): turning a brand\'s design system '
  'into something AI tools can use well, then checking the results against what the creative team would approve. I would like to bring '
  'that work to the AI Enabled Design Studio.',
  '__LIST__',
  'I am a designer who builds with AI agents. I use Claude Code and MCP every day and I can show what I shipped with them, and I can say '
  'plainly where they fail: in Figma Motion, for example, I keep a written list of what the API ignores and how we work around it, so the '
  'next person does not lose a day. I see AI as a partner for creative people, not a replacement; in 2026 I taught AI workflows to '
  'designers at <i>Visão de Cria</i>, a social impact project in Belo Horizonte.',
  'To be clear about the gaps: I have not shipped CRM email or Lottie in production yet, and my code is written with AI agents, which I '
  'review, test, and measure, rather than by hand. Both email and Lottie are formats I would expect to learn quickly on top of the HTML/CSS '
  'and motion work above.',
  'I live in São Paulo and I am glad to work hybrid and run workshops with client teams. Portuguese is my native language and I work in '
  'English. My case studies, with the motion and the numbers behind them, are at <a href="https://erickteixeira.art">erickteixeira.art</a>. '
  'I would be glad to walk you through one of them.'],
 'list': [
  '<b>Brand rules as AI context.</b> I turned our team\'s specs, design-system tokens, quality rules, and review history into a reusable '
  'Claude Code skill that rolls one approved key visual out into Meta, Google Display, Performance Max, and site takeovers inside Figma, '
  'as editable layers. A measured test produced 30 ad pieces in 11 min 9 s (5 to 7.5 hours by hand); on the JOVI Black Friday campaign the '
  'full site takeover took 27 minutes and was approved by the client with zero revisions.',
  '<b>Working code from Figma.</b> I build through Figma MCP and verify with Playwright. The Nega Nagô booking site (neganago.com) matched '
  'its Figma file on 24 of 24 measurements and lifted monthly bookings 2.5×; for the Canaltech × Netshoes sponsorship I delivered a live '
  'coded landing-page prototype to the engineering team, and the campaign page held visitors 63% longer.',
  '<b>Systems with craft.</b> I hand-draw brand cores (Podcast Canaltech, CT News) and scale them into patterns, social, takeovers, decks, '
  'and motion. For this work I was named Professional of the Year in Innovation &amp; '
  'Technology 2026 by Canaltech and Magalu Group.'],
}

def build_letter(L, R=None):
    R = R or RGA
    h = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>' % (L.get('title', 'Erick Teixeira — Cover Letter (R/GA)'), LETTER_CSS)]
    h.append('<header><h1>ERICK TEIXEIRA</h1><div class="role">%s</div>' % R['role'])
    h.append('<div class="contact">%s</div>' % R['loc'])
    h.append('<div class="contact"><a href="mailto:oerickteixeira@gmail.com">oerickteixeira@gmail.com</a> · '
             '<a href="https://erickteixeira.art">erickteixeira.art</a> · '
             '<a href="https://www.linkedin.com/in/erick-teixeira-031b3a213/">linkedin.com/in/erick-teixeira-031b3a213</a></div></header>')
    h.append('<div class="date">%s</div><div class="to">%s</div><div class="letter">' % (L['date'], L['to']))
    for para in L['body']:
        if para == '__LIST__':
            h.append('<p>%s</p><ul>' % L.get('intro', 'Three things I would bring on day one:') + ''.join('<li>%s</li>' % x for x in L['list']) + '</ul>')
        else:
            h.append('<p>%s</p>' % para)
    h.append('<p class="sign">%s</p></div></body></html>' % L.get('sign', 'Best regards,<br><b>Erick Teixeira</b>'))
    return ''.join(h)


# Tailored version for a remote freelance "UI/UX Designer, AI-native (Higgsfield)" network role (LATAM/US).
# Same facts as EN, reordered toward UI/UX + cinematic web + AI creative production. Not published on the site.
HIG = copy.deepcopy(EN)
HIG.update({
 'title': 'Erick Teixeira — Resume (UI/UX Designer, AI-Native Creative)',
 'role': 'Senior UI/UX &amp; Product Designer · AI-Native Creative (Higgsfield)',
 'focus': 'Websites &amp; Apps · Visual Direction from Open Briefs · Cinematic Web &amp; Motion · AI Image/Video (Higgsfield) · Figma &amp; Design Systems',
 'loc': 'São Paulo, Brazil (UTC-3 · US Eastern overlap) · Remote, freelance or contract',
 'sum': ('UI/UX and product designer with 13 years across websites, apps, brand identities, and campaigns, the last 5 at Canaltech '
         '(Magalu Group). I take an open brief to a finished digital experience: visual direction, user journeys, high-fidelity Figma UI '
         'for desktop and mobile, motion, imagery, and a working build. I use Higgsfield as part of the creative process, not as a shortcut: '
         'I designed the Higgsfield generative image and video workflow adopted by Canaltech\'s Design and Video teams and shipped the Black '
         'Friday AI campaign with virtual influencer <i>Lu do Magalu</i>. Named <b>Professional of the Year in Innovation &amp; Technology '
         '(2026)</b>. My own portfolio is built as a cinematic web experience, and I design with implementation in mind: I take designs to '
         'production with AI coding agents.'),
})
_h = HIG['jobs'][0]
_h['role'] = 'Visual &amp; Product Designer (UI/UX, Brand &amp; AI)'
_h['bullets'] = [
 '<b>Generative AI Production with Higgsfield:</b> Designed the Higgsfield image and video workflow adopted by the Design and Video teams '
 '(complex image manipulations from hours to ~30&nbsp;min); shipped the Black Friday AI campaign with <i>Lu do Magalu</i>, animated with '
 'Seedance in Higgsfield; use Higgsfield through MCP inside the design workflow. Directed visual storytelling passing <b>50M+ views</b> '
 'for <b>Apple, Samsung, Huawei, and Motorola</b>.',
 '<b>CT em Campo (Canaltech × Netshoes Sponsorship):</b> From brief to launch in 15&nbsp;days: visual direction, brandbook, a 2-mode design '
 'system (WCAG AA contrast fixed at the token level), AI-generated key visuals rolled into 12 campaign pieces, motion, and a live coded '
 'landing-page prototype for Engineering. Average time on the campaign page rose <b>+63%</b> (from ~51s); visitors who arrived ready to buy '
 'reached the buy click <b>27% faster</b> (from&nbsp;42s).',
 '<b>ThumbDrop (Internal AI Product, UX + UI):</b> Led discovery, 2 usability testing rounds (6 participants each), user journeys, '
 'high-fidelity UI, and a 49-variable Figma design system, then shipped the front-end with the Gemini and PhotoRoom APIs, cutting recorded '
 'thumbnail production from a 30-min Photoshop average to <b>3&nbsp;min</b>.',
 '<b>Brand Identities &amp; Motion:</b> Designed hand-drawn brand cores for <i>Podcast Canaltech</i> and <i>CT News</i> (launching early '
 '2027) and scaled them into patterns, social pieces, site takeovers, a presentation deck, and native <i>Figma Motion</i> animations.',
 '<b>Ads at Scale with AI (Claude Code + Figma MCP):</b> Built a reusable AI skill that rolls one key visual out into Meta, Google Display, '
 'Performance Max, and site takeovers inside Figma: <b>30 ad pieces in 11m&nbsp;09s</b> in a measured test (vs. 5–7.5&nbsp;h manually); '
 'JOVI Y21 Black Friday takeover in 27&nbsp;min, client-approved with zero revisions.',
 EN['jobs'][0]['bullets'][0]]
_hp = HIG['jobs'][1]
_hp['bullets'] = [
 '<b>Nega Nagô (%s, 2026):</b> Designed and shipped, end to end, a mobile-first booking website for a braiding studio, replacing a static '
 'price image sent by DM. 2 usability testing rounds across 4 user profiles (grayscale wireframe + high-fidelity), a 36-variant design '
 'system, live availability from Google Calendar, custom domain. Booking steps fell from 6 to 3 and monthly bookings rose <b>2.5×</b> '
 '(16&nbsp;→&nbsp;40/month; 95%% CI 1.37–4.78, p&nbsp;=&nbsp;0.002).' % NEGA,
 '<b>erickteixeira.art (portfolio, 2026):</b> A cinematic, bilingual (EN/PT) portfolio: case studies presented as a pinned film sequence '
 'with curtain transitions, a self-running "screening room" for AI and 3D work, case-study motion, accessible lightbox, and reduced-motion '
 'support; responsive from 360 to 1440&nbsp;px and built with AI agents.',
 EN['jobs'][1]['bullets'][2]]
HIG['skills'] = [
 ('UI/UX &amp; Web', 'Websites, Web &amp; Mobile Apps, User Journeys, Wireframing, High-Fidelity UI, Responsive Design (desktop &amp; mobile), '
  'Interactive Prototyping, Usability Testing, Information Architecture, WCAG AA Accessibility'),
 ('Visual Direction', 'Typography, Grids &amp; Spacing, Color, Visual Hierarchy, Art Direction, Cinematic &amp; Editorial Layouts, '
  'Visual Identity Systems, Brand Guidelines'),
 ('AI Creative Tools', 'Higgsfield (image &amp; video, also via MCP), Seedance, Kling, Nano Banana, Claude Code &amp; Figma MCP, Prompt '
  '&amp; Context Design'),
 ('Figma &amp; Design Systems', 'Components, Variants, Variables &amp; Modes, Auto Layout, Figma Motion, Design Tokens, Developer Handoff'),
 ('Motion &amp; 3D', 'Web Animation (CSS/JS), Figma Motion, After Effects, Premiere Pro, Blender, Unreal Engine 5'),
 ('Implementation', 'HTML, CSS, JavaScript built with AI coding agents, API integrations, GA4, Deploy &amp; Custom Domains, Playwright QA'),
 ('Working Style', 'Remote and async, brief to delivery, client presentations, iterating on feedback; Marketing, Sales, Video, '
  'Journalism, and Engineering partners')]

HIG_LETTER = {
 'title': 'Erick Teixeira — Cover Letter (UI/UX, AI-Native)',
 'date': 'December 17, 2026',
 'to': 'Re: UI/UX Designer, AI-Native Creative (Higgsfield) · Remote, LATAM/US',
 'intro': 'What I would bring to your clients:',
 'body': [
  'Hello,',
  'You are looking for designers who take an open brief to a distinctive website or app, and who use AI tools like Higgsfield as part of '
  'the creative process rather than as a shortcut. That is how I work today at Canaltech (Magalu Group), and how I work for my own clients.',
  '__LIST__',
  'I care about the final judgment more than the tool: every AI asset I use is chosen, edited, and placed by me, and I explain why a design '
  'works in terms of the client\'s goal. I work remotely and asynchronously, I am in UTC-3 (close to US Eastern), and I work in English and '
  'Portuguese.',
  'You can see the work, with the motion and the numbers behind it, at <a href="https://erickteixeira.art">erickteixeira.art</a>. I would be '
  'glad to walk you through a project or start with a first brief.'],
 'list': [
  '<b>UX and UI together.</b> For ThumbDrop and the Nega Nagô booking site (neganago.com) I ran discovery and two rounds of usability '
  'testing, designed the journeys and the high-fidelity UI for desktop and mobile, and built a design system. Nega Nagô cut booking from 6 '
  'steps to 3 and monthly bookings rose 2.5×.',
  '<b>AI creative production with Higgsfield.</b> I designed the Higgsfield image and video workflow that Canaltech\'s Design and Video '
  'teams adopted, taking complex image work from hours to about 30 minutes, and shipped the Black Friday AI campaign with the virtual '
  'influencer Lu do Magalu, animated with Seedance in Higgsfield.',
  '<b>Cinematic web, designed for implementation.</b> My portfolio presents each case as a pinned film sequence with curtain transitions '
  'and a self-running screening room for AI and 3D work. I take designs to production with AI coding agents, so what I propose is '
  'something that can actually be built.'],
 'sign': 'Best regards,<br><b>Erick Teixeira</b>',
}


# Tailored version for Toggl "Senior Product Designer" (Tribe for individuals and freelancers, Toggl 2.0, remote UTC-4..UTC+8).
# Same facts as EN, reordered toward solo product designer who ships with AI. Not published on the site.
TOG = copy.deepcopy(EN)
TOG.update({
 'title': 'Erick Teixeira — Resume (Senior Product Designer, Toggl)',
 'role': 'Senior Product Designer · AI-Native Product Builder',
 'focus': 'Problem to Release as a Solo Designer · Interaction Design · Research · Design Systems · Accessibility · AI Prototypes &amp; Shipped Changes',
 'loc': 'São Paulo, Brazil (UTC-3) · Remote',
 'sum': ('Senior Product Designer with 13 years in digital design, the last 5 at Canaltech (Magalu Group), often as the only designer on '
         'the work: I define the problem, run the research, decide the interaction, and ship. I build working prototypes and production '
         'changes with AI coding agents (Claude Code, Figma MCP) on top of a design system, write handoffs that engineers and their AI tools '
         'build from, and stay with the work after release, measuring it with product data. Shipped products include an internal AI tool that '
         'cut a 30-minute task to 3 minutes and a booking product that lifted monthly bookings 2.5×. Named <b>Professional of the Year in '
         'Innovation &amp; Technology (2026)</b> for AI tools and design systems adopted across Design, Video, Marketing, Sales, and Journalism.'),
})
_t = TOG['jobs'][0]
_t['role'] = 'Visual &amp; Product Designer (Growth &amp; AI)'
_t['bullets'] = [
 '<b>ThumbDrop (Internal AI Product, sole designer):</b> Defined the problem, ran discovery and 2 usability testing '
 'rounds (6 participants each), designed the flow and a 49-variable Figma design system, and shipped the front-end with AI agents, '
 'integrating the Gemini and PhotoRoom APIs. Designed the flow so the cost is shown before each AI call and API keys stay only in the user\'s '
 'browser. Recorded thumbnail production fell from a 30-min Photoshop average to <b>3&nbsp;min</b>; piloted across Canaltech and '
 'Canaltech Eletro, including BYD sponsored content.',
 '<b>CT em Campo (Canaltech × Netshoes Sponsorship):</b> Replaced a cluttered shared portal template with a dedicated commercial surface in '
 '15&nbsp;days: a 2-mode tokenized design system (WCAG AA contrast fixed at the token level, 3.84:1 → 4.55:1), motion, and a live coded '
 'landing-page prototype built with AI for the engineering team. Average time on the campaign page rose <b>+63%</b> (from ~51s); visitors '
 'who arrived ready to buy reached the buy click <b>27% faster</b> (from&nbsp;42s); it became Canaltech\'s standard sponsorship model.',
 '<b>AI Workflows the Team Builds With:</b> Turned the team\'s specs, design-system tokens, quality rules, and review history into a '
 'reusable Claude Code skill that rolls one key visual out into every ad format inside Figma: <b>30 pieces in 11m&nbsp;09s</b> in a measured '
 'test (vs. 5–7.5&nbsp;h manually); validated on the JOVI Y21 Black Friday campaign (client-approved with zero revisions). Designed the '
 'Higgsfield generative AI workflow adopted by the Design and Video teams (hours to ~30&nbsp;min).',
 EN['jobs'][0]['bullets'][0],
 '<b>Brand Systems &amp; Motion:</b> Designed hand-drawn brand cores for <i>Podcast Canaltech</i> and <i>CT News</i> (launching early 2027), '
 'scaled into patterns, site takeovers, and native <i>Figma Motion</i> animations; directed visual storytelling passing <b>50M+ views</b> '
 'for Apple, Samsung, Huawei, and Motorola.']
_tp = TOG['jobs'][1]
_tp['bullets'] = [
 '<b>Nega Nagô (%s, 2026), sole designer, problem to release:</b> Replaced a static price image sent by DM with a mobile-first booking '
 'product that ends in WhatsApp. Ran 2 usability testing rounds across 4 user profiles (grayscale wireframe, then high fidelity), cut the '
 'flow from 6 steps to 3, built a 36-variant design system, and shipped it with AI agents: availability from a PHP endpoint on the Google '
 'Calendar freeBusy API, Figma-to-code fidelity checked by Playwright (24/24 measurements), deployed on a custom domain. Measured after '
 'release: monthly bookings rose <b>2.5×</b> (16&nbsp;→&nbsp;40/month; 95%% CI 1.37–4.78, p&nbsp;=&nbsp;0.002).' % NEGA,
 '<b>erickteixeira.art (portfolio, 2026):</b> Designed and shipped a bilingual (EN/PT) site with AI agents: keyboard-accessible lightbox '
 '(focus trapped and returned), reduced-motion support, GA4 custom events to measure what visitors do, and Playwright QA at 5 screen widths.',
 EN['jobs'][1]['bullets'][2]]
TOG['skills'] = [
 ('Product &amp; Research', 'Problem Definition, Product Discovery, Usability Testing, Qualitative Research, Product Data &amp; GA4 Custom '
  'Events, Conversion Funnels, Measuring after Release'),
 ('Interaction &amp; UI', 'Interaction Design, Flows, High-Fidelity UI, Responsive Web (desktop &amp; mobile), Prototyping, Motion'),
 ('Design Systems &amp; Accessibility', 'Figma Components, Variants, Variables &amp; Modes, Design Tokens &amp; Token-to-CSS Mapping, '
  'WCAG AA, Keyboard &amp; Focus Management, Reduced Motion'),
 ('Building with AI', 'Claude Code, Figma MCP, Reusable Agent Skills, Prompt &amp; Context Writing, Working Prototypes, HTML/CSS/JavaScript '
  'Changes Shipped to Production, Git/GitHub, API Integrations, Automated QA (Playwright)'),
 ('Working Style', 'Solo designer with PMs and engineers, written async communication, Agile/Scrum, Developer Handoff')]

TOG_LETTER = {
 'title': 'Erick Teixeira — Cover Letter (Toggl)',
 'date': 'December 17, 2026',
 'to': 'Toggl · Tribe for individuals and freelancers<br>Re: Senior Product Designer',
 'intro': 'Three examples of how I already work the way your posting describes:',
 'body': [
  'Dear Toggl team,',
  'Your posting describes a designer who defines the problem, makes the call on the experience, prototypes with AI on a design system, '
  'ships small changes, and stays with the work after release. That is how I have worked at Canaltech (Magalu Group) and on my own '
  'products, usually as the only designer.',
  '__LIST__',
  'I should be clear about one gap: my shipped work is responsive web and mobile web. I have not shipped a native iOS or Android app or a '
  'browser extension yet. I would close that gap the way I closed others: by using Toggl on every platform, studying each platform\'s '
  'conventions, and learning from the engineers who own them.',
  'I am based in São Paulo (UTC-3), I work async in English, and I write my decisions down. My case studies, with the numbers and how '
  'they were measured, are at <a href="https://erickteixeira.art">erickteixeira.art</a>. I would be glad to walk you through one.'],
 'list': [
  '<b>Problem to release, measured.</b> For a braiding studio I replaced a static price image with a booking product. After two rounds of '
  'usability testing the flow went from 6 steps to 3; I shipped it with AI agents and measured it after release: monthly bookings went '
  'from 16 to 40 (95% CI 1.37–4.78).',
  '<b>An interaction refined until it felt obvious.</b> In ThumbDrop, our internal AI thumbnail tool, I designed '
  'each AI step so its cost is visible before the user commits to it, with API keys kept in the '
  'user\'s own browser. A 30-minute Photoshop task now takes 3 minutes.',
  '<b>Standards others build with.</b> I fixed WCAG AA contrast at the token level of a design system (3.84:1 to 4.55:1) so every screen '
  'inherited it, and turned my team\'s specs and review history into a Claude Code skill that produced 30 ad pieces in 11 minutes in a '
  'measured test. For this work I was named Professional of the Year in Innovation &amp; Technology 2026.'],
}


# Tailored version for "Product Designer (AI & Innovation Focus)", Brazil, remote (via Jobgether; AI matching first).
# Same facts as EN, keyword-aligned to the posting. Not published on the site.
AIPD = copy.deepcopy(EN)
AIPD.update({
 'title': 'Erick Teixeira — Resume (Product Designer, AI &amp; Innovation)',
 'role': 'Senior Product Designer · AI &amp; Innovation',
 'focus': 'AI-Powered Experiences · Product Discovery &amp; Delivery · UX Research &amp; Usability Testing · Design Systems · WCAG · AI Prototyping',
 'loc': 'São Paulo, Brazil · 100% Remote',
 'sum': ('Senior Product Designer with 13 years in digital design, the last 5 at Canaltech (Magalu Group), focused on AI-powered products '
         'and innovation. I take products from discovery to delivery: qualitative and quantitative research, usability testing, user flows, '
         'high-fidelity UI, design systems, and functional prototypes built with generative AI tools and agents (Claude Code, Figma MCP). '
         'I design AI interactions for trust: visible cost before each AI call, clear processing states, and keys that never leave the user\'s '
         'browser. Named <b>Professional of the Year in Innovation &amp; Technology (2026)</b> for AI tools and design systems adopted across '
         'Design, Video, Marketing, Sales, and Journalism. Native Portuguese speaker, professional English.'),
})
_a = AIPD['jobs'][0]
_a['role'] = 'Visual &amp; Product Designer (Growth &amp; AI)'
_a['bullets'] = [
 '<b>ThumbDrop (AI-Powered Internal Product):</b> Led discovery and 2 usability testing rounds (6 participants each), designed the flows, '
 'high-fidelity UI, and a 49-variable Figma design system, and delivered a functional front-end with the Gemini and PhotoRoom generative AI '
 'APIs. AI UX for trust and predictability: cost shown before each AI call, an AI processing state with progress, and API keys kept only in '
 'the user\'s browser. Recorded thumbnail production fell from a 30-min Photoshop average to <b>3&nbsp;min</b>.',
 '<b>Agentic Design Workflow (Claude Code + Figma MCP):</b> Integrated the design system with an agentic workflow: codified team specs, '
 'tokens, quality rules, and review history into a reusable AI skill that rolls one key visual out into Meta, Google Display, Performance '
 'Max, and site takeovers inside Figma. <b>30 pieces in 11m&nbsp;09s</b> in a measured test (vs. 5–7.5&nbsp;h manually); JOVI Y21 Black Friday '
 'takeover in 27&nbsp;min, client-approved with zero revisions.',
 '<b>CT em Campo (Canaltech × Netshoes):</b> Discovery to delivery in 15&nbsp;days: research-driven dedicated commercial page, 2-mode '
 'tokenized design system (WCAG AA contrast fixed at the token level, 3.84:1 → 4.55:1), AI-generated key visuals, and a functional '
 'prototype for Engineering. Data-informed result: average time on the campaign page <b>+63%</b> (from ~51s); visitors ready to buy reached '
 'the buy click <b>27% faster</b> (from&nbsp;42s); became the standard sponsorship model.',
 EN['jobs'][0]['bullets'][0],
 '<b>Generative AI for Creative Teams:</b> Designed the Higgsfield generative image and video workflow adopted by Design and Video '
 '(complex image work from hours to ~30&nbsp;min); shipped the Black Friday AI campaign with virtual influencer <i>Lu do Magalu</i>.']
_ap = AIPD['jobs'][1]
_ap['bullets'] = [
 '<b>Nega Nagô (%s, 2026), Discovery to Delivery:</b> Replaced a static price image sent by DM with a mobile-first booking product. '
 'Ran 2 usability testing rounds across 4 user profiles (grayscale wireframe, then high fidelity), simplified the journey from 6 steps to 3, '
 'built a 36-variant design system, and delivered it with AI agents (real availability from Google Calendar, Figma-to-code fidelity '
 'checked with Playwright). Measured after launch: monthly bookings <b>2.5×</b> (16&nbsp;→&nbsp;40/month; 95%% CI 1.37–4.78, p&nbsp;=&nbsp;0.002).' % NEGA,
 '<b>erickteixeira.art (portfolio, 2026):</b> Bilingual (EN/PT) site built with AI agents: WCAG-minded accessible lightbox, reduced-motion '
 'support, GA4 custom events for behavior analysis, and automated QA with Playwright.',
 EN['jobs'][1]['bullets'][2]]
AIPD['skills'] = [
 ('AI Product Design', 'Generative AI Features, AI UX (loading and processing states, error handling, cost and latency transparency, user '
  'trust), Responsible AI, Prompt Engineering for Design and Prototyping'),
 ('Research &amp; Discovery', 'Product Discovery &amp; Delivery, Qualitative &amp; Quantitative Research, Usability Testing, User Flows, '
  'Information Architecture, Conversion Funnels, GA4 Custom Events, Data-Informed Decisions'),
 ('AI Tools &amp; Agents', 'Claude, Claude Code, Gemini, Figma MCP, Reusable Agent Skills, Higgsfield, Seedance, Kling, Nano Banana'),
 ('Figma &amp; Design Systems', 'Components, Auto Layout, Variables &amp; Modes, Libraries, Design Tokens, Design System Integrated with '
  'Agentic Development, Functional Prototypes (HTML/CSS/JS)'),
 ('Visual Design &amp; Accessibility', 'Web &amp; Mobile UI, Typography, Color, Hierarchy, Composition, WCAG AA, Motion'),
 ('Collaboration', 'Product, Engineering, Marketing, Sales, Video, Journalism; Agile/Scrum; Documented Design Decisions; Developer Handoff')]


# Tailored version for "Senior Production Designer" (Julius 2 Grow, LATAM remote, US team, paid media/social/print/decks).
# Same facts as SD/EN, reordered toward production at scale. Not published on the site.
PROD = copy.deepcopy(SD)
PROD.update({
 'title': 'Erick Teixeira — Resume (Senior Production Designer)',
 'role': 'Senior Production Designer · Paid Media, Social, Decks &amp; Brand Systems',
 'focus': 'Concept Adaptation across Formats · Figma Design Systems · Files to Spec · Motion &amp; Video · AI-Accelerated Production',
 'loc': 'São Paulo, Brazil (UTC-3) · 100% Remote · Available for U.S. business hours',
 'sum': ('Senior designer with 13 years of production and visual design, the last 5 at Canaltech (Magalu Group), Brazil\'s leading tech media '
         'platform, producing client-facing campaigns for brands such as Apple, Samsung, '
         'Motorola, Huawei, JOVI, and Netshoes. I take one approved concept across every format it needs (paid social, Google Display, '
         'Performance Max, site takeovers, presentation decks, motion) with strong typography, color, and layout, and prepare every file '
         'to spec. I keep Figma design systems clean and editable, and I use AI to speed up production without lowering the craft: '
         '<b>30 ad pieces in 11m&nbsp;09s</b> in a measured test. Named <b>Professional of the Year in Innovation &amp; Technology (2026)</b>.'),
})
_q = PROD['jobs'][0]
_q['role'] = 'Visual &amp; Product Designer (Campaigns, Brand &amp; Production)'
_q['bullets'] = [
 '<b>Paid Media Production at Scale:</b> Adapted key visuals into Meta (feed, stories, reels), Google Display, Performance Max, and site '
 'takeovers (desktop 768×250 top, 140×350 side panels, 426×100 mobile) for brand clients, with live, editable layers, design-system '
 'tokens, safe areas, and export specs per format. Turned the team\'s specs and review history into a reusable AI skill: <b>30 pieces in '
 '11m&nbsp;09s</b> in a measured test (vs. 5–7.5&nbsp;h manually); JOVI Y21 Black Friday takeover in 27&nbsp;min, client-approved with zero revisions.',
 '<b>Client Campaigns &amp; Feedback Rounds:</b> Directed visual storytelling passing <b>50M+ views</b> for <b>Apple, Samsung, Huawei, and '
 'Motorola</b>; iterate takeovers and social pieces with sales and client feedback while keeping the approved creative direction.',
 '<b>CT em Campo (Canaltech × Netshoes Sponsorship):</b> Concept to launch in 15&nbsp;days: brandbook, a 2-mode design system, AI-generated '
 'key visuals adapted into 12 campaign pieces, motion, and the campaign page. Average time on the page rose <b>+63%</b> (from ~51s).',
 '<b>Brand Identities, Decks &amp; Motion:</b> Designed hand-drawn brand cores for <i>Podcast Canaltech</i> and <i>CT News</i> (launching '
 'early 2027) and scaled them into patterns, social pieces, takeovers, a launch presentation deck exported to PDF, and native motion pieces '
 'in Figma Motion.',
 '<b>Generative AI Production:</b> Designed the Higgsfield image and video workflow adopted by the Design and Video teams (complex image '
 'manipulations from hours to ~30&nbsp;min); shipped the Black Friday AI campaign with virtual influencer <i>Lu do Magalu</i>.',
 EN['jobs'][0]['bullets'][0]]
PROD['skills'] = [
 ('Production', 'Concept Adaptation across Formats &amp; Sizes, Paid Social (Meta), Google Display &amp; Performance Max, Site Takeovers, '
  'Presentation &amp; Launch Decks, Files to Spec (sizes, safe areas, export formats and scales, file weight)'),
 ('Visual Design', 'Typography, Color, Layout &amp; Grids, Visual Balance, Hierarchy, Art Direction, Visual Identity Systems, Brand Guidelines'),
 ('Figma', 'Design Systems, Components, Variants, Variables &amp; Modes, Auto Layout, Libraries, Figma Motion'),
 ('Adobe &amp; Video', 'Photoshop, After Effects, Premiere Pro; 3D in Blender and Unreal Engine 5'),
 ('AI for Production', 'Claude Code &amp; Figma MCP (batch format rollout), Higgsfield, Seedance, Kling, Nano Banana'),
 ('Collaboration', 'Client-facing work with Sales, Marketing, Video, and Journalism teams; remote and async; feedback rounds')]


if __name__ == '__main__':
    for name, T in (('resume-en.html', EN), ('resume-pt.html', PT), ('resume-senior-designer.html', SD), ('resume-rga-en.html', RGA), ('resume-higgsfield-en.html', HIG), ('resume-toggl-en.html', TOG), ('resume-ai-product-en.html', AIPD), ('resume-production-en.html', PROD)):
        open(os.path.join(HERE, name), 'w', encoding='utf-8').write(build(T))
        print('resume/' + name)
    open(os.path.join(HERE, 'cover-letter-rga-en.html'), 'w', encoding='utf-8').write(build_letter(LETTER))
    print('resume/cover-letter-rga-en.html')
    open(os.path.join(HERE, 'cover-letter-higgsfield-en.html'), 'w', encoding='utf-8').write(build_letter(HIG_LETTER, HIG))
    print('resume/cover-letter-higgsfield-en.html')
    open(os.path.join(HERE, 'cover-letter-toggl-en.html'), 'w', encoding='utf-8').write(build_letter(TOG_LETTER, TOG))
    print('resume/cover-letter-toggl-en.html')
