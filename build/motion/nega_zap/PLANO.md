# Nega Nagô · "O pedido viaja" (substitui `04-whatsapp`, slot "[mockup] a mensagem que sai do site")

Hoje: dois celulares parados lado a lado, uma seta e o chat se enchendo. Funciona, mas não mostra a transformação.
Ideia (Erick, dez 2026): mostrar a informação saindo de um celular e chegando no outro.

## A transformação (princípio 11)
Cada escolha que a cliente fez vira **uma linha exata da mensagem**. Primeiro é componente na tela (foto da trança,
tamanho e preço, endereço, dia, sinal via pagamento). Depois vira texto no chat. Quem assiste entende sem ler:
"o site escreveu a mensagem, ela só apertou enviar".

## Dados reais (do código de neganago.com, `enviarZap()`)
Mensagem: "Oi, Nega Nagô! Vim pelo site e quero agendar 💛" → `*Estilo* — opção` → duração → *Meus dados*
(nome, local/endereço, dia, período) → *Valores* (total estimado, sinal agora 30% via PIX ou Cartão de Crédito,
no dia da beleza) → "Já vou mandar a foto do meu cabelo solto!".
Exemplo: Box Braids — Meio das costas, R$ 380,00 → sinal R$ 114,00 via PIX, no dia R$ 266,00.
Nome e endereço: persona de demonstração (a confirmar com o Erick), nunca dados de cliente real.
Nunca clicar em "Finalizar e enviar no Zap" no site real: o toque é animado por nós sobre a captura.

## Storyboard (10 s, loop, 1920×1080)
1. **0,0–1,2 · O site.** Celular da esquerda (captura real, Playwright DPR 3), câmera fechada na foto da Box Braids.
2. **1,2–4,0 · As escolhas sobem.** Cada escolha sai do lugar exato na tela, com sombra que cresce:
   foto da trança + nome → tamanho e preço → dia e período → endereço (a domicílio) → sinal 30% via PIX.
   A câmera acompanha cada uma, e elas se empilham sobre o botão.
3. **4,0–4,8 · Um toque.** O dedo toca "Finalizar e enviar no Zap". O botão afunda e a pilha se compacta.
4. **4,8–7,2 · A viagem.** As peças voam em arco até o outro celular. No caminho, cada uma **se dobra na linha de
   texto correspondente** (a foto vira `*Box Braids* — Meio das costas`, o chip de pagamento vira
   `Sinal agora (30%): R$ 114,00 via PIX`). O rastro é a mesma linha tracejada terracota.
5. **7,2–9,0 · Chega no chat.** Celular da direita com interface genérica de mensagens (sem logo de terceiros).
   O balão se monta linha a linha, na ordem real do template, e fecha com "Já vou mandar a foto do meu cabelo
   solto!" e os dois tiques de entregue.
6. **9,0–10,0 · Loop.** O balão some de baixo para cima, as linhas voltam a ser peças e reentram no site.
   O último quadro é igual ao primeiro.

## Linguagem própria (princípio 9)
- **Capa:** celular frontal com componentes subindo.
- **Doc:** linha da trança ligando famílias.
- **Este vídeo:** escolhas que viram texto em voo, componente → linha da mensagem.

## Captura e QA
- `cap.js`: Playwright 360×780 DPR 3, fluxo real até o resumo, com recortes de cada componente na posição exata e sem
  clicar no Zap.
- QA: contact sheet, quadros em resolução cheia de 2, 4,5, 6, 8,5 s, diff entre o primeiro e o último quadro, e
  checagem de bordas.
- PT e EN: a mensagem fica em PT (o produto é brasileiro). O vídeo não tem nenhuma legenda nossa.
