# Posicionamento 2027: Senior Product Designer + AI-native builder

Erick pediu (dez 2026): continuar Senior Product Designer, mas também estar apto a vagas "full stack AI" e "end-to-end com IA",
em que construir o código com agente de IA é aceito e o que a empresa quer é o produto pronto e bom de usar. Muitas vezes o time
já tem um engenheiro que revisa. Este plano liga a pesquisa de mercado, o currículo e o portfólio.

## 1. Pesquisa de mercado (dez 2026)

Amostra de vagas reais e de material público. Não é pesquisa estatística, e os salários vêm de anúncios e agregadores, então são indicativos.

**Títulos que pedem o perfil do Erick:**

| Título | O que pede | Exemplo |
|---|---|---|
| AI-Native (Sr.) Product Designer | Desenha os fluxos e dirige Cursor, v0, Lovable ou Claude até virar produto funcionando. Front-end suficiente para julgar o resultado (componentes, layout, responsivo, estado básico). Cases mostrando uso de IA. | Metalab (remoto, fusos das Américas) |
| AI-Native Full-Stack Product Designer | Dono do resultado de design, dashboards complexos, estratégia de produto, fluxos com IA. | Atria (US$ 100–180 mil/ano, segundo agregador) |
| Product Designer com "vibe coding" | Transformar ideias em protótipos interativos com assistentes de código. | TikTok UX (US$ 108–208 mil/ano anunciados) |
| Design Engineer / AI Design Engineer | Prototipar em código com Claude Code e Cursor, com portfólio de design. | Vários anúncios remotos |
| Creative Technologist / AI Specialist | Sprints de uma semana: pegar um problema de cliente e construir uma demo funcionando com Claude Code. | Inspired Thinking Group (UK, remoto) |
| AI Product Prototyper | Protótipos de produto com Claude, Cursor, Copilot. | IxDF Jobs e outros |

**Títulos para ter cuidado:**
- **Product Engineer:** é um engenheiro de software com visão de produto. As empresas esperam código que ele revisa e mantém.
- **Full Stack Engineer** e **AI Engineer:** costumam ter teste técnico ao vivo, muitas vezes sem IA. As regras variam por empresa e por etapa; Google e Canva já permitem IA no live coding, mas várias empresas ainda proíbem.
- **Regra:** antes de aplicar, perguntar ao recrutador que ferramentas valem em cada etapa.

**Sinais de mercado:**
- Relatório de IA da Figma (2026, 8.403 respostas): a parcela de designers que participam do desenvolvimento passou de 7% para 41% em dois anos. O número vem dos canais da Figma; o relatório completo fica atrás de um formulário.
- Anúncios repetem a mesma ideia: o valor está em saber o que construir e julgar se o resultado está bom, porque executar ficou barato.
- Salários para designers remotos na América Latina variam muito entre fontes (de ~US$ 3 mil a 28 mil/mês nos anúncios). Tratar como ordem de grandeza.

**O que eles pedem e o Erick já prova (com case):**
- Dirigir agente de IA até o produto funcionar: o portfólio inteiro, ThumbDrop, Nega Nagô, CT em Campo.
- Integrar APIs de terceiros: Gemini + PhotoRoom (ThumbDrop), Google Calendar freeBusy via endpoint PHP (Nega Nagô).
- Publicar: Hostinger + domínio próprio (neganago.com, erickteixeira.art).
- Medir: GA4 com eventos personalizados (portfólio); próxima rodada no Nega Nagô.
- Qualidade verificável: QA com Playwright (Nega 24/24 medidas, Link Hub 176 asserções).
- Decisão de produto por trás da técnica: Google Calendar em vez de banco de dados (custo e rotina da cliente); chaves de API só no navegador (ThumbDrop).

**Lacunas (honestas) e como fechar:**
1. **React / Next.js.** Muitos anúncios citam. Os produtos do Erick são HTML/CSS/JS sem framework. Fechar com um projeto pequeno em Next.js feito com o agente, publicado na Vercel.
2. **Git/GitHub.** Alguns anúncios pedem. O portfólio já vive num repositório GitHub, com commits feitos pelo agente. Vale o Erick saber abrir PR, ler um diff e revisar uma mudança.
3. **Live coding sem IA.** Não é o perfil. Filtrar essas vagas e dizer cedo: "eu construo com agentes de IA, não escrevo código à mão".

## 2. Posicionamento

- **Título principal (sempre):** Senior Product Designer.
- **Segunda linha:** AI-native builder: do problema ao produto no ar, dirigindo agentes de IA.
- **Frase-guia:** "Eu desenho o produto e entrego ele funcionando: design system, front-end, integrações de API, analytics e deploy. Construo dirigindo agentes de IA e verifico com testes automatizados; engenheiros revisam e somam, não precisam começar do zero."
- **Nunca dizer:** "full stack engineer", "escrevo código", "back-end complexo", "banco de dados" (nenhum produto publicado usa banco de dados).
- **Pode dizer (é verdade):** integrações de API, endpoint PHP, deploy, domínios, analytics, QA automatizado, front-end publicado.

## 3. Currículo (resume/build_resume.py, EN + PT)

- **Linha de cargo:** "Senior Product Designer · AI-Native Product Builder".
- **Linha de foco:** "End-to-end with AI coding agents: UX/UI · Design Systems · Front-End · API Integrations · Analytics &amp; Deploy".
- **Resumo:** adicionar a frase de como constrói (agentes + QA automatizado) e o que entrega (front-end, APIs, analytics, deploy).
- **ThumbDrop:** chaves do Gemini e do PhotoRoom informadas pelo usuário e guardadas só no navegador (publicável sem expor credencial).
- **Nega Nagô:** endpoint PHP na Hostinger que consulta o Google Calendar freeBusy, escolhido no lugar de banco de dados por custo e pela rotina da cliente; domínio próprio.
- **Novo bullet:** o próprio portfólio (bilíngue, GA4 com eventos, sitemap, acessibilidade, QA Playwright), construído com agentes.
- **Competências:** novo grupo "End-to-End Building with AI".
- Validar: 2 páginas, `AI` nunca extraído como `Al`, links (mailto, site, LinkedIn, neganago.com).

## 4. Portfólio (próxima rodada, depois do currículo)

1. **Home, hero:** manter "Senior Product Designer"; subtítulo cita "do Figma ao ar com agentes de IA".
2. **Cases:** um bloco curto "Como foi construído / How it was built" em cada case com código, com a stack real e a decisão de produto:
   - **Nega Nagô:** Google Calendar freeBusy via PHP, Hostinger + domínio, por que não banco de dados. GA4 quando entrar.
   - **ThumbDrop:** APIs Gemini + PhotoRoom, chaves só no navegador, custo de API visível.
   - **CT em Campo:** protótipo vivo entregue à tecnologia.
3. **Sobre:** linha "Do Figma ao ar: design, front-end, integrações e deploy, com agentes de IA".
4. O texto do currículo e o do portfólio usam as mesmas palavras para os mesmos fatos.

## 5. Busca no LinkedIn (vagas e posts)

- `"AI native" "product designer"`
- `"design engineer" AI remote`
- `"creative technologist" "Claude Code"`
- `"AI prototyper"`
- `"product designer" "vibe coding"`
- `"product designer" AI remote LATAM`
- Cortar ruído: `NOT "power automate" NOT "forward deployed"`.

## Fontes

- Metalab, AI Native Sr. Product Designer: https://job-boards.greenhouse.io/metalab/jobs/7951983 · https://builtin.com/job/ai-native-product-designer/9464219
- Atria, AI-Native Full-Stack Product Designer: https://www.jobleads.com/us/job/ai-native-full-stack-product-designer-remote--united-states--e1a0584a54bd5ad54eddb7f264c8d38b0
- Adobe, AI-Driven Full-Stack Designer-Engineer: https://freehire.me/jobs/ai-driven-full-stack-designer-engineer-adobe-tgsgayfs
- Design Engine, Product Designer AI Research: https://jobs.designengine.com/jobs/product-designer-ai-research/
- Vibe coding e títulos: https://www.goodvibecode.com/vibecoding/can-vibe-coders-get-a-job · https://blog.remotevibecodingjobs.com/vibe-coding-jobs-guide-2026/
- Creative Technologist / AI Specialist: https://apply.workable.com/itg/jobs/view/06195EE7A1.md · https://builtin.com/job/creative-technologist/7780425
- AI Product Prototyper: https://ixdf.org/jobs/ai-product-prototyper-remote
- Product engineer: https://posthog.com/blog/product-engineer-vs-software-engineer · https://www.atlassian.com/blog/jira/how-ai-turns-software-engineers-into-product-engineers
- Entrevistas com IA: https://jobsbyculture.com/blog/take-home-vs-live-coding-2026 · https://github.com/alexeygrigorev/ai-engineering-field-guide/blob/main/interview/05-trends.md
- Figma 2026 AI report: https://www.figma.com/blog/2026-ai-report/ · https://www.figma.com/reports/2026-ai-report/
- Salários LATAM: https://www.remoterocketship.com/country/latin-america/jobs/senior-product-designer/ · https://gentyrecruitment.io/insights/latam-product-designer-salaries · https://matcha.fm/jobs/product-designer/brazil
