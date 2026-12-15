# Nega Nagô · A personagem (brief, dez 2026)

> **Pesquisa sintética.** As personas e reações abaixo foram simuladas a partir do que sabemos do projeto
> (os testes de usabilidade da v1 e o público descrito pelo Erick: 70–80% mulheres). Não são entrevistas reais.
> Servem para orientar o desenho e precisam ser confirmadas com a Maiara e com 5 clientes (ver PLANO-marca.md, etapa 1).

## 1. Referências do Erick e o que tiramos de cada uma
| Referência | O que levamos | O que deixamos |
|---|---|---|
| Emoji de tranças (menina) | A distribuição: risca no meio, as fileiras saem da risca, contornam a cabeça e viram tranças soltas que caem dos dois lados do rosto. Gomos grandes e bem desenhados, leitura imediata. | Rosto humano realista (nariz, boca, pele), que tiraria a personagem do mundo de marca. |
| Personagens "dots" (pelúcia) | Material único e tátil (pelúcia/feltro), silhueta simples, olhos de botão, personalidade dada por **um** acessório, cores fortes, funciona em grupo e em qualquer tamanho. | Os personagens em si (formas, cores e acessórios deles). A nossa é outra personagem, com a trança como identidade. |
| 2D aprovado (Coroinhas) | O corpo de gota, a cor terracota da marca, a trança como coroa. | As listras de "cebola" e as tranças finas que liam como franja. |

## 2. Pesquisa sintética: quem usa e o que precisa sentir
- **A cliente fiel** (mulher negra, 25–40, faz trança a cada 2–3 meses, agenda pelo celular à noite). Quer ver se tem vaga e quanto custa, sem conversa longa. A personagem não pode atrasar: aparece nos momentos de espera e de confirmação, nunca na frente da escolha.
- **A primeira vez** (nunca fez com a Maiara). Insegura com preço, tempo de sessão, sinal no PIX e cuidados. Aqui a personagem acalma: explica o sinal, comemora o agendamento, lembra dos cuidados.
- **O cliente homem** (nagô, 20–35). A personagem pode ser menina, desde que seja simpática e não infantil: pelúcia premium, cor da marca, dourado discreto. Fica aberta uma companheira/companheiro de locs para a família (o emoji do menino).
- **Riscos a evitar:** caricatura de pessoas negras (nada de lábios, nariz ou traços exagerados: o rosto é só olhos de botão); ar infantil (resolve com material, paleta contida e um detalhe dourado); personagem que fala demais (ela aparece em 6 momentos, não em toda tela).

## 3. Mercado: personagens que viraram produto
Duolingo (o personagem reage dentro do fluxo e vira a voz das notificações), Headspace (formas macias e simples que acalmam), os dots da referência (pelúcia + acessório = personalidade). O ponto em comum: **forma simples, um material, um gesto por momento**. É o que dá peso especial à personagem sem poluir a interface.

## 4. A personagem
- **Nome:** Maya (escolhido pelo Erick, dez 2026; antes, nome de trabalho "Nagô"). A primeira Coroinha.
- **Forma:** gota de pelúcia terracota (#D3602A), sentada no chão, sem pés: um "dot" da Nega Nagô.
- **Rosto:** dois olhos de botão pretos e brilhantes; boca e bochechas só quando a emoção pede.
- **Cabelo (a identidade):** risca no meio, fileiras grossas contornando a cabeça que descem como tranças soltas dos dois lados, gomos grandes no padrão do emoji. Uma miçanga e um anel dourado: o acessório-assinatura.
- **Personalidade:** calorosa, caprichosa, segura. "A trancista que acalma."
- **Momentos (estados):** oi (home), pensando (carregando a agenda), dormindo (dia sem vaga), avisando (sinal e regrinhas), comemorando (agendou), cuidando (pós-trança).

## 5. Etapas
1. Primeira versão "dot" com as tranças no padrão do emoji → aprovação do Erick.
2. Acabamento final + expressões → Figma (seção nova).
3. Página interativa com os 6 estados (código, sem software externo).
4. Validação com a Maiara e 5 clientes (troca a pesquisa sintética por real).

## 6. Direção escolhida: 2D flat (dez 2026)
Erick escolheu a variação 2 (com sorriso) e pediu o acabamento **flat**, no nível de um mascote de produto
(referência de princípio: o Duolingo, que reage dentro do fluxo e veste campanhas). Não copiamos o personagem
deles: levamos só o método (cor chapada, poucas formas, um rosto que muda e uma silhueta que nunca muda).
- **Construção:** corpo de gota de revolução; tranças, rosto, braços e pés presos à superfície e projetados em 2D.
  Por isso o turnaround (frente, 3/4, perfil, costas) é coerente. Gerador: `coroinhas/v3/nago_flat.py`
  (um `<g id>` por parte: rig, back, body, hair-cap, face, arms-under, braids, beads, headwear, arms, held).
- **Flat de verdade:** sem degradê, sem filtro, sem desfoque. No máximo 3 tons por material (feltro, sombra, braço/pé).
- **Tranças (revisão dez 2026, "parecia capacete/peruca"):** as tranças ficam **na** cabeça, não em cima dela.
  Risca no meio e 5 fileiras grossas por lado, que saem da risca e descem em diagonal até a linha do cabelo
  (as da frente contornam o rosto, as de trás vão para a nuca), com o couro cabeludo (#B24A1C) aparecendo entre elas.
  A parte deitada é recortada pelo contorno da própria cabeça, então a silhueta é a cabeça e não um volume por cima.
  Depois cada fileira cai como trança solta (as da frente pelos ombros, as de trás pelas costas, comprimentos diferentes).
  As duas mechinhas da frente ficaram (Erick: "dá um charme"). Desenho da trança: borda escura, gomos alternados com
  vinco em V e uma luz chapada por gomo.
- **Braços curtos de pelúcia:** aparecem só como mãozinhas no colo quando ela está parada (as tranças caem por cima
  do ombro) e saem pela lateral nos gestos. Alcance curto de propósito: nada de braços compridos.
- **8 estados:** neutra, oi, pensando, avisando, comemorando, cuidando, ops (erro) e dormindo.
- **Camada de campanha:** as miçangas são o espaço da campanha (trocam de cor), mais um acessório e um objeto na mão.
  Feitas: Copa do Mundo, Carnaval, Natal. Próximas possíveis: São João, Dia das Mães, Consciência Negra (a definir com a Maiara).
- Aprovada por Erick (dez 2026: "Muito bom"), com o nome **Maya**.
- Folha: `coroinhas/v3/folha-maya.jpg`.
