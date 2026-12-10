# Seção Sistema · "A documentação" (Nega Nagô, ThumbDrop, CT em Campo)

Referência: portfólio de um especialista em design system (cases Santander "Navegação" e "Design Collab").
Objetivo: a seção de sistema passa a mostrar **como o sistema foi pensado** (regras, anatomia, certo e errado),
não só que ele existe e funciona, **sem deixar o case gigante**.

## 1. O que aprender da referência (e o que não copiar)

| Na referência | Aqui |
|---|---|
| Documento longo de navegação (intro, anatomia numerada, Correto/Incorreto, tipos) | Vira **páginas de documentação no Figma** que o visitante vê em **um vídeo de 12–14 s** e não em um scroll gigante |
| Manifesto e mapa mental (semântica do sistema) | Uma página de **mapa**: como os componentes se agrupam pelo que a pessoa faz |
| Capítulos numerados com capa, a documentação com identidade própria | Cada documentação tem a **pele do próprio produto** (princípio 9: mesma qualidade, outra linguagem) |
| Wireframe cinza anotado | Já temos no Nega Nagô (06-wireframe); não repetir |

Não copiar: o tamanho. O case dele só tem sistema; o nosso tem pesquisa, IA, construção e resultado.

## 2. Matéria-prima real (auditoria de dez/2026, somente leitura)

Os três arquivos já têm documentação escrita nas **descrições dos componentes**. Ela nunca apareceu no site. É isso que vamos mostrar,
sem inventar regra nenhuma.

**Nega Nagô** (Nega_Nago_Final, página 05 · Componentes):
- 4 famílias: 01 Ações (o que leva a pessoa adiante), 02 Seleção (o que a pessoa escolhe), 03 Entrada (o que a pessoa digita), 04 Estrutura (repetição sem interação).
- Modelo de estados escrito: Default em repouso; Hover só em quem tem mouse, nunca o único jeito de entender a tela; Pressed = "apertado e escolhido são a mesma coisa" no vocabulário da Maiara, a borda passa de 1 px cinza para 2 px terracota; Disabled = existe mas não pode agora; a borda é desenhada por dentro, nada dança na tela.
- Regras por componente: botão Terracota para avançar e Zap **só** no botão que abre o WhatsApp; célula do calendário 43×38, não é quadrada; checkbox adicional R$80 nas nagô, R$120 nas box braids, quem não tem a opção não mostra a linha; campo com rótulo sempre visível; resumo Normal/Destaque/Total.
- Não há variáveis locais no arquivo: a página de tokens no vídeo mostra os estilos de texto reais (Roboto Condensed) e as cores usadas, ligadas às custom properties do código (`--terracota`), sem dizer que são variáveis do Figma.

**ThumbDrop** (Thumbdrop_mockups):
- 5 coleções, 49 variáveis (ThumbDrop Dark, Typography Desktop/Mobile, Spacing, Radius, Layout).
- Regras: Trilha/Passo Feito = verde (só confirmação), Atual = azul, Próximo = mute, **nunca laranja: laranja é só ação que avança**; Botão/Ação desabilitado é neutro de propósito; Filtro/Amostra mostra a própria foto filtrada em vez de um badge, para escolher com os olhos e não gastar geração; Canvas sem auto layout de propósito, Preview IA marca a borda em azul até aprovar; não existe "salvar".
- CTA #B85829 porque branco sobre #F87737 dá 2,73:1 e reprova AA (já no case).

**CT em Campo** (CT_em_Campo, página Library + coleções):
- Tokens em 3 camadas: Core (rampas blue/green/yellow/gray 50–900) → Brand (modos Netshoes e Marca 02) → componentes.
- `brand/cta` = green-600 (#00892e) 4,55:1 sobre branco; `brand/cta-hover` = green-700 6,71:1 (descrições do próprio token).
- cta_primary: "a cor vem de brand/cta, acompanha a troca de modo da marca"; logo-lockup: o parceiro é um slot (Netshoes, Motorola…), Canaltech Ofertas é fixo.

## 3. A seção no site (compacta)

Ordem atual de cada seção de sistema: título → texto → números → vídeo/mockup existente → bloco de construção (MCP).
Entra **um único bloco novo**, logo depois dos números: o vídeo **"A documentação"** (16:9, slot 1160×653 / mobile 336×189) com uma linha de legenda.
O case cresce uma faixa, não um documento.

## 4. Páginas de documentação no Figma

Página nova em cada arquivo de projeto: **"08 · Documentação (portfólio)"**. Nada existente é alterado; os componentes entram como **instâncias reais**.
Frames 1600×1000 (cabem no 16:9 com respiro para a câmera).

| # | Página | Conteúdo |
|---|---|---|
| 0 | Capa | nome do sistema, contagens reais |
| 1 | Mapa | as famílias de componentes ligadas pelo que a pessoa faz (semântica) |
| 2 | Modelo de estados | os estados reais lado a lado, com a regra escrita |
| 3 | Anatomia | 1 componente-chave com marcadores numerados e a função de cada parte |
| 4 | Correto / Incorreto | 2 pares tirados das descrições, com o motivo |
| 5 | Do token ao código | estilo/variável do Figma ↔ custom property do CSS |

Linguagem por case:
- **Nega Nagô**: creme #FFF8F1 e terracota, Roboto Condensed; os marcadores são contas de trança (bolinhas terracota numeradas).
- **ThumbDrop**: ink #0B0D14, a numeração é a própria Trilha/Passo (azul = página atual, verde = vistas).
- **CT em Campo**: o quadro tático; marcadores são jogadores numerados, setas de jogada ligam token → componente.

## 5. Vídeo "A documentação" (12–14 s, loop)

Pipeline aprovado (Python + OpenCV, SS 1.5, câmera smootherstep com zoom log, motion blur só em movimento, crf 17).
Fonte: export das páginas do Figma a 2× + camadas soltas para o que se mexe.

Roteiro comum (cada case troca o motivo):
1. 0–1,5 s capa; a câmera entra.
2. 1,5–4 s mapa: as famílias se ligam uma a uma.
3. 4–7 s anatomia: o componente sobe da página (ease-out-back, sombra cresce), os marcadores entram em sequência com a legenda.
4. 7–9,5 s estados: o componente passa pelos estados reais; no Nega, a borda engrossa 1→2 px e a caixa **não** muda de tamanho (régua mostra).
5. 9,5–12 s Correto/Incorreto: o errado ganha ✕ e escurece, o certo acende ✓, a regra aparece em uma linha.
6. 12–13,5 s token → código; volta à capa (último quadro = primeiro).

QA: folha de contato, quadro em resolução cheia de cada momento crítico, bordas, diff primeiro × último quadro ≈ 0.

## 6. Ordem de execução

1. Piloto Nega Nagô: páginas 3 (Anatomia) e 4 (Correto/Incorreto) no Figma → aprovação do Erick.
2. Restante das páginas do Nega → vídeo → aprovação.
3. ThumbDrop e CT em Campo (páginas → vídeo → aprovação).
4. Site: bloco novo nos 3 cases (JSX desktop/mobile, EN, metadata), build, QA PT/EN × desktop/mobile, zip.
