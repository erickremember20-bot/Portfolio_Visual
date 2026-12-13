# v6 · Hero da v2 + "Teatro dos cases" (plano, Dez 2026)

Pedido do Erick: manter a Hero da v2 (aprovada) e fazer da seção de cases algo fora da curva, misturando
os filmes grandes da v2 com o índice interativo da v4. Recrutador precisa entender rápido o que é cada case
e decidir onde clicar.

## O que a pesquisa diz (fontes de mercado, com ressalvas)
- Leitura rápida: 65% dos avaliadores passam menos de 4 min no primeiro acesso; 80% dos recrutadores, 3 min ou menos
  (posts e pesquisas pequenas, não verificadas na fonte original).
- 73% abrem o projeto mais parecido com a vaga; cerca de 1/3 abre simplesmente o primeiro (pesquisa da UXfolio,
  empresa que vende portfólios: tratar com cautela).
- Sinais de alerta mais citados: qualidade visual baixa (55%), navegação confusa (48%), conteúdo longo ou denso (42%).
- Resultados concretos e métricas pesam (relatos de recrutadores e gestores).

Consequência de design: os 5 cases precisam ser lidos de uma vez (título, resultado, disciplina principal), o primeiro
case precisa ser o mais forte (ThumbDrop), o detalhe aparece só no case ativo (nada denso), a navegação não pode
confundir (rolagem nativa, progresso visível, clique leva ao case) e o trabalho aparece grande.

## Storyboard (desktop ≥ 1024 × 620, sem movimento reduzido, e só se o layout medido couber na tela)
1. Entrada: logo abaixo das marcas, o filme do ThumbDrop aparece na largura total do conteúdo (a força da v2).
2. "O filme dá um passo para o lado" (rolagem de ~0,55 tela): o filme encolhe para 8 colunas à direita e o índice
   dos 5 cases entra pela esquerda, linha por linha. A seção fica presa na tela (sticky), a rolagem continua nativa.
3. Capítulos: cada case ocupa ~0,72 tela de rolagem. O índice é uma tabela fixa (número, título, resultado,
   disciplina) da mesma altura do filme: nunca cresce, então nada se move sob o ponteiro. Os fatos do case ativo
   (contagem 01 / 05, resumo, resultado com legenda, tags, "Ver o case →") ficam sob o filme e sobem junto com a troca.
   O filme faz um zoom lento. Na troca, o próximo filme sobe por uma cortina recortada (clip-path) com uma lâmina de
   luz creme na borda; o anterior recua 5% e escurece. Tudo atrelado à rolagem.
   (Revisão após o 1º QA: a linha que abria dentro do índice deixava o índice mais alto que a tela e invadia o
   Playground; por isso os fatos foram para baixo do filme.)
4. Trilho à esquerda do índice: preenche até a linha ativa e um ponto viaja entre as linhas junto com a cortina.
   Telas baixas (ex.: notebook 1366 × 657): fatos compactos (resumo + resultado; a contagem e a lista de tags saem,
   o trilho e a linha já dizem qual é o case e a disciplina); se ainda não couber, o filme cede até 18% da largura;
   além disso, ficam os capítulos da v2.
5. Ponteiro ou foco do teclado sobre uma linha: o filme daquele case entra por cima (prévia, como na v4);
   clique na linha ou no filme abre o case.
6. Saída: depois do último case a seção solta e o Playground sobe.

## Regras (TASTE + CLAUDE.md)
- Tipo "serviço": sem shader, sem contador animado, sem fundo de efeito. Os momentos da página ficam em dois:
  o teatro (pinned-chapters) e a frase final que acende; as fotos do Sobre ficam em cor (sai o picture-develops).
- Mesmas cores, textos e ordem. Nenhuma pílula. Texto ≥ 12 px. Rolagem nativa (sem scroll-jacking).
- Tablet, celular, tela baixa ou movimento reduzido: capítulos da v2 (filme grande + texto), sem prender a tela.
- Só o filme visível toca; os outros pausam.

## QA
1920×960, 1536×730, 1440×900, 1440×700, 1366×657, 1280×800/720/640, 1024×768/640, 2560×1300, 820, 390 e 360, EN e PT: overflow, texto ≥ 12 px, quadros-chave do teatro
(entrada, meio da troca, prévia por ponteiro, saída), links, foco do teclado, movimento reduzido.
