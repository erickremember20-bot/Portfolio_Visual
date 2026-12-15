# Nega Nagô · Protótipo com a Maya (dez 2026)

Primeiro protótipo do fluxo de agendamento com a personagem **Maya** como guia. Base: o site v1 (passos 1 e 2 mantidos),
o plano `PLANO-v2.md` (passo 3 em acordeão) e a folha da personagem (`PLANO-personagem.md`, `coroinhas/v3/folha-maya.jpg`).
Paleta, fonte (Roboto Condensed), ícones, fotos, textos e o modelo da mensagem do Zap são os da v1.

O HTML fica fora do repositório (usa fotos e código da cliente). Aqui ficam só as decisões, a pesquisa e as medições.
O rig da Maya para a web sai de `coroinhas/v3/maya_web.py` (gera `maya-data.js`: SVG base + 10 estados).

## 1. A ideia em uma frase
A Maya é "a trancista que acalma" dentro da tela: **responde a cada toque, diz o que falta e comemora no fim**, sem nunca
ficar na frente de uma escolha. O motion é o do Duolingo no princípio (todo toque tem resposta do personagem, a recompensa
cresce com o progresso), não na aparência.

## 2. Pesquisa sintética (simulação, não é teste com pessoas)
Percorri o protótipo no papel das três personas do `PLANO-personagem.md`. São hipóteses para validar com a Mayara e clientes.

| Persona | Onde travaria na v1 | O que o protótipo faz | Hipótese a validar |
|---|---|---|---|
| **A cliente fiel** (agenda à noite, quer vaga e preço rápido) | O dia só aparece no meio de uma página de 2,3 telas | Passo 3 abre em **Quando**, com os 14 dias e as bolinhas manhã/tarde; avança sozinho ao responder | Ela chega à revisão sem rolar a página procurando o próximo campo |
| **A primeira vez** (insegura com sinal e regras) | Sinal e regras ficam em textos soltos | A Maya explica cada passo numa linha; o sinal tem valor e "nada é cobrado aqui"; as regrinhas vêm **depois** do envio, com a Maya "cuidando" | A explicação no momento certo reduz perguntas no Zap |
| **O cliente homem** (nagô) | Nenhuma trava específica | A Maya fala com todo mundo de "você", sem marcar gênero | A personagem não afasta quem não é o público principal |

Riscos que a simulação levantou (e o que foi feito):
- **Personagem que fala demais** → as falas trocam só quando o passo muda; balões de reação somem sozinhos; tudo o que ela diz
  também está na interface (o personagem é reforço, não a única fonte).
- **A Maya repetindo a interface** → no passo do sinal ela dizia o mesmo que a caixa de aviso. Trocado por uma pergunta
  ("PIX ou cartão?").
- **Ela some quando a página rola** → no passo 3 ela fica presa logo abaixo da barra de progresso.

## 3. Decisões
**Personagem**
1. Quatro lugares, um papel em cada: Home (boas-vindas), rodapé do produto (reage à escolha: "Anotei: Meio das costas!"),
   passo 3 (diz a próxima decisão), revisão e pós-envio (comemora; depois "cuidando" com as regrinhas).
2. Viva sem distrair: respira (escala sutil), pisca em intervalos aleatórios de 2,4 a 5,6 s, olha na direção do ponteiro,
   as mechinhas da frente balançam como pêndulo de mola e ganham impulso quando ela pula.
3. Resposta a cada toque: pulo com antecipação, esticada e aterrissagem (620 ms) + troca de expressão + vibração curta
   (8 ms, onde o aparelho permite). Tocar na Maya também faz ela reagir.
4. A recompensa escala: escolha = pulinho; passo completo = check desenhado + barra de progresso com brilho; tudo pronto =
   botão verde pulsa uma vez; mensagem pronta = comemoração + confete nas cores da marca, **uma vez só**.

**Fluxo e UI**
5. Produto: antes de escolher o tamanho o rodapé mostra **"a partir de R$ 300,00"** (a v1 mostrava "—"; a primeira versão
   deste protótipo mostrava "R$ 0,00"). Total rola até o valor novo ao escolher.
6. Botão desabilitado continua tocável: em vez de nada acontecer, a Maya avisa o que falta e o campo certo abre.
7. Passo 3 em acordeão progressivo (Quando → Onde → Sinal → Nome), com avanço automático, resumo editável ("Alterar") e um
   botão que diz o que falta ("Falta o seu nome" → "Revisar e enviar no Zap").
8. Revisão em folha: a mensagem aparece como prévia de conversa, **idêntica ao modelo do `enviarZap()` da v1**; valores
   separados (sinal agora, resto no dia, total). "Ajustar algo" fecha a folha sem perder nada.
9. Transições: troca de tela com View Transitions (a foto do estilo "voa" da grade para o produto); folhas abrem em 320 ms e
   fecham em 220 ms (sair é mais rápido que entrar); acordeão com `grid-template-rows` 0fr → 1fr.
10. Agenda: no domínio real o protótipo usa o `agenda.php`; fora dele usa uma agenda de exemplo, **marcada na tela**
    ("Protótipo: agenda de exemplo").

**Acessibilidade**
11. Alvos ≥ 44 px, grupos de opção com setas do teclado, folhas com foco preso, Esc e foco de volta, falas da Maya em
    `aria-live`, a Maya em si `aria-hidden`. Com movimento reduzido: sem pulo, sem respiração, sem confete; tudo aparece.

## 4. Medições reais (Playwright, 390 × 844, 15/12/2026)
| | v1 (`PLANO-v2.md` §2) | Protótipo |
|---|---|---|
| Altura do passo 3 | 1.947 px (2,3 telas) | 844–1.192 px (1,0–1,4 telas); o pico é o endereço a domicílio |
| Alvos < 44 px | 35 | 0 (os campos de texto contam pela caixa inteira, que é o `label`) |
| Toques até a revisão | não medido | 11 toques + 3 campos digitados (estilo, tamanho, dia, período, local, endereço, PIX, nome) |
| Erros no console | não medido | 0 (360, 390, 768, 1440 e movimento reduzido) |
| Peso | não medido | rig da Maya 126 KB; arquivo único com tudo embutido 1,8 MB |

Meta do `PLANO-v2.md` (≤ 1,2 telas): cumprida em todos os passos menos no endereço a domicílio (1,4). Próximo ajuste:
número e complemento na mesma linha da sugestão.

## 5. Limites conhecidos
- Nenhum teste com pessoas ainda; a seção 2 é simulação.
- iPhone: `navigator.vibrate` não existe no Safari (a vibração some sem erro); View Transitions só no Safari 18+ (antes disso a
  troca é direta).
- O botão "Enviar no Zap" nunca foi acionado no QA; o pós-envio foi testado chamando o estado direto.

## 6. Próximos passos
1. Teste com a Mayara e 5 clientes (as três personas), medindo tempo até a revisão e perguntas no Zap.
2. GA4 (eventos já no `dataLayer`: `escolher_tamanho`, `agendamento_completo` com segundos).
3. Página da Maya no Figma (componentes + variáveis), a partir de `coroinhas/v3/svg-figma/`.

## 7. Home v2 (15/12/2026): premium, terrosa, com cara de produto
Pedido do Erick: a Home "sem personalidade" e parecida com um projeto anterior; quer cards translúcidos, tons terrosos, fluidez,
nível 2027-2028, sem exagero. Referências enviadas (só princípios, nada copiado): apps de hotel, saúde, skin-scan, loja e closet com IA.
Skills: design-taste-frontend e ui-ux-pro-max (só as regras dos SKILL.md; os scripts e a base de busca não estão sincronizados) e
frontend-design no lugar de "beautiful design", que não existe na lista.

Decisões:
1. **Hero editorial com a Mayara.** A foto dela (recortada do banner da v1, sem o texto embutido) ocupa a tela; o título vivo
   "Sua coroa, trançada à mão." fica abaixo do queixo, sobre a camisa escura. O banner com texto queimado na imagem saiu.
   A foto original tem 409 × 511 px úteis: foi ampliada 2× (Lanczos + nitidez leve). **Pedir à Mayara a foto em alta.**
2. **Barra transparente que vira vidro** cacau (blur 18 px) quando a página rola.
3. **Doca de vidro** sobreposta ao fim da foto: Maya + fala, próxima vaga, "Escolher minha trança" (rola até o catálogo e põe o
   foco no primeiro estilo) e "Como agendar". "Regrinhas" foi para a barra.
4. **Próxima vaga** lida da agenda (`agenda.php`; fora do domínio, agenda de exemplo marcada "(exemplo)"), sempre com
   "Confira a disponibilidade: a vaga só fica garantida com o sinal." (Erick: a vaga não é certeza; outra pessoa pode agendar antes).
5. **Sem faixa de números.** Uma versão tinha "+13 anos / 12 estilos / 30%": Erick vetou ("cara de IA, de case… ninguém se
   importa"). Também saíram os rótulos em caixa-alta espaçada. Regra: na Home do produto, nada de métricas nem kicker de landing page.
6. **Catálogo** em 2 colunas (3 a partir de 600 px, 4 a partir de 960 px), fotos 4:5 das cabeças-manequim, rótulo de vidro creme
   com nome, "a partir de R$" e tempo. Remoção é serviço, não estilo: card largo no fim, com descrição.
7. **Galeria em cilindro 3D** (versão vanilla do `CircularCarousel` que o Erick mandou; mesmos parâmetros: card 220 px, 1:1, gap 25,
   tilt −5°, perspectiva 2500, drift para a esquerda a 14 px/s, momentum 0,6, snap, pausa no hover, foco no clique, arrastar,
   parallax 0,3, depthFade 0,55, innerShade 0,6, raio 12, intro "rise"). Adaptações: o fade vai para a cor da faixa (não preto);
   `interval` = segundos até o giro voltar depois de mexer; `stretch` = a foto da frente cresce de leve; as 6 fotos viram 12 faces
   para o cilindro curvar de verdade. Botões anterior/próxima/pausar (WCAG 2.2.2), setas do teclado, contador "n de 6" falado;
   com movimento reduzido começa parado. Só anima quando está na tela.
8. **Entrada uma vez** ao carregar (foto 1,07 → 1, texto sobe, doca); nada de fade em scroll.

QA (Playwright): 0 erros no console em 360, 390, 768 e 1440 e com movimento reduzido; sem rolagem lateral; nenhum texto < 12 px;
0 alvos < 44 px; carrossel testado em clique, teclado, arrastar, pausa e movimento reduzido; arquivo único abre por file:// (0
imagens quebradas). Altura da Home a 390 px: 3.175 px.

## 8. Hero v3 e tipografia (15/12/2026)
O Erick gostou da Home v2 mas "odiou" o hero. Era grande demais: no Android de 360 px, e até no S24 Ultra dele, era preciso
rolar até o botão. Pediu um hero moderno e chapado, que misture beleza com app de entrega, comunique no primeiro segundo, dê
acesso rápido às tranças e mostre a data disponível.

Decisões:
1. **Três heróis compactos (A, B, C) para escolher.** Venceu o B: perfil da Mayara, título, atalhos redondos para as tranças,
   cartão da próxima vaga com a Maya e o botão. Pedido seguinte: versão escura, com a primeira dobra em marrom (espresso) e o
   catálogo no creme.
2. **"Cinema contido".** A 1ª versão escura (várias luzes, degradê no título e no botão, brilho automático no cartão) ficou com
   "cara de IA". Ficou assim:
   - uma luz quente só, no alto à direita, com vinheta leve e grão a 5%;
   - título em creme chapado;
   - botão chapado #C05726 (branco 4,5:1, AA), hover #B04E22, apertado #96441E; a única luz é uma borda de 1 px branca a 10%.
3. **Micro-interações do botão.** Com o mouse em cima, sobe 1 px e a seta cai e volta. Apertado, encolhe para 0,97. Pelo
   teclado, anel pêssego. Com movimento reduzido, a seta fica parada.
4. **Cartão da vaga em vidro** (blur 24 px, borda de 1 px), com três luzes:
   - **luz fixa atrás da Maya**, saindo do canto de cima à esquerda, e contorno de luz nela (pedido do Erick: ela "sumia"
     no marrom);
   - **holofote**, na estrutura do SpotlightCard que o Erick mandou (tamanho 240, intensidade 0,15→0,10, proximidade 80,
     suavização 0,3), só com mouse;
   - **reflexo da borda**, na estrutura do SpecularButton (espessura 1,2, núcleo de 10°, transição de 34°, intensidade parada
     0,35, proximidade 250).
   No desktop o reflexo mira o mouse. No toque, dá uma volta pela borda (1,8 s) quando o cartão aparece, no máximo a cada 8 s,
   e segue o dedo. Cada volta dura menos de 5 s (WCAG 2.2.2), e com movimento reduzido fica parado.
5. **Atalhos só com nomes de uma linha** (até 10 caracteres; "Nagô Desenhada" saiu dos atalhos, continua no catálogo).
6. **Tipografia (8 versões testadas).** A Roboto Condensed parecia "antiga, pesada". Rodada 1: Roboto Condensed, Sofia Sans,
   Instrument Serif + Sans, Bricolage + Figtree. O Erick gostou da Sofia Sans e da delicadeza da Instrument Serif, mas achou
   a serifa editorial "batida de IA". Rodada 2: Jost, Sofia Sans Light, Sofia Sans Semi Condensed Light e um experimento a
   partir da referência dele ("Love More": serifa fina e redonda, botão em caixa alta condensada). **Escolhida: versão 8.**
   - Aleo Light nas frases grandes: hero 34/40 → 56/64, seções 30/36 → 44/52, folhas 26/32, tracking −1%.
   - Sofia Sans (a do portfólio do Erick) no texto: Regular 14/20 e 16/24, SemiBold 16/20 e 18/24.
   - Sofia Sans Condensed Bold em caixa alta espaçada nos botões (17/24, +8%) e nos rótulos (13/16 e 14/20, +10%).
   - Todas são Google Fonts, então existem no Figma. Entrelinhas em múltiplos de 4; nada abaixo de 12 px.
7. **Remoção** virou card largo com a foto fundida ao fundo (antes parecia "uma foto quadrada largada no meio").
8. O nome da dona é **Mayara**, com Y.

QA (Playwright):
- botão na primeira tela em 360 × 640 (termina a ~500 px) e em 1440 × 900;
- 0 erros em 360, 768 e 1440 e com movimento reduzido;
- sem rolagem lateral, nenhum texto < 12 px, 0 alvos < 44 px;
- fluxo completo até a mensagem do Zap (sem clicar em enviar);
- arquivo único com 0 imagens quebradas.

Ainda falta: a foto da Mayara em alta.

## 9. Deslizar para enviar no Zap (15/12/2026)
O botão final "Enviar no Zap" virou um controle de deslizar, a partir da estrutura do SlideCommit que o Erick mandou.

- **Medidas e cores.** 56 px de altura, raio 28, ocupa a largura da folha. Trilho #247803 (branco 5,6:1), rastro #2D9404 atrás
  da bolinha, bolinha branca com o ícone do Zap. O texto "Deslize para enviar no Zap" vai em Sofia Sans Condensed Bold 15/20,
  caixa alta, +8%. Um brilho passa pelo texto 2 vezes quando a revisão abre, e o texto some conforme a bolinha anda.
- **Física.** Só a bolinha arrasta. Solta antes de 90% do trilho, volta com uma mola de quique 0,38 (passa no máximo 3 px do
  começo). Chega ao fim: o trilho afunda 0,026 e o celular vibra 12 ms (8 ms ao cruzar os 90%).
- **Estados.** "Abrindo o Zap…" (giro na bolinha), depois `enviarZap()`, depois "Zap aberto ✓" por 1,5 s (holdMs), e só então
  a tela de depois. Sem internet, fica vermelho #A92D34 ("Sem internet. Tente de novo") e a bolinha volta. Não dá para detectar
  pop-up bloqueado, porque `window.open` com `noopener` sempre devolve `null`.
- **Acessibilidade.** O controle é um `<button>` chamado "Enviar no Zap". Teclado e leitor de tela (Enter, Espaço, toque duplo do
  TalkBack/VoiceOver) enviam direto. Com o dedo ou o mouse, um toque mostra "Toque de novo para enviar" por 3 s e o segundo toque
  envia: é a alternativa sem gesto de arrasto exigida pela WCAG 2.5.1, e ainda evita envio sem querer. O estado é anunciado numa
  região viva. A dica fixa embaixo diz: "Arraste até o fim ou toque duas vezes. Você confere tudo no Zap antes de enviar."
  Com movimento reduzido, a bolinha não quica e o texto não brilha.
- **Testes.** `enviarZap` é sempre trocado por uma função vazia antes de qualquer gesto (`qa/desliza.js`, `qa/vid-desliza.js`),
  então o WhatsApp nunca é aberto. Caminhos testados: arrasto parcial e volta, um toque e a mensagem expirando, arrasto completo,
  dois toques, Enter e sem internet. Todos sem erros, e o texto cabe em 328 px (360 de tela).
- Os títulos das folhas e da revisão ("Tudo pronto, Luana!", "Seu Zap abriu…") passaram para Aleo Light, como os outros títulos.
