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
 'role': 'Senior Product Designer · Growth, Design Systems &amp; AI',
 'focus': 'UX/UI · Brand Systems · Agentic AI Workflows (Claude Code &amp; Figma MCP) · Motion · Front-End Prototyping',
 'loc': 'São Paulo, Brazil (UTC-3 · US Eastern &amp; European overlap) · Open to Global Remote',
 'h_sum': 'Summary',
 'sum': ('Senior Product Designer with 13 years of experience across digital products, growth surfaces, brand systems, and coded '
         'prototypes — the last 5 at Canaltech (Magalu Group, one of Latin America\'s largest retail and tech media ecosystems). '
         'Named <b>Professional of the Year in Innovation &amp; Technology (2026)</b> for building agentic AI workflows (Claude Code + '
         'Figma MCP), internal AI tools, and generative pipelines adopted across Design, Video, Marketing, Sales, and Journalism. '
         'Proven track record shipping accessible (WCAG AA), Playwright-tested interfaces and directing multi-channel content '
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
    'Figma design system, and front-end development (HTML/CSS/JS) integrating Gemini and PhotoRoom APIs with upfront credit-cost '
    'transparency — cutting recorded thumbnail production from a 30-min Photoshop average to <b>3&nbsp;min</b> (piloted across Canaltech and '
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
    'Engineered <i>Canaltech Link Hub</i> — a single 55&nbsp;KB zero-dependency HTML surface with LGPD consent, keyboard accessibility, '
    'first-party telemetry, and <b>176 automated Playwright assertions</b>.']},
  {'co': 'Petiskko Studio', 'role': 'Founder &amp; Independent Product / Brand Designer', 'meta': '2020 – Present · São Paulo, Brazil (Freelance)',
   'bullets': [
    '<b>Nega Nagô (%s, 2026):</b> Designed and shipped an end-to-end WhatsApp booking product integrated with Google Calendar (freeBusy '
    'API), replacing a static DM price image. Led 2 usability testing rounds across 4 user profiles (grayscale wireframe + high-fidelity), '
    'built a 36-variant design system, and verified Figma-to-code fidelity via Playwright — reducing booking steps from 6 to 3 and lifting '
    'monthly bookings <b>2.5×</b> (16&nbsp;→&nbsp;40/month; 95%% CI 1.37–4.78, p&nbsp;=&nbsp;0.002).' % NEGA,
    '<b>Vitrine do Artesanato:</b> Designed and shipped weekly conversion-focused campaign landing pages synchronized with national TV '
    'broadcasts (RedeTV), turning live broadcast audiences into qualified e-commerce traffic.']},
  {'co': 'Tudo em Acrílico', 'role': 'Web Designer &amp; 3D Artist', 'meta': 'Mar 2018 – Oct 2019 · São Paulo, Brazil',
   'bullets': ['Managed Magento e-commerce interface updates, banners, and seasonal campaigns; modeled and delivered custom 3D-to-physical '
               'awards and trophies for <b>Nike, Google, and TOTVS</b>.']},
  {'co': 'OMG Camisetas', 'role': 'Web &amp; Graphic Designer', 'meta': 'May 2013 – Feb 2018 · São Paulo, Brazil',
   'bullets': ['Designed storefront UI, seasonal campaigns, and product assets for a B2C pop-culture e-commerce, building and scaling a '
               'network of 5+ themed content channels that drove organic store acquisition.']}],
 'h_sk': 'Core Skills',
 'skills': [
  ('AI &amp; Agentic Workflows', 'Claude Code, Reusable Agent Skills, MCP (Model Context Protocol — Figma &amp; Higgsfield), Prompt &amp; '
   'Context Engineering, Gemini &amp; PhotoRoom APIs, Generative Video/Image Pipelines (Higgsfield, Seedance, Kling, Nano Banana)'),
  ('Product, Growth &amp; UX', 'End-to-End Product Design, Product Discovery, Qualitative &amp; Quantitative Research, Usability Testing, '
   'Information Architecture, Conversion Funnels, First-Party Telemetry &amp; GA4 Custom Events, Consent UX (LGPD/GDPR)'),
  ('Design Systems &amp; Brand', 'Figma (Components, Variants, Variables &amp; Multi-Brand Modes, Auto Layout), Design Tokens &amp; '
   'Token-to-CSS Mapping, WCAG AA Accessibility, Visual Identity Systems, Brand Guidelines'),
  ('Code Prototyping &amp; Motion', 'HTML5, CSS3, JavaScript, API Integration, Automated QA (Playwright), Figma Motion (via MCP), After '
   'Effects, Premiere Pro, Blender, Unreal Engine 5'),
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
 'role': 'Senior Product Designer · Growth, Design Systems e IA',
 'focus': 'UX/UI · Sistemas de marca · Fluxos agênticos com IA (Claude Code e Figma MCP) · Motion · Prototipagem front-end',
 'loc': 'São Paulo, SP · Remoto, híbrido ou presencial',
 'h_sum': 'Resumo',
 'sum': ('Senior Product Designer com 13 anos de experiência em produtos digitais, superfícies de growth, sistemas de marca e protótipos '
         'em código — os últimos 5 no Canaltech (Grupo Magalu, um dos maiores ecossistemas de varejo e mídia de tecnologia da América '
         'Latina). Eleito <b>Profissional do Ano em Inovação e Tecnologia (2026)</b> por criar fluxos agênticos com IA (Claude Code + Figma '
         'MCP), ferramentas internas de IA e pipelines generativos adotados por Design, Vídeo, Marketing, Comercial e Jornalismo. Histórico '
         'de entregas de interfaces acessíveis (WCAG AA) testadas com Playwright e de direção de conteúdo multicanal com mais de 50 milhões '
         'de visualizações para marcas globais como Apple, Samsung, Motorola e Huawei.'),
 'h_exp': 'Experiência profissional',
 'jobs': [
  {'co': 'Canaltech (Grupo Magalu)', 'role': 'Visual &amp; Product Designer (Growth e IA)', 'meta': 'Set 2021 – Atual · São Paulo, SP',
   'desc': 'Principal plataforma de mídia de tecnologia do Brasil (3,7M+ no YouTube, 500K+ no Instagram, 400K+ no WhatsApp), parte do Magazine Luiza (Grupo Magalu).',
   'bullets': [
    '<b>Prêmio e liderança transversal:</b> eleito <i>Profissional do Ano em Inovação e Tecnologia (dez 2026)</i> e <i>Destaque do mês '
    '(set 2026)</i> por criar ferramentas de IA e design systems que aceleraram as entregas de Design, Marketing, Comercial, Vídeo, '
    'Jornalismo e Engenharia.',
    '<b>ThumbDrop (produto interno com IA):</b> conduzi o discovery de ponta a ponta, 2 rodadas de teste de usabilidade (6 participantes '
    'cada), um design system de 49 variáveis no Figma e o desenvolvimento front-end (HTML/CSS/JS) integrando as APIs Gemini e PhotoRoom, '
    'com o custo em créditos visível antes de cada chamada — a produção registrada de uma thumb caiu da média de 30 min no Photoshop para '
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
    'Claude MCP. Desenvolvi o <i>Canaltech Link Hub</i> — um único HTML de 55&nbsp;KB sem dependências, com consentimento LGPD, navegação por '
    'teclado, telemetria first-party e <b>176 asserções automatizadas em Playwright</b>.']},
  {'co': 'Petiskko Studio', 'role': 'Fundador e Product / Brand Designer independente', 'meta': '2020 – Atual · São Paulo, SP (Freelance)',
   'bullets': [
    '<b>Nega Nagô (%s, 2026):</b> desenhei e publiquei um produto de agendamento de ponta a ponta que termina no WhatsApp, integrado ao '
    'Google Agenda (API freeBusy), no lugar de uma imagem de preços enviada por direct. Conduzi 2 rodadas de teste de usabilidade com 4 '
    'perfis (wireframe em cinza + alta fidelidade), construí um design system com 36 variantes e verifiquei a fidelidade Figma × código '
    'com Playwright — os passos do agendamento caíram de 6 para 3 e os agendamentos mensais subiram <b>2,5×</b> (16&nbsp;→&nbsp;40/mês; IC 95%% '
    '1,37–4,78, p&nbsp;=&nbsp;0,002).' % NEGA,
    '<b>Vitrine do Artesanato:</b> desenhei e publiquei landing pages semanais de campanha, focadas em conversão e sincronizadas com a '
    'exibição em TV aberta (RedeTV), transformando a audiência ao vivo em tráfego qualificado para o e-commerce.']},
  {'co': 'Tudo em Acrílico', 'role': 'Web Designer e 3D Artist', 'meta': 'Mar 2018 – Out 2019 · São Paulo, SP',
   'bullets': ['Cuidei das atualizações de interface, banners e campanhas sazonais do e-commerce em Magento; modelei e entreguei troféus e '
               'premiações personalizados, do 3D à peça física, para <b>Nike, Google e TOTVS</b>.']},
  {'co': 'OMG Camisetas', 'role': 'Web Designer e Designer Gráfico', 'meta': 'Mai 2013 – Fev 2018 · São Paulo, SP',
   'bullets': ['Desenhei a interface da loja, campanhas sazonais e peças de produto de um e-commerce B2C de cultura pop, criando e escalando '
               'uma rede de 5+ canais temáticos de conteúdo que gerava aquisição orgânica para a loja.']}],
 'h_sk': 'Competências',
 'skills': [
  ('IA e fluxos agênticos', 'Claude Code, skills reutilizáveis para agentes, MCP (Model Context Protocol — Figma e Higgsfield), engenharia '
   'de prompt e de contexto, APIs Gemini e PhotoRoom, pipelines de vídeo e imagem com IA generativa (Higgsfield, Seedance, Kling, Nano Banana)'),
  ('Produto, growth e UX', 'product design de ponta a ponta, product discovery, pesquisa qualitativa e quantitativa, testes de usabilidade, '
   'arquitetura da informação, funis de conversão, telemetria first-party e eventos personalizados no GA4, UX de consentimento (LGPD/GDPR)'),
  ('Design system e marca', 'Figma (componentes, variantes, variáveis e modos multimarca, auto layout), design tokens e mapeamento de '
   'tokens para CSS, acessibilidade WCAG AA, sistemas de identidade visual, guias de marca'),
  ('Prototipagem em código e motion', 'HTML5, CSS3, JavaScript, integração de APIs, QA automatizado (Playwright), Figma Motion (via MCP), '
   'After Effects, Premiere Pro, Blender, Unreal Engine 5'),
  ('Colaboração e métodos', 'execução multidisciplinar (Engenharia, Produto, Marketing, Comercial, Vídeo, Jornalismo), Agile/Scrum, '
   'DesignOps, handoff para desenvolvimento')],
 'h_edu': 'Formação e docência',
 'edu': ['<b>Design Gráfico</b> — Centro Universitário Senac · 2016 – 2018',
         '<b>Gestão da Tecnologia da Informação (tecnólogo, 4 semestres cursados)</b> — FMU · 2013 – 2015',
         '<b>Instrutor, fluxos com IA para designers</b> — <i>Visão de Cria</i> (projeto de impacto social, Belo Horizonte) · Abr 2026'],
 'h_lang': 'Idiomas',
 'langs': '<b>Português:</b> nativo · <b>Inglês:</b> proficiência profissional',
}

if __name__ == '__main__':
    for name, T in (('resume-en.html', EN), ('resume-pt.html', PT)):
        open(os.path.join(HERE, name), 'w', encoding='utf-8').write(build(T))
        print('resume/' + name)
