# Cases · camada de fluidez (plano, Dez 2026)

Pedido do Erick: a v6 virou a Home oficial; levar para dentro dos cases a mesma fluidez (o "pulozinho" do texto quando o
case muda no teatro, as coisas surgindo com calma), com escolhas coerentes com cada parte. Skill TASTE (tasteskill 2.5).

## Auditoria (antes)
- Páginas de case = render do Figma (desktop com zoom em 1024–1399 px, mobile próprio). Movimento existente: barra de
  leitura de 2 px, item do menu muda de cor de uma vez, lightbox abre com um fade simples, vídeos tocam quando visíveis.
- Nada entra: a página aparece pronta. Hover dos botões e dos cards = só opacidade (TASTE pede passo/pressão e elevação).
- Trocar de página é um corte seco (Home → case, case → outro case).
- Acessibilidade: nenhum título é heading (h1/h2) para leitor de tela; tudo é parágrafo.

## Regras (TASTE + o que o Erick aprovou na v6)
- Mesmo vocabulário da Home: subir 10–16 px com opacidade, curva `cubic-bezier(.22,1,.36,1)`, cortina (clip-path) com a
  lâmina de luz creme, linha que desliza (o ponto do trilho do teatro).
- Rolagem nativa, nada preso, nada de parallax. Sem fade em card, linha ou bloco (TASTE: nunca). O "pulozinho" fica onde
  há mudança de estado ou abertura de capítulo; cards, números e mídias ficam quietos e respondem ao ponteiro.
- Movimento reduzido: tudo parado e visível. Sem JS: tudo visível (trava de 2,5 s como na Home).

## O que cada parte ganha
| Parte | Movimento | Por quê |
|---|---|---|
| Troca de página (Home → case, case → case, EN/PT) | View Transitions entre documentos: a página nova sobe 10 px; o filme clicado no teatro (ou o card de "Outros projetos") vira a capa do case | É o salto mais forte de fluidez: o case "abre" a partir do filme que a pessoa clicou. Navegadores sem suporte só navegam. |
| Capa do case (uma vez, ao carregar) | Rótulo e título sobem linha a linha; a mídia de capa abre pela cortina com a lâmina de luz; resumo, aviso e ficha sobem em seguida | TASTE: toda página entra uma vez. É a mesma assinatura do teatro, então Home e case parecem um só produto. |
| Abertura de capítulo (cabeçalho: número, título, linha fina) | O "pulozinho": sobe 10 px em cascata de 80 ms, uma vez, quando o capítulo chega | É a virada de página. Só o cabeçalho anda; o conteúdo do capítulo fica parado para ler. |
| Menu do case (desktop e faixa do celular) | Uma linha de tinta desliza até o capítulo atual (no lugar do salto de cor) | Mostra onde a pessoa está, como o ponto do trilho no teatro. |
| Imagens ampliáveis | Hover: zoom 1,025 dentro do quadro. Clique (desktop): a imagem sai do lugar e cresce até a lightbox; ao fechar, volta para o mesmo lugar | Princípio do motion AAA: o elemento sai do lugar exato da UI. |
| Cards de "Outros projetos" | Hover: sobem 2 px com sombra, o filme dá zoom 1,03 | TASTE: card com link responde ao ponteiro. |
| Botões do contato | Passo no hover, pressão no clique (o mesmo da Home) | Um sistema só. |
| Frase final ("I design, I prototype with AI…") | Acende palavra por palavra, como na Home | Momento já aprovado; fecha cada case com a mesma voz da Home. |
| Títulos (acessibilidade) | Título da capa = heading nível 1; títulos dos capítulos = nível 2 | Leitor de tela navega pelos capítulos. |

Momentos da página (TASTE: dois numa página longa): a capa (cortina ou a transição vinda da Home) e a frase final.

## QA
1440×900, 1280×800, 1024×768, 390 e 360, EN e PT, nos 5 cases: overflow, texto ≥ 12 px, nada escondido depois da entrada
e ao rolar até o fim, menu e faixa (linha no item certo), lightbox (abre do lugar, fecha de volta, foco e Esc), movimento
reduzido (nada escondido), transição Home → case e case → case (sem nome duplicado, sem erro no console), voltar do navegador.

## Feito (dez 2026)
Tudo da tabela acima está no ar, em `case.css` + `case.js` e nas partes comuns do `build.py` (HEAD_JS, BASE_CSS, SITE_JS).
Ajustes que saíram do QA:
- A cortina recortava a capa e o carregamento preguiçoso da imagem só começava quando ela abria (tela vazia de até 1 s no
  celular). A imagem de capa visível passa a ser buscada na hora (`loading=eager`, prioridade alta) e a cortina tem relógio
  próprio: abre 240 ms depois das palavras ou quando a imagem decodifica (no máximo 900 ms). O texto não espera a imagem.
- O texto embaixo da capa (resumo, aviso, ficha) segue o relógio da capa, para nunca aparecer antes dela.
- Em alguns cases a linha de links do menu desktop recorta o conteúdo (`overflow: clip`); a linha de tinta mora na barra do
  topo e é posicionada pela caixa real do link (com o zoom de 1024–1399).
- O contorno de foco dos cases na Home aparecia também no clique do mouse e piscava na transição; agora só com teclado.

Resultado do QA: 5 cases × EN/PT × 1440/1280/1024/390/360 + movimento reduzido: sem overflow, nada escondido depois de rolar
até o fim, linha do menu no item certo e visível, 0 erro no console, lightbox abre do lugar e volta (Esc, foco devolvido),
transição Home → case e case → case com o filme virando a capa, voltar do navegador limpo. Home v6 sem regressão
(22 combinações, teatro, links, movimento reduzido). Antigo e fora desta camada: entre 1024 e 1399 px o layout desktop com
zoom deixa alguns rótulos de 12 px abaixo de 12 px.
