import json
CSS="""@page{size:A4;margin:16mm 17mm 14mm}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Liberation Sans',Arial,Helvetica,sans-serif;color:#222;font-size:9.6pt;line-height:1.38}
h1{font-size:23pt;font-weight:700;letter-spacing:-.01em}
.hl{font-weight:700;font-size:11pt;margin-top:4px}
.meta{color:#555;margin-top:5px;font-size:9.4pt}.meta2{margin-top:3px;font-size:9.4pt}
h2{font-size:10.5pt;letter-spacing:.06em;text-transform:uppercase;border-bottom:1.3px solid #222;padding-bottom:3px;margin:15px 0 7px}
.job{display:flex;justify-content:space-between;font-weight:700;margin-top:9px}.job span:last-child{font-weight:400;color:#444}
.sub{margin:2px 0 3px}
ul{padding-left:15px;margin-top:2px}li{margin:2px 0;break-inside:avoid}.job{break-after:avoid}
p.sk{margin:3px 0}
.page2{break-before:page}
"""
def build(L):
    T=L
    h=['<!doctype html><html lang="%s"><head><meta charset="utf-8"><title>Erick Teixeira — CV</title><style>%s</style></head><body>'%(T['lang'],CSS)]
    h.append('<h1>Erick Teixeira</h1><div class="hl">%s</div><div class="meta">%s</div><div class="meta2">oerickteixeira@gmail.com · erickteixeira.art · linkedin.com/in/erick-teixeira-031b3a213</div>'%(T['headline'],T['loc']))
    h.append('<h2>%s</h2><p>%s</p>'%(T['sumh'],T['sum']))
    h.append('<h2>%s</h2>'%T['exph'])
    for j in T['jobs']:
        h.append('<div class="job"><span>%s</span><span>%s</span></div>'%(j[0],j[1]))
        if j[2]:h.append('<div class="sub">%s</div>'%j[2])
        h.append('<ul>'+''.join('<li>%s</li>'%b for b in j[3])+'</ul>')
    h.append('<h2>%s</h2>'%T['skh']+''.join('<p class="sk"><b>%s:</b> %s</p>'%s for s in T['skills']))
    for k in ['edu','courses','lang2']:
        h.append('<h2>%s</h2>'%T[k][0]+''.join('<p class="sk">%s</p>'%x for x in T[k][1]))
    h.append('</body></html>');return ''.join(h)
EN={'lang':'en','headline':'Senior Product Designer · Growth, Design Systems &amp; AI · UX/UI, AI agents and MCP','loc':'São Paulo, Brazil · Open to remote, hybrid or on-site',
'sumh':'Summary','sum':'Senior Product Designer with 13 years in design and digital products, working end to end: discovery, qualitative user research, UX/UI, design systems and quantitative impact measurement. I build AI into how the team works: I created an AI skill that runs in Claude Code and rolls out full ad campaigns inside Figma via MCP, using our design system (30 pieces in 11 minutes, approved without changes), designed the generative AI workflow adopted by the design and video teams at Canaltech (Magalu Group), and integrated the Gemini and PhotoRoom APIs into an internal tool. I prototype and ship interfaces in code with AI (HTML, CSS, JavaScript), accessible (WCAG) and tested with Playwright, with business acumen built alongside Marketing, Sales and Technology. Named Highlight of the Month in September 2026 for AI work that sped up my team and the teams around it.',
'exph':'Work experience','jobs':[
['Canaltech (Magalu Group) — Visual &amp; Product Designer','Sep 2021 – Present · São Paulo, Brazil','Cross-functional role across Marketing, Sales and Technology, designing digital products end to end, in the Growth team.',[
'<b>Recognition:</b> Highlight of the Month (September 2026) for AI work that changed how my team and the teams around it produce design.',
'<b>AI rollout skill (Claude Code + Figma MCP):</b> wrote our design team’s specs, quality rules and review history as a reusable AI skill that rolls out a key visual into every format (site takeover, Meta, Google Display, Performance Max) inside the real Figma file, using components, variables and text styles. Scale test: 30 pieces in 11 min 9 s, measured and screen-recorded, vs an estimated 5–7.5 h by hand. Validated on the JOVI Y21 Black Friday campaign: full site takeover in 27 min, approved by the client with zero change requests.',
'<b>AI applied to design:</b> on my own initiative, designed the generative AI production workflow (Higgsfield) now adopted by the design and video teams: image manipulations that took hours in Photoshop now take about 30 minutes, and the video team produces supporting videos and scenes on its own.',
'<b>ThumbDrop, AI thumbnail editor (internal product):</b> led research, prototyping and front-end development in HTML, CSS and JavaScript, integrating the Gemini and PhotoRoom APIs with credit cost shown before every call. Usability testing with 6 people per round across two iterative versions. In one recorded production, a thumbnail was ready in 3 minutes, versus a 30-minute average in the old workflow. Six thumbnails published on Canaltech and Canaltech Eletro, including a BYD sponsored editorial.',
'<b>CT em Campo, Canaltech × Netshoes sponsorship:</b> created the sponsorship’s dedicated surface with brand, a 2-mode design system, 18 assets across 6 placements and a coded landing page. Delivered solo in 15 days and adopted as the standard for sponsorship projects.',
'<b>Canaltech Link Hub, in-house link hub:</b> design system, cookie consent panel (LGPD) and first-party telemetry in a single 55 KB HTML file with no build step, validated by 176 automated Playwright assertions.',
'<b>Business acumen:</b> translated commercial rules and sponsorship contracts into product requirements and interfaces, aligning advertisers, leadership and the engineering team.',
'<b>Content design:</b> storytelling and visual language across YouTube (3.7M), Instagram (500K+) and WhatsApp (400K+), with campaigns for Apple, Samsung, Huawei and Motorola; content I directed has passed 50 million views.']],
['Petiskko Studio — Founder and Creative Director','2020 – Present · Freelance',None,[
'<b>Nega Nagô, booking product (2026):</b> replaced an image catalog sent by direct message with a dedicated booking flow at neganago.com. Led discovery, qualitative research through usability testing (4 user profiles, 2 rounds: wireframe and high-fidelity prototype), information architecture, a documented design system (9 sets, 36 variants) and the published front-end.',
'<b>Measured result:</b> the flow went from 6 steps with waiting to 3 without, and bookings rose from 16 to 40 per month (2.5×; 95% CI 1.37–4.78; p = 0.002) in a quantitative before-and-after analysis. Figma-to-code fidelity verified with Playwright at both breakpoints.',
'<b>Vitrine do Artesanato:</b> weekly landing pages for the client’s campaigns on RedeTV, turning TV audience into qualified traffic.']],
['Tudo em Acrílico — Web Designer and 3D Artist','Mar 2018 – Oct 2019 · São Paulo, Brazil',None,['Magento website (banners, seasonal campaigns and interface updates) and social media; trophies and awards for Nike, Google and TOTVS, from 3D model to physical piece.']],
['OMG Camisetas — Web Designer and Graphic Designer','May 2013 – Feb 2018 · São Paulo, Brazil',None,['Pop culture B2C e-commerce: pages, campaigns and product assets, plus a network of 5+ themed pages that drove audience and traffic to the store.']]],
'skh':'Skills','skills':[
('AI, agents and LLMs','AI agents and agentic workflows (Claude Code), writing reusable agent skills, MCP (Model Context Protocol) with Figma, LLM workflows (Claude, Gemini), prompt and context design, generative AI APIs (Gemini, PhotoRoom), QA of AI output (automated checks + human review), Higgsfield, AI in the design workflow'),
('Product Design and UX','end-to-end product design, product discovery, user research (qualitative and quantitative), usability testing, personas, user journeys and user flows, information architecture, wireframes, low- and high-fidelity prototyping, user-centered design, UX writing, product metrics'),
('Design Systems and UI','Figma (components, variants, variables with modes, auto layout), design tokens and token-to-CSS mapping, multi-brand theming, documentation, design system audits, responsive design, accessibility (WCAG)'),
('Growth and scale','campaign rollout at scale, conversion landing pages, funnel optimization, before-and-after impact measurement, first-party telemetry, consent management (LGPD)'),
('Prototyping in code with AI','HTML, CSS, JavaScript, responsive front-end, API integration, automated testing with Playwright'),
('Methods and collaboration','Agile methodologies (Scrum), iterative design, design thinking, cross-functional collaboration with Marketing, Sales and Technology, developer handoff'),
('Tools','Figma, Claude Code, Photoshop, Illustrator, After Effects, Premiere Pro, Blender, Unreal Engine 5')],
'edu':('Education',['SENAC — Graphic Design — 2016 to 2018','FMU — Associate Degree (Tecnólogo) in Information Technology Management — 2013 to 2015 (4 semesters)']),
'courses':('Courses and teaching',['Domestika — UX/UI project specialization: from research to accessibility · Introduction to Responsive Web Development with HTML and CSS · Introduction to JavaScript programming · Branding strategy with AI','Teaching — AI tools workshop for designers at Visão de Cria, a social impact project in Belo Horizonte — Apr 2026']),
'lang2':('Languages',['Portuguese: native · English: B2'])}
PT={'lang':'pt-BR','headline':'Senior Product Designer · Growth, Design System e IA · UX/UI, agentes de IA e MCP','loc':'São Paulo, SP · Remoto, híbrido ou presencial',
'sumh':'Resumo profissional','sum':'Senior Product Designer com 13 anos em design e produtos digitais, atuando de ponta a ponta: discovery, pesquisa qualitativa com usuários, UX/UI, design system e medição quantitativa de resultado. Levo a IA para dentro do jeito que o time trabalha: criei uma skill de IA que roda no Claude Code e desdobra campanhas inteiras dentro do Figma via MCP, usando o nosso design system (30 peças em 11 minutos, aprovadas sem ajuste), concebi o fluxo de IA generativa adotado pelos times de design e de vídeo do Canaltech (Grupo Magalu) e integrei as APIs Gemini e PhotoRoom em uma ferramenta interna. Prototipo e entrego interfaces em código com IA (HTML, CSS e JavaScript), acessíveis (WCAG) e testadas com Playwright, com visão de negócio construída junto a Marketing, Comercial e Tecnologia. Destaque do mês em setembro de 2026 pelo trabalho com IA que acelerou o meu time e os times ao redor.',
'exph':'Experiência profissional','jobs':[
['Canaltech (Grupo Magalu) — Visual &amp; Product Designer','Set 2021 – Atual · São Paulo, SP','Atuação transversal entre Marketing, Comercial e Tecnologia na concepção de produtos digitais de ponta a ponta, no time de Growth.',[
'<b>Reconhecimento:</b> Destaque do mês (setembro de 2026) pelo trabalho com IA que mudou a forma como o meu time e os times ao redor produzem design.',
'<b>Skill de desdobramento com IA (Claude Code + Figma MCP):</b> transformei as specs, as regras de qualidade e o histórico de revisão do time de design em uma skill de IA reutilizável, que desdobra um KV em todos os formatos (envelopamento, Meta, Google Display e Performance Max) dentro do arquivo real do Figma, com componentes, variáveis e estilos de texto. Teste de escala: 30 peças em 11 min 9 s, medido e gravado em tela, contra 5 a 7,5 h estimadas na mão. Validada na campanha de Black Friday da JOVI Y21: envelopamento completo em 27 min, aprovado pelo cliente sem nenhum pedido de ajuste.',
'<b>IA aplicada a design:</b> concebi por iniciativa própria o fluxo de produção com IA generativa (Higgsfield), hoje adotado pelos times de design e de vídeo: manipulações de imagem que levavam horas no Photoshop passaram a levar cerca de 30 minutos, e o time de vídeo passou a produzir sozinho vídeos e cenas de apoio.',
'<b>ThumbDrop, editor de thumbnails com IA (produto interno):</b> conduzi pesquisa, prototipação e desenvolvimento front-end em HTML, CSS e JavaScript, integrando as APIs Gemini e PhotoRoom com custo em créditos visível antes de cada chamada. Testes de usabilidade com 6 pessoas por rodada, em duas versões iterativas. Em uma produção registrada, a thumb ficou pronta em 3 minutos, contra média de 30 minutos do fluxo antigo. Seis thumbs publicadas no Canaltech e no Canaltech Eletro, incluindo um publieditorial BYD.',
'<b>CT em Campo, patrocínio Canaltech × Netshoes:</b> criei a superfície dedicada do patrocínio com marca, design system em 2 modos, 18 peças em 6 posicionamentos e landing page codificada. Entrega solo em 15 dias, adotada como padrão para projetos de patrocínio.',
'<b>Canaltech Link Hub, hub de links próprio:</b> design system, painel de consentimento de cookies (LGPD) e telemetria first-party em um único HTML de 55 KB, sem etapa de build, validado por 176 asserções automatizadas em Playwright.',
'<b>Visão de negócio:</b> traduzi regras comerciais e contratos de patrocínio em requisitos de produto e interfaces, alinhando anunciantes, lideranças e time técnico.',
'<b>Design de conteúdo:</b> narrativa e linguagem visual em YouTube (3,7M), Instagram (500K+) e WhatsApp (400K+), com campanhas para Apple, Samsung, Huawei e Motorola; conteúdos que dirigi somam mais de 50 milhões de visualizações.']],
['Petiskko Studio — Fundador e Diretor Criativo','2020 – Atual · Freelance',None,[
'<b>Nega Nagô, produto de agendamento (2026):</b> troquei um catálogo em imagem enviado pelo direct por um fluxo de agendamento próprio em neganago.com. Conduzi discovery, pesquisa qualitativa com testes de usabilidade (4 perfis, 2 rodadas: wireframe e protótipo de alta fidelidade), arquitetura da informação, design system documentado (9 conjuntos, 36 variantes) e o front-end publicado.',
'<b>Resultado medido:</b> o fluxo caiu de 6 passos com espera para 3 sem espera e os agendamentos subiram de 16 para 40 por mês (2,5×; IC 95% 1,37–4,78; p = 0,002), em análise quantitativa antes e depois do lançamento. Fidelidade entre Figma e código verificada com Playwright nos dois breakpoints.',
'<b>Vitrine do Artesanato:</b> landing pages semanais para as campanhas do cliente na RedeTV, convertendo audiência de TV em tráfego qualificado.']],
['Tudo em Acrílico — Web Designer e 3D Artist','Mar 2018 – Out 2019 · São Paulo, SP',None,['Site em Magento (banners, campanhas sazonais e ajustes de interface) e redes sociais; troféus e premiações para Nike, Google e TOTVS, do modelo 3D à peça física.']],
['OMG Camisetas — Web Designer e Designer Gráfico','Mai 2013 – Fev 2018 · São Paulo, SP',None,['E-commerce B2C de cultura pop: páginas, campanhas e peças de produto, além de uma rede de 5+ páginas temáticas que gerava audiência e tráfego para a loja.']]],
'skh':'Competências','skills':[
('IA, agentes e LLMs','agentes de IA e fluxos agênticos (Claude Code), criação de skills reutilizáveis para agentes, MCP (Model Context Protocol) com o Figma, fluxos com LLM (Claude, Gemini), design de prompt e de contexto, APIs de IA generativa (Gemini, PhotoRoom), QA de resultado de IA (checagem automática + revisão humana), Higgsfield, IA no fluxo de design'),
('Product Design e UX','product design ponta a ponta, product discovery, pesquisa com usuário (qualitativa e quantitativa), testes de usabilidade, personas, jornadas e fluxos de usuário, arquitetura da informação, wireframes, prototipação de baixa e alta fidelidade, design centrado no usuário, UX writing, métricas de produto'),
('Design System e UI','Figma (componentes, variantes, variáveis com modos, auto layout), design tokens e mapeamento de tokens para CSS, temas multimarca, documentação, auditoria de design system, design responsivo, acessibilidade (WCAG)'),
('Growth e escala','desdobramento de campanhas em escala, landing pages de conversão, otimização de funil, medição de impacto antes e depois, telemetria first-party, consentimento LGPD'),
('Prototipagem em código com IA','HTML, CSS, JavaScript, front-end responsivo, integração de APIs, testes automatizados com Playwright'),
('Metodologias e colaboração','metodologias ágeis (Scrum), design iterativo, design thinking, colaboração multidisciplinar com Marketing, Comercial e Tecnologia, handoff para desenvolvimento'),
('Ferramentas','Figma, Claude Code, Photoshop, Illustrator, After Effects, Premiere Pro, Blender, Unreal Engine 5')],
'edu':('Formação acadêmica',['SENAC — Design Gráfico — 2016 a 2018','FMU — Tecnólogo em Gestão da Tecnologia da Informação — 2013 a 2015 (4 semestres)']),
'courses':('Cursos e docência',['Domestika — Especialização do projeto UX/UI: da pesquisa à acessibilidade · Introdução ao desenvolvimento de Web Responsive com HTML e CSS · Introdução à programação em JavaScript · Estratégia de branding com IA','Docência — workshop de ferramentas de IA para designers no Visão de Cria, projeto de impacto social em Belo Horizonte — Abr 2026']),
'lang2':('Idiomas',['Português: nativo · Inglês: B2'])}
if __name__ == '__main__':
    open('cv_en.html','w').write(build(EN));open('cv_pt.html','w').write(build(PT))
