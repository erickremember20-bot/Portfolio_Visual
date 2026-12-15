# Nega Nagô v2 — plano de UI/UX (dez 2026)

> Ordem (dez 2026): a marca vem primeiro, ver `PLANO-marca.md`. Este plano de produto aplica a marca nova.

Objetivo do Erick: levar o Nega Nagô a um nível de craft de produto que se sustente numa entrevista em Meta, Netflix,
Amazon ou TikTok. A v1 funciona e foi validada (agendamentos 16 → 40/mês; passos 6 → 3). A v2 não troca o que funciona:
melhora a experiência e prova a melhora com dados.

Fonte da v1: zip `nega-nago-final.zip` (dez 2026). Telas: `#tela-home`, `#tela-produto`, `#tela-agendamento`.
Back-end mantido: PHP `agenda/agenda.php` → Google Calendar freeBusy (manhã 06–12 h, tarde 12–18 h, cache de 10 min).
`agenda/private/service-account.json` é segredo: nunca entra no git nem em print.

## 1. A régua (o que essas empresas avaliam num case)
1. **Problema enquadrado com evidência:** o que travava, medido.
2. **Craft:** espaçamento, tipo, estados, motion e detalhe em todas as telas, não só na capa.
3. **Sistema:** tokens e componentes com estados, documentados.
4. **Acessibilidade:** WCAG 2.2 AA verificada, não declarada.
5. **Decisões com trade-off explícito:** o que foi descartado e por quê.
6. **Medição:** hipótese → métrica → resultado (ou "em medição", nunca inventado).

## 2. Diagnóstico da v1 (medido em 390 × 844, Playwright, 15/12/2026)
| Tela | Altura | Telas | Achados |
|---|---|---|---|
| 1 · Home | 1.627 px | 1,9 | 13 estilos em grade 3 col, galeria em carrossel; ok |
| 2 · Produto | 960 px | 1,1 | foto baixa (~150 px); rodapé mostra "—" antes de escolher o tamanho |
| 3 · Agendamento | **1.947 px** | **2,3** | ver abaixo |

Tela 3, bloco a bloco (posição do título): Nome 80 · Onde 213 · **Dia 416 → Período 865 (calendário = ~450 px)** ·
Pagamento 1.117 · Resumo 1.245 → fim 1.947.
- **Resumo duplicado:** sinal e total aparecem no card de resumo e de novo no rodapé fixo.
- **Resumo antes de existir:** 6 linhas com "—" ocupam ~400 px até a cliente preencher.
- **Toque:** 35 alvos abaixo de 44 px (31 dias a 47 × 38; Voltar 62 × 32; setas do mês 26 × 30).
- **Tipo:** uma família só (Roboto Condensed); 68 textos a 14 px, condensada em corpo pequeno cansa a leitura.
- **Ordem:** pede o nome primeiro, e o que é escasso (a data) só aparece no meio da página.
- **Mês inteiro aberto:** a cliente percorre 31 dias para achar os poucos livres.

## 3. Pesquisa (fontes no fim)
- **Abrir na primeira data livre, não no mês:** guias de booking recomendam mostrar os próximos dias com vaga, puxar o
  primeiro horário disponível e agrupar por manhã/tarde. O Booksy, num dia sem vaga, oferece "ir para a primeira data livre".
- **Calendário só para datas próximas e com dias indisponíveis desabilitados e explicados** (NN/g, Date-Input Patterns).
- **Disponibilidade visível no próprio dia:** a Baymard nota que, quando o calendário não deixa claro o que está livre, a
  pessoa gasta tempo conferindo e abandona.
- **Uma decisão por vez reduz atrito** (GOV.UK / Smashing, "One thing per page"); um teste com 24 pessoas (Etre, A List Apart)
  mostrou formulário em acordeão **mais rápido** e sem perda de conversão. Evidência fraca de "+X% de conversão": não prometer
  número; medir.
- Limite do material: a base de dados da skill UI UX Pro Max e os scripts da TASTE não vieram sincronizados (só o SKILL.md);
  usamos as regras de prioridade delas + esta pesquisa.

## 4. Decisão central: a tela 3 continua uma tela, mas vira uma decisão por vez
Por que não quebrar em várias telas: o case diz "6 passos → 3". Mais telas desfaz o resultado e soma carregamentos.
**Solução: acordeão progressivo dentro da tela 3.** Cada bloco aberto pede uma decisão; ao responder, ele fecha numa linha
de resumo editável ("Qui, 19 dez · Manhã  ✎") e o próximo abre. A página nunca passa de ~1,2 tela.

Nova ordem (o escasso primeiro, o pessoal por último):
1. **Quando** — dia + período juntos (é uma decisão só para a cliente).
2. **Onde** — Estúdio / A domicílio (CEP e número só se "domicílio").
3. **Sinal** — PIX / Cartão, com o valor do sinal no próprio botão.
4. **Seu nome** — último campo, já com o pedido montado (menor abandono por pedir dado pessoal cedo).
→ **Finalizar e enviar no Zap** (o fluxo e a mensagem do `enviarZap()` não mudam).

Resumo: sai o card de 400 px. Fica **uma barra fixa** com total + sinal e um "Ver resumo" que abre um bottom sheet. O botão
diz o que falta ("Falta o dia") e fica ativo quando completa.

Meta: tela 3 de **2,3 → ≤ 1,2 telas** em 390 × 844; zero alvo abaixo de 44 px.

## 5. O calendário (aguardando os prints do Erick para fechar o visual)
- **Faixa dos próximos 14 dias** (rolagem horizontal, dia 56 × 72 px): dia da semana, número, e dois pontos (manhã, tarde)
  cheios = livre, vazios = ocupado. Abre já no primeiro dia livre.
- Ao tocar o dia, **Manhã / Tarde** aparecem logo abaixo, só com o que está livre naquele dia.
- **"Ver o mês"** abre o mês inteiro num bottom sheet, para quem planeja com antecedência (alvos de 48 px).
- Dia sem vaga: desabilitado, com motivo no leitor de tela ("sem horário livre").
- Agenda falhou ao carregar: mantém a saída atual ("Chama a gente no WhatsApp"), mas como estado desenhado, não texto solto.
- Skeleton enquanto carrega (sem salto de layout).

## 6. Telas 1 e 2
- **Home:** hero com a especialista e a prova (+13 anos, Zumbi dos Palmares) sem perder a grade logo na primeira dobra;
  duração e "a partir de R$" no card do estilo (decidir com a Mayara se mostra preço); galeria com fotos reais maiores.
- **Produto:** foto maior (~45% da primeira tela); tamanhos como lista com ilustração de comprimento (já existe), preço e
  duração alinhados; rodapé fixo só aparece com valor quando há tamanho escolhido ("Escolha um tamanho" no lugar de "—").
- **Voltar** com 44 px e o gesto do navegador preservado (cada tela com estado no histórico).

## 7. Sistema (Figma + código)
- Tokens: cores atuais da marca (terracota, chocolate, creme) com pares de contraste medidos; escala de espaço 4/8.
- Tipo: Roboto Condensed fica nos títulos e preços (é a voz da marca); **testar uma sans não condensada no corpo** a 16 px.
  Escala: 12 / 14 / 16 / 20 / 24 / 32.
- Componentes com todos os estados (padrão, hover, pressionado, selecionado, desabilitado, foco, erro, carregando):
  opção, dia, período, botão, campo, barra fixa, bottom sheet, linha-resumo do acordeão.
- Documentação no próprio arquivo Figma (mesmo padrão já aprovado na v1).

## 8. Motion e microinterações (sutil, com propósito)
- Bloco que fecha: a escolha "voa" para a linha-resumo (continuidade espacial), 200–250 ms, ease-out.
- Total na barra: número rola ao mudar (tabular), 180 ms.
- Toque: pressionado com escala 0,98 + cor; selecionado com check.
- Bottom sheet: entra por baixo 280 ms, sai 200 ms (saída mais rápida que a entrada).
- `prefers-reduced-motion`: tudo instantâneo, nada escondido.

## 9. Acessibilidade (WCAG 2.2 AA, verificada no QA)
Alvos ≥ 44 px; foco visível e nunca escondido pela barra fixa (2.4.11); rótulos visíveis; acordeão com `aria-expanded`;
faixa de dias como grupo de rádio com setas do teclado; erros ao lado do campo; contraste ≥ 4.5:1 em texto, ≥ 3:1 em bordas
de controle; campos a 16 px (sem zoom no iOS); `lang="pt-BR"`.

## 10. Medição (o que transforma isso em case de big tech)
GA4 com eventos do funil (sem dado pessoal): `ver_estilo`, `escolher_tamanho`, `abrir_agendamento`, `escolher_dia`,
`escolher_periodo`, `escolher_local`, `escolher_pagamento`, `abrir_resumo`, `clique_zap`, `agenda_erro`.
Comparar v1 × v2: taxa de clique no Zap por visita à tela 3, tempo até o clique, onde abandona. Agendamentos reais continuam
contados pela Mayara. Até haver dado, o case diz "em medição".

## 11. Entregáveis
1. Figma v2 (seção nova; a v1 fica intacta): fluxo, 3 telas em 390 e 1440, componentes, estados, documentação.
2. Código v2 (HTML/CSS/JS, mesmo back-end PHP), QA em Playwright (360/390/768/1440, leitor de tela, teclado, movimento
   reduzido), zip para a Hostinger.
3. Case v2 no portfólio: antes/depois medido, decisões e trade-offs.

## 12. Restrições
Nunca clicar ou disparar "Finalizar e enviar no Zap" / `enviarZap()` em teste. Não mudar a regra da agenda que a Mayara usa.
Não inventar números. Chave do Google fora do git.

## Fontes
- NN/g, Date-Input Patterns — https://www.nngroup.com/articles/date-input/
- Baymard, Date Picker / Time Booking Interface — https://baymard.com/ecommerce-design-examples/date-picker ,
  https://baymard.com/ecommerce-design-examples/time-booking-interface
- Booksy, online booking — https://biz.booksy.com/features/online-booking
- Booking App UX Patterns — https://www.appypie.com/blog/booking-app-ux-patterns
- Smashing, One Thing Per Page — https://smashingmagazine.com/2017/05/better-form-design-one-thing-per-page
- A List Apart, Testing Accordion Forms — https://alistapart.com/article/testing-accordion-forms/
