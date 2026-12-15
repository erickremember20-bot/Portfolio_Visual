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
