# v7 · teatro dos cases com miniaturas e rolagem guiada + "Sala de projeção" no Playground (plano, Dez 2026)

Pedido do Erick (Dez 2026): nova versão de teste, com a skill TASTE. Mantém a Hero e as páginas de case. Três upgrades:
(a) miniaturas no índice do teatro, para sugerir que cada case tem um filme (ele aceita discordância);
(b) ao passar o mouse pelas linhas, o ponto do trilho anda "como se fosse uma rolagem automática", e a página acompanha:
quem parar no último case e rolar para baixo sai direto no Playground;
(c) Playground como "a cereja": experiência de cinema, "a minha Netflix", premium AAA, mantendo as cores.
`index.html` continua sendo a v6 até a aprovação. A v7 sai em `v7.html` / `pt/v7.html`, noindex e fora do sitemap.

## Referências de mercado (verificadas, Dez 2026)
- Netflix, "The Power of a Picture" (about.netflix.com, 2016): na pesquisa do início de 2014, a arte de capa foi o maior
  fator na decisão de assistir e ocupou mais de 82% da atenção de quem navega. Consequência: as capas da sala e as
  miniaturas do índice são escolhidas a dedo (rosto expressivo, peça pronta), não o primeiro frame do vídeo.
  (O número de "1,8 s por título" que circula na imprensa não aparece no post original: não usamos.)
- Netflix, lista de episódios: miniatura 16:9 por episódio, número, título, e uma barra de progresso sob a miniatura.
  Listas mostram imagens paradas; o movimento fica só no item em foco (billboard / prévia). O mesmo vale para Apple TV.
- YouTube, modo ambiente (out/2022; help center "Watch YouTube in ambient mode"): no tema escuro, "cores suaves do
  vídeo" são projetadas no fundo da tela, inspirado na luz que a tela lança numa sala escura (bias lighting).
- WCAG 2.2.2 (Pausar, parar, ocultar): movimento que começa sozinho, dura mais de 5 s e divide a tela com outro
  conteúdo precisa de um jeito de pausar. Diretrizes do W3C/Section 508 sobre carrosséis: nada de troca automática,
  ou então controle de pausa. NN/g (2013, citado em segunda mão): gente perde conteúdo em carrossel que gira sozinho.

## Decisões
### (a) Miniaturas: sim, mas paradas (discordância parcial, explicada ao Erick)
- Cinco vídeos pequenos rodando ao lado do filme grande competem com ele pelo olhar (o olho vai para o que se mexe),
  duplicam o palco e custam CPU e banda (cada capa tem 1 a 2,2 MB). Netflix e Apple TV não animam listas.
- Fica: miniatura parada (frame de capa aprovado de cada case, versão de 256 × 144) no lugar do número da linha (a
  contagem continua nos fatos, "02 / 05"), e uma barra de progresso sob a miniatura do case em cena, andando com o filme
  que está tocando. É ela que diz "isto é um filme e está passando". Linhas fora de cena ficam com a miniatura apagada
  (opacidade .5); em cena ou sob o ponteiro, acesa. Hover: a imagem cresce 1,04 dentro da moldura (camada de hover da TASTE).
- O índice continua da altura do filme (aprovado na v6): título 18 px (17 abaixo de 1400) e respiro das linhas 10 px.
  Número + miniatura juntos deixavam o índice com 477 px contra 431 do filme (1440): por isso a miniatura substitui o número.

### (b) Rolagem guiada pelo ponteiro
- A prévia continua instantânea (aprovada). Depois, a página rola sozinha até o capítulo daquela linha com uma mola
  criticamente amortecida (sem tranco, pode mudar de alvo no meio do caminho); como o teatro está preso na tela, nada se
  move sob o ponteiro: só o ponto do trilho e o destaque das linhas andam, como numa rolagem.
- Alvo de cada linha: o fim do trecho de descanso do capítulo (uma rolagem para baixo já começa a cortina do seguinte);
  no último, o fim do teatro: a próxima rolagem sai direto para o Playground.
- Quem manda é a pessoa: roda do mouse, toque ou tecla de rolagem cancelam a mola na hora e soltam a prévia (a rolagem
  volta a comandar o palco). Entrada de linha causada pela própria rolagem (o conteúdo passando sob o ponteiro parado)
  é ignorada: só conta ponteiro que se mexeu de verdade.
- Só age com o teatro engatado (depois do começo da entrada e antes do fim); fora disso, só a prévia.
- Teclado: focar uma linha (Tab) leva ao capítulo dela, então o índice nunca recebe foco invisível.

### (c) Playground: "Sala de projeção"
- A sala escurece: seção inteira em #202020 de ponta a ponta (a cor atual), sem o cartão arredondado.
- Cabeçalho igual ao atual (Playground / Lab & Experiments / texto de apoio).
- Tela: o filme em 5:4, o formato nativo das peças (1000 × 800; cortar para 16:9 ou 2,39:1 cortaria cabeça e pés),
  à esquerda, com luz ambiente: um canvas de 40 × 32 px desenhado do próprio filme a ~12 quadros/s, suavizado no tempo,
  ampliado e desfocado atrás da tela (modo ambiente do YouTube). Ela vem só das cores da peça, fica contida em volta da
  tela e nunca alcança a coluna de texto (TASTE: nada decorativo atrás de texto). É o único efeito, e é derivado do
  conteúdo; com movimento reduzido fica parada (cor da capa).
- Créditos à direita, como cartela de filme: "02 / 05 · ANIMAÇÃO 3D", título grande, descrição, "FEITO COM" + ferramentas
  (tudo tirado do texto atual, nada inventado) e, no pé, o controle Pausar/Reproduzir (WCAG 2.2.2, botão de verdade).
- Rolo: as 5 capas sob a tela (tablist com setas, Home/End). Escolha por clique, teclado ou ponteiro parado ~220 ms
  sobre a capa (intenção, como a prévia da Netflix). Primeira versão sem troca automática (TASTE: sem abas temporizadas);
  depois da aprovação o Erick pediu a esteira (ver "Depois da aprovação").
  Capa ativa: acesa, contorno creme fino e barra de progresso do loop; as outras, apagadas.
- Troca = corte de cinema: a peça atual apaga para o preto (0,2 s), a nova acende do preto com um leve push-in
  (escala 1,045 → 1 em 1,2 s) e começa do início; a cartela troca com o "pulozinho" (linhas sobem 12 px, 70 ms entre
  elas). Linguagem diferente da cortina do teatro (princípio 9: cada peça com sua ideia).
- Só a peça em tela toca, e só com a sala visível. A sala monta em telas ≥ 1024 px quando a tela + rolo + respiro cabem
  na altura (a tela encolhe até 480 px de largura antes de desistir); senão, e sem JS: sessões empilhadas (filme 5:4 +
  cartela), também na sala escura.
- Momentos TASTE: continuam dois (teatro + frase final). A sala não é momento de rolagem: é um componente que responde a
  clique/ponteiro/teclado; não há "luzes apagando" atreladas à rolagem.

## QA
Playwright, EN e PT, 1440×900, 1366×657, 1280×800, 1024×768, 820×1180, 390×844, 360×740 + movimento reduzido:
sem overflow horizontal, texto ≥ 12 px, índice da altura do filme, miniaturas carregadas e não esmagadas, barra de
progresso andando, hover numa linha rola até o capítulo e o ponto chega na linha, roda cancela, último case + roda sai
no Playground, entrada causada por rolagem não dispara, foco por Tab leva ao capítulo; sala monta ≥ 1024, troca por
clique/teclado/hover, só um vídeo tocando, pausa funciona e persiste, luz ambiente não passa por trás do texto (amostra
de pixels), contraste dos créditos ≥ 4,5:1, fallback empilhado em 820/390/360; 0 erros no console; v6 intacta.

## Feito (Dez 2026)
- QA (Playwright): v7 EN + PT em 1920×1080, 1440×900, 1366×657, 1280×800, 1024×768, 820×1180, 390×844, 360×780:
  0 overflow horizontal, 0 texto < 12 px, teatro sem transbordo, 0 erros no console; foco por Tab leva ao capítulo;
  links dos cinco cases 200; seletor EN/PT fica na v7; movimento reduzido: teatro não monta, nada escondido, sala pausada.
  v6 oficial (index.html / pt/index.html) passou na mesma bateria como regressão.
- Rolagem guiada (1440 PT): hover na linha 3 leva o ponto até ela; linha 5 + uma rolagem = Playground na tela; ponteiro
  parado durante rolagem não dispara; roda do mouse cancela a mola e solta a prévia.
- Sala: só a peça em tela toca; pausa persiste entre trocas; luz ambiente medida ≤ 2/255 do #202020 atrás dos créditos e
  ≤ 1/255 atrás do cabeçalho (1920/1440/1366/1024, as 5 peças); créditos #a39383 sobre #202020 = 5,5:1.
- Nav escura sobre a sala: o ícone do "voltar ao topo" vem do Figma com cor inline, então a regra escura usa !important;
  a faixa da barra de rolagem e o gutter também escurecem (scrollbar-color + fundo do html; o body pinta o creme).

## Depois da aprovação (Dez 2026): v7 vira a Home oficial + esteira no Playground
- Erick: "Incrível, sensacional… vamos fechar ele como novo padrão." `index.html` / `pt/index.html` = v7; páginas de teste
  `v7.html` removidas; `v6.js` removido (o `v7.js` é o fork dele).
- Pedido: "quando acaba o vídeo da Lu, já vai para o próximo… como uma esteira de vídeos, como é na Netflix".
  Feito: quando a peça termina o seu tempo, entra a próxima (5 → 1 volta ao começo), com o mesmo corte para o preto.
  Os filmes têm só 6-7 s; trocar a cada passada mudaria a cartela antes de dar para ler (~30-40 palavras). Então cada peça
  roda passadas inteiras até completar 10 s na tela (2 passadas, ~12-14,5 s; `SHOW` no `v7.js`), e a linha sob a capa enche
  ao longo desse tempo todo, mostrando quando vem a próxima.
- Continua: hover/clique/teclado escolhem uma peça e a esteira segue dali; Pausar para tudo (WCAG 2.2.2); movimento reduzido
  começa pausado; foco de teclado dentro do rolo segura a peça (padrão de carrossel da WAI); fora da tela, pausa.
- QA da esteira com os vídeos a 8× (o servidor local não aceita "range", então pular para o fim volta para 0 s): sequência
  1→2→3→4→5→1 a cada 2 passadas, pausa segura, clique segue, teclado segura, fora da tela pausa, 0 erros.
