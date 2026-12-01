#!/usr/bin/env python3
"""One-off: turns the v3 Figma exports (src/fig) into the v4 handoff (JOVI case, new Home, Ver mais, naming).
Mirrors the changes made in the Figma page 'V4 · handoff'. Run once; the result is committed."""
import os, re, html
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src', 'fig')

def rd(n): return open(os.path.join(FIG, n), encoding='utf-8').read()
def wr(n, s): open(os.path.join(FIG, n), 'w', encoding='utf-8').write(s)

def open_at(s, nid):
    i = s.index('data-node-id="%s"' % nid)
    return s.rfind('<', 0, i)

def block(s, start):
    """[start, end) of the element that opens at start (handles nested divs and self-closing tags)."""
    m = re.match(r'<(\w+)', s[start:]); tag = m.group(1)
    j = s.index('>', start)
    if s[j - 1] == '/': return start, j + 1
    depth, k = 1, j + 1
    pat = re.compile(r'<(/?)%s\b[^>]*?(/?)>' % tag)
    while depth:
        m = pat.search(s, k)
        if m.group(1): depth -= 1
        elif not m.group(2): depth += 1
        k = m.end()
    return start, k

def by_name(s, name, start=0):
    i = s.index('data-name="%s"' % name, start)
    return block(s, s.rfind('<', 0, i))

def text_of(frag):
    lines = re.findall(r'<p className="[^"]*">(.*?)</p>', frag, flags=re.S) if '<div' == frag[:4] else [frag]
    out = []
    for l in lines:
        t = re.sub(r'\{`([^`]*)`\}', r'\1', l)
        t = re.sub(r'<[^>]+>', '', t)
        out.append(re.sub(r'\s+', ' ', html.unescape(t)).strip())
    return '\n'.join(out)

def jsx_esc(t): return t.replace('{', '&#123;').replace('}', '&#125;').replace('<', '&lt;').replace('>', '&gt;')

TEXT_RE = re.compile(r'<(p|div) className="([^"]*)" data-node-id="([^"]+)"[^>]*>')

def text_nodes(s):
    """Yields (nid, a, b, text) for Figma TEXT nodes: <p data-node-id> or <div data-node-id> holding only <p> lines."""
    for m in TEXT_RE.finditer(s):
        a, b = block(s, m.start())
        inner = s[m.end():b - len('</%s>' % m.group(1))]
        if m.group(1) == 'p':
            yield m.group(3), a, b, text_of(inner)
        elif re.fullmatch(r'\s*(<p className="[^"]*">.*?</p>\s*)+', inner, flags=re.S) and 'data-node-id' not in inner:
            yield m.group(3), a, b, text_of('<div>' + inner)

def set_text(s, nid, new):
    a0 = open_at(s, nid); a, b = block(s, a0)
    el = s[a:b]; head = el[:el.index('>') + 1]; tag = re.match(r'<(\w+)', el).group(1)
    inner = el[len(head):-len('</%s>' % tag)]
    lines = new.split('\n')
    if tag == 'p':
        span = re.search(r'<span className="([^"]*)">', inner)
        body = '<span className="%s">%s</span>' % (span.group(1), jsx_esc(new)) if span else jsx_esc(new)
        return s[:a] + head + body + '</p>' + s[b:]
    ps = re.findall(r'<p className="([^"]*)">', inner)
    first = ps[0] if len(ps) > 1 else ps[0] + ' mb-0'
    last = ps[-1].replace(' mb-0', '')
    body = ''.join('<p className="%s">%s</p>' % (first if i < len(lines) - 1 else last, jsx_esc(l)) for i, l in enumerate(lines))
    return s[:a] + head + body + '</div>' + s[b:]

def replace_texts(s, M):
    done = set()
    for nid, a, b, t in list(text_nodes(s)):
        if t in M: done.add(t); s = set_text(s, nid, M[t])
    return s, done

def prefix_ids(frag, p):
    return re.sub(r'data-node-id="([^"]+)"', lambda m: 'data-node-id="%s%s"' % (p, m.group(1)), frag)

def rename(s, old, new):
    return s.replace('data-name="%s"' % old, 'data-name="%s"' % new)

def to_video(s, name):
    """turn an image layer into an empty (video) layer"""
    a, b = by_name(s, name)
    el = s[a:b]; head = el[:el.index('>') + 1]
    return s[:a] + head[:-1].rstrip() + ' />' + s[b:]

# ---------------------------------------------------------------- shared copy
COMMON = {
    'Erick · product & design engineer': 'Erick · senior product designer',
    'Product & design engineer': 'Senior Product Designer · Growth & AI',
    'Desenho, escrevo o código e digo o que não deu certo.': 'Desenho, prototipo com IA e digo o que não deu certo.',
    'Treze anos de design, cinco deles no Canaltech entre design system, marketing e comercial. Se você tem uma superfície que precisa sair pronta e medida, e não especificada, me chama.': 'Treze anos de design, cinco deles no Canaltech entre design system, marketing e comercial. Se você tem um produto para desenhar ou um fluxo que precisa escalar com IA, me chama.',
    'Design system\ne design engineer': 'Design system\ne protótipo em código',
    'Product design\ne design engineer': 'Product design\ne protótipo em código',
    'Product design, UX\ne design engineer': 'Product design, UX\ne protótipo em código',
}
JOVI_CARD = ('JOVI Y21 · Skill de IA no Figma',
             'Uma skill de IA que desdobra campanhas inteiras dentro do Figma, via MCP e com o design system. 30 peças em 11 minutos, aprovadas sem ajuste.')

def ver_mais(s, keep):
    """first card becomes JOVI; the card that stays is `keep`"""
    a, b = by_name(s, 'projetos')
    box = s[a:b]
    cards = []
    k = box.index('>') + 1
    while True:
        m = re.search(r'<div [^>]*data-name="projeto · ([^"]+)"', box[k:])
        if not m: break
        ca, cb = block(box, k + m.start()); cards.append((m.group(1), ca, cb)); k = cb
    conv = [c for c in cards if c[0] != keep][0]
    kept = [c for c in cards if c[0] == keep][0]
    card = box[conv[1]:conv[2]]
    card = re.sub(r'data-name="projeto · [^"]+"', 'data-name="projeto · JOVI"', card, count=1)
    card = re.sub(r'data-name="\[imagem\] capa · [^"]+"', 'data-name="[imagem] capa · JOVI"', card)
    # the cover layer: whatever capa it was, make it an empty video layer named capa · JOVI
    m = re.search(r'<div className="([^"]*)" data-node-id="([^"]+)" data-name="(capa[^"]*)"', card)
    ia, ib = block(card, m.start())
    card = card[:ia] + '<div className="%s" data-node-id="%s" data-name="capa · JOVI" />' % (m.group(1), m.group(2)) + card[ib:]
    nodes = list(text_nodes(card))
    card = set_text(card, nodes[0][0], JOVI_CARD[0]); card = set_text(card, nodes[1][0], JOVI_CARD[1])
    card = prefix_ids(card, 'V')
    new_box = box[:cards[0][1]] + card + box[kept[1]:kept[2]] + box[cards[-1][2]:]
    return s[:a] + new_box + s[b:]

KEEP = {'nega': 'ThumbDrop', 'thumb': 'Nega Nagô', 'ct': 'ThumbDrop', 'links': 'Nega Nagô'}
THUMB = {'3 min': '30 → 3 min',
         'numa produção registrada, contra a média histórica de 30 min no Photoshop': 'por thumb, numa produção registrada, contra a média histórica no Photoshop',
         'R$ 0': '≈ R$ 0,91',
         'de custo incremental nos filtros de IA hoje, coberto por créditos Google disponíveis — o custo econômico existe': 'por thumb com IA, sem créditos (hoje coberto por créditos Google)',
         '0': 'Sem Photoshop',
         'conhecimento de Photoshop exigido — o critério do projeto': 'o critério do projeto: quem não é designer consegue fazer'}

def cases():
    for key in ('nega', 'thumb', 'ct', 'links'):
        for v in 'dm':
            n = '%s_%s.jsx' % (v, key); s = rd(n)
            s, _ = replace_texts(s, COMMON)
            if key == 'thumb':
                s, done = replace_texts(s, THUMB)
                assert len(done) >= 5, (n, done)
            s = ver_mais(s, KEEP[key])
            wr(n, s); print('ok', n)

# ---------------------------------------------------------------- JOVI case (from CT em Campo)
JM = {
 'Superfície': 'Caminhos', 'Restrições': 'A skill', 'Alcance': 'Entrega',
 'PROJETO REAL · DESIGN SYSTEM, MOTION E CÓDIGO · 15 DIAS, SOLO': 'PROJETO REAL · SKILL DE IA, DESIGN SYSTEM E MCP · BLACK FRIDAY 2026',
 'Um patrocinador compra atenção. O portal compartilhado entrega ela de graça.': 'Uma skill. Uma campanha de Black Friday inteira, desdobrada no Figma.',
 'O Canaltech vendeu uma ativação de Copa para a Netshoes, e o formato disponível era o template do portal — com anúncios, recomendações e marcas concorrentes dividindo a tela. Troquei por uma superfície dedicada. Fiz a marca da campanha, o key visual, as peças, o design system, o motion e o front-end. Virou o formato padrão da casa.': 'Toda campanha que chega ao Canaltech vira dezenas de peças: envelopamento do site, Meta, Google Display e Performance Max. Na mão, isso tomava cerca de um dia de designer. Escrevi o nosso time de design como uma skill de IA que trabalha dentro do Figma, com o nosso design system, e validei na campanha de Black Friday da JOVI Y21, aprovada sem nenhum ajuste.',
 'Campanha entregue e publicada. O que está medido aqui é o produto — contraste, tokens, escopo, prazo. Não tenho dado de conversão da Netshoes, e a seção 06 diz isso explicitamente em vez de estimar.': 'Os tempos da skill foram medidos e gravados em tela. O tempo na mão (5 a 7,5 h) é estimativa para um designer experiente, e as horas livres por mês são projeção. A seção 06 separa uma coisa da outra.',
 'Canaltech × Netshoes\nativação patrocinada': 'Canaltech × JOVI\nvia Magalu',
 'Design system\ne design engineer': 'Senior product designer\ne design systems',
 'Brandbook · UI · design system\nmotion · front-end': 'Skill de IA · envelopamento\n30 peças de ads · motion',
 'Claude Code ⇄ Figma via MCP\nAfter Effects · Higgsfield': 'Claude Code ⇄ Figma via MCP\nHTML → GIF no motion',
 '2026 · 15 dias\nsolo': '2026 · Black Friday\nsolo',
 'A página existia. A exclusividade, não.': 'Um KV, trinta tamanhos, um dia inteiro.',
 'O CT Ofertas roda num template de portal: anúncio de rede, recomendação, concorrente ao lado. Bom para descoberta, ruim para vender exclusividade.': 'O KV chega pronto, mas cada formato pede outra composição: banner largo, retângulo médio, stories com área segura, Performance Max sem texto. Esse trabalho repetitivo ocupava o designer na semana mais apertada do ano.',
 '02 · ANTES E DEPOIS': '02 · DOIS CAMINHOS',
 'A reformulação não foi estética. Foi estrutural.': 'O mesmo KV, dois caminhos.',
 'O mesmo objetivo — comprar o produto patrocinado — pelos dois caminhos. O que sai não é decoração: são os desvios para o leitor sair da página.': 'Na mão, cada tamanho é uma nova composição. Com a skill, as regras já estão escritas, e o designer revisa em vez de redimensionar.',
 'COMO ERA · SEIS PASSOS': 'NA MÃO · 5 A 7,5 HORAS',
 'Chega pelo link da oferta · encontra o produto numa lista com outros · passa por anúncio de rede e marca concorrente · procura o cupom, que está em outro lugar · sai para o e-commerce e aplica o cupom lá · compra, ou desiste em algum dos desvios.': 'Abre o PSD · redimensiona formato por formato · reajusta texto, logo e CTA a cada tamanho · revisa · exporta. E repete tudo na próxima variação de copy.',
 'Os passos 3, 4 e 5 são fuga. Cada um é uma porta para fora da campanha que o patrocinador financiou.': 'Estimativa para um designer experiente, de 10 a 15 minutos por peça. Um designer novo leva mais.',
 'COMO FICOU · TRÊS PASSOS': 'COM A SKILL · 11 MINUTOS',
 'Chega numa superfície só do patrocinador · vê preço, prazo e cupom já aplicado na mesma tela · compra pelo CTA fixo, sem procurar nada.': 'Brief com formatos e copy · a skill confere arquivo, fontes e assets · desdobra tudo com componentes e estilos · checagem automática e a minha revisão.',
 'Nenhum passo oferece uma saída. O cupom vem pré-aplicado, a navegação é fixa no mobile e a contagem regressiva mantém o prazo à vista.': 'Medido e gravado em tela: 30 peças, 15 formatos × 2 variações de copy, em 11 min 9 s.',
 '03 · RESTRIÇÕES': '03 · A SKILL',
 'As decisões de tela vieram do contrato, não do gosto.': 'Uma skill é o nosso time de design, escrito.',
 'Três restrições comerciais definiram a superfície antes de existir qualquer pixel. Elas explicam por que a página tem a forma que tem.': 'Antes de automatizar, escrevi o que um designer sênior sabe de cabeça. Treinei a skill em projetos anteriores até a JOVI, e ela ficou com três blocos.',
 'Exclusividade é o produto': 'Specs de cada formato',
 'Se o patrocinador comprou a tela, nada de terceiro entra nela — nem anúncio de rede, nem recomendação, nem marca concorrente. Isso elimina módulos inteiros do template padrão, e é o motivo de a página ser uma coluna só.': 'Envelopamento, Google Display, Meta e Performance Max, com a área segura de cada um. Nos stories, 14% livres no topo e 35% na base. No Performance Max, só imagem, sem texto e sem logo.',
 'O formato precisa servir ao próximo patrocinador': 'Regras de qualidade',
 'Uma peça sob medida para a Netshoes seria descartável. Tudo que é de marca virou variável, com dois modos, e a estrutura ficou independente de quem ocupa o espaço.': 'Texto mínimo de 12 px, inclusive no botão. Tamanhos pares. Versões menores de copy para os banners estreitos. E nada de decoração atrás do texto.',
 'Não há time de front-end na outra ponta': 'Um changelog que aprende',
 'A entrega tinha que sair pronta, não especificada — o que empurrou a decisão de tokenizar o sistema para espelhar o CSS desde o começo.': 'Cada correção da revisão vira regra escrita. A próxima campanha começa com tudo o que a anterior ensinou.',
 'Achei um erro de contraste no CTA e corrigi no token, não no botão.': 'Primeiro o design system. Depois cada tamanho.',
 'Tipografia e cor definidas como escala, não peça a peça — é o que mantém dezoito touchpoints parecendo a mesma campanha sem eu revisar um por um.': 'A IA trabalha dentro do arquivo real do Figma via MCP, em seções novas, sem tocar nos originais. Tudo sai de componentes, variáveis e estilos de texto.',
 'O erro. O CTA primário falhava WCAG AA em 3,84:1 — verde sobre branco só passa nesse valor para texto grande.': 'Componentes. Logo JOVI + Magalu, lockup e CTA viram componentes, com o texto do botão como propriedade.',
 'A correção. Subi o token de marca um degrau na rampa, para 4,55:1, e desloquei o hover junto para preservar a relação entre estados.': 'Receitas por família. Banner largo, coluna estreita, retângulo médio, paisagem, stories e Performance Max só com imagem.',
 'O alcance. Aplicado nos dois modos de marca: o próximo patrocinador herda a correção em vez do bug.': 'Checagem. Um script confere fonte mínima e nada saindo da peça, antes da minha revisão.',
 'Cinco etapas. As duas primeiras não se delegam.': 'A IA desdobra. A decisão de design continua minha.',
 'Contrato de mídia e direção de arte são julgamento e ficam comigo — definem a superfície e as restrições que todas as etapas seguintes herdam. Sistema, geração e handoff são vazão, e são a razão de uma ativação inteira sair em quinze dias em vez de seis semanas. O MCP liga o Claude Code e o Figma nas duas direções, então o design system é a única fonte de verdade dos dois lados: nenhum valor é redigitado, e o que chega na outra ponta é uma página funcionando — com contagem regressiva, carrossel, cupom e barra fixa vivos — não um documento a interpretar.': 'KV, direção de arte e revisão final ficam comigo. A skill cuida do repetitivo: o Claude Code fala com o Figma pelo MCP, usa o design system como fonte única e entrega peças prontas para exportar. Na JOVI, a campanha saiu sem nenhum ajuste, e foi aí que considerei a skill aprovada. O tempo que sobra volta para o que importa: um KV mais forte, ou mais opções de KV.',
 '05 · ALCANCE': '05 · ENTREGA',
 'A página é o destino. Chegar nela era a outra metade do trabalho.': 'Envelopamento, redes sociais e Google Ads, da mesma fonte.',
 'Sem verba de mídia, o que leva alguém até o produto é o reconhecimento. Todo formato saiu dos mesmos tokens e da mesma linguagem de movimento.': 'No desktop, três banners encaixados no layout do Canaltech: topo 768×250 e duas laterais 140×350. No mobile, um motion de 3 quadros. Depois, Meta e Google em duas variações de copy.',
 'A consistência aqui não é capricho de portfólio. É a função.': 'O motion saiu sem After Effects.',
 'Quem encontra a campanha nos Reels precisa reconhecê-la instantaneamente na página de oferta, porque não há mídia paga reforçando o caminho. Um cartão amarelo virando wipe de transição é vocabulário de futebol fazendo trabalho de edição — e é o mesmo amarelo do token que está no CSS da página.': 'Loop de 5 segundos, 139 KB, feito com código (HTML → GIF) e pronto para o servidor de anúncios. A campanha foi aprovada, e o topo mobile virou padrão do Canaltech em 426×100.',
 'O que dá para medir, e o que eu não tenho.': 'O que foi medido, e o que é projeção.',
 'Os do produto qualquer pessoa confere abrindo o arquivo ou o inspetor. Os de negócio eu não tenho, e prefiro dizer isso a estimar.': 'Separei os tempos medidos e gravados das estimativas e projeções, para velocidade não virar promessa.',
 'ALCANCE, NÃO RESULTADO': 'PROJEÇÃO, NÃO MEDIÇÃO',
 '570 mil+ seguidores · 400 mil+ membros · R$ 0 em mídia paga.': '~29 h por mês · ~350 h por ano livres para o time.',
 'São audiências, não conversões — o tamanho dos canais onde a campanha circulou, não quantas pessoas compraram. Não tenho acesso ao lado do e-commerce da Netshoes, então não há taxa de conversão nesta página. O resultado que eu consigo afirmar é interno: depois desta campanha, o formato foi adotado pelo Canaltech como modelo de referência para ativações patrocinadas com qualquer marca parceira. Deixou de ser peça pontual e virou produto.': 'Conta feita com 4 campanhas por mês no padrão de um dia por campanha. É projeção, não medição. O que eu já consigo afirmar é outro ganho: em campanha grande, o designer passa o tempo no KV, e não redimensionando peça.',
 'O formato foi aprovado como padrão e está preparado para dois modos de marca, mas rodou com um patrocinador só — a prova de que é reaproveitável só existe quando a segunda marca entrar sem eu mexer no sistema. Entreguei a página sem instrumentar conversão do meu lado, que é exatamente a pergunta que um patrocinador faz. A contagem regressiva é da campanha, não do estoque do parceiro. E a geração das imagens é assistida por IA, isso está escrito aqui e não no produto — quem chega pela campanha não tem como saber. É uma correção de uma linha e devia estar lá.': 'Os stories ainda não foram medidos com a mesma régua das outras peças. A skill ainda precisa de um designer conduzindo: o próximo passo é um agente autônomo (API + MCP + skill), com custo estimado de US$ 3 a 10 por campanha. E a versão self-serve para o time comercial existe, mas o teste de verdade é eles rodarem sozinhos.',
}
NB = [['~1 dia','de designer por campanha, no padrão herdado'],['4 por mês','campanhas desdobradas pelo time'],['30','peças por campanha, entre site, Meta e Google'],['PSD','formato em que o KV da JOVI chegou'],
      ['8','famílias de layout cobrindo 15 formatos'],['12 px','texto mínimo, inclusive no botão'],['34 px','altura mínima do CTA nos banners pequenos'],['0','alterações nos arquivos originais'],
      ['27 min','envelopamento completo, contra ~1 dia na mão'],['11 min','30 peças, medido e gravado em tela'],['27×','mais rápido, no mínimo, contra 5 a 7,5 h'],['0','pedidos de ajuste do cliente']]
SECTIONS = {'02 · Superfície': '02 · Caminhos', '03 · Restrições': '03 · A skill', '05 · Alcance': '05 · Entrega'}
MOCKS = {'[mockup] a página da campanha · desktop e celular': '[mockup] o KV e as peças',
 '[mockup] antes · o template do portal': '[mockup] na mão · o KV', '[mockup] depois · a superfície dedicada': '[mockup] com a skill · 30 peças',
 '[mockup] o key visual da campanha': '[mockup] o fluxo · Claude Code → MCP → Figma',
 '[mockup anotado] o CTA antes e depois da correção no token': '[mockup anotado] design system → receitas',
 '[mockup] o CTA antes e depois da correção no token': '[mockup] design system → receitas',
 '[mockup] componentes e estados · mobile e desktop': '[mockup] Google Ads · Display e PMax',
 'Motion': 'Envelopamento', 'Social Media': 'Redes sociais',
 '[mockup] o ponto de entrada real · a comunidade no WhatsApp': '[mockup] as 30 peças · A e B'}
# CT image layer -> JOVI layer (desktop, mobile); None = keep as image
MEDIA = {'card - hero - ct em campo': ('jovi · hero', 'jovi · hero'),
 'card - antes': ('jovi · na mão', 'jovi · na mão'),
 'card - depois': ('jovi-dois', 'jovi-dois'),
 'card - key visual': ('jovi-fluxo', 'jovi-m-fluxo'),
 'card - CTA correção': ('jovi-ds', 'jovi-m-ds'),
 'card - componentes e estado': ('jovi-google', 'jovi-m-google'),
 'motion_ct_em_campo': ('jovi-env', 'jovi-env'),
 'social_media': ('jovi-social', 'jovi-m-social'),
 'card - ponto de entrada': ('jovi · 30 peças', 'jovi-m-30')}
VIDEO_LAYERS = {'jovi-dois', 'jovi-fluxo', 'jovi-ds', 'jovi-google', 'jovi-env', 'jovi-social', 'jovi-m-fluxo', 'jovi-m-ds', 'jovi-m-google', 'jovi-m-social', 'jovi-m-30'}
# mobile media that became vertical: layer -> (w, h)
M_SIZES = {'jovi-m-fluxo': (336, 600), 'jovi-m-ds': (336, 480), 'jovi-m-google': (336, 520), 'jovi-m-social': (336, 420), 'jovi-m-30': (336, 300)}

def jovi():
    sizes = {}
    for v in 'dm':
        s = rd('%s_ct.jsx' % v)
        s = re.sub(r'data-name="Case · CT em Campo v3 · (desktop 1400|mobile 360)"', lambda m: 'data-name="Case · JOVI v4 · %s"' % m.group(1), s)
        s, _ = replace_texts(s, {k: v2 for k, v2 in COMMON.items() if 'engineer' not in k or k.startswith('Erick')})
        s, done = replace_texts(s, JM)
        miss = [k for k in JM if k not in done and k not in ('Superfície', 'Restrições', 'Alcance')]
        assert not miss, miss
        # stat boxes, in document order
        for i, (bi) in enumerate(re.finditer(r'data-name="nbox"', s)):
            pass
        boxes = [m.start() for m in re.finditer(r'data-name="nbox"', s)]
        for i in range(len(boxes) - 1, -1, -1):
            a, b = block(s, s.rfind('<', 0, boxes[i]))
            nodes = list(text_nodes(s[a:b]))
            s = set_text(s, nodes[1][0], NB[i][1]); s = set_text(s, nodes[0][0], NB[i][0])
        for o, n in list(SECTIONS.items()) + list(MOCKS.items()):
            s = rename(s, o, n)
        # remove the CTA ("Ver protótipo") — taken out in Figma
        a, b = by_name(s, 'cta'); s = s[:a] + s[b:]
        # media layers
        for old, (dn, mn) in MEDIA.items():
            new = dn if v == 'd' else mn
            m = re.search(r'data-name="%s( \d+)?"' % re.escape(old), s)
            s = s[:m.start()] + 'data-name="%s"' % new + s[m.end():]
            if new in VIDEO_LAYERS:
                a, b = by_name(s, new)
                if '<img' in s[a:b]:
                    s = to_video(s, new)
            if v == 'm' and new in M_SIZES:
                w, h = M_SIZES[new]
                a, b = by_name(s, new); el = s[a:b]
                nid = re.search(r'data-node-id="([^"]+)"', el).group(1)
                el2 = re.sub(r'h-\[[\d.]+px\]', 'h-[%dpx]' % h, el, count=1); el2 = re.sub(r'w-\[[\d.]+px\]', 'w-[%dpx]' % w, el2, count=1)
                el2 = re.sub(r'aspect-\[[\d.]+/[\d.]+\]', 'aspect-[%d/%d]' % (w, h), el2, count=1)
                s = s[:a] + el2 + s[b:]
                pa = s.rfind('<div', 0, s.rfind('<div', 0, a + 1))  # parent opening tag
                pa = s.rfind('<div', 0, a)
                pe = s.index('>', pa); ph = s[pa:pe]
                pid = re.search(r'data-node-id="([^"]+)"', ph).group(1)
                ph2 = re.sub(r'h-\[[\d.]+px\]', 'h-[%dpx]' % h, ph); ph2 = re.sub(r'\bpx-\[\d+px\] ?', '', ph2) if new == 'jovi-m-ds' else ph2
                s = s[:pa] + ph2 + s[pe:]
                sizes['J' + nid] = (w, h); sizes['J' + pid] = (336, h)
        s = prefix_ids(s, 'J')
        wr('%s_jovi.jsx' % v, s); print('ok %s_jovi.jsx' % v)
    return sizes


# ---------------------------------------------------------------- Playground: Lu do Magalu first, Tyler out
LU = ('Campanha com IA · Lu do Magalu',
      'Vídeo feito com IA generativa para a Black Friday do Canaltech: a Lu do Magalu apresentando o Canaltech Ofertas no WhatsApp.')
PLAY_ORDER = ['LU', 'illustration_home', 'rich_boy_home', 'avdc_home', 'gold_life_home', 'will_home']

def children_blocks(s, a, b):
    """direct child elements of the element spanning s[a:b]"""
    out = []; k = s.index('>', a) + 1; end = b - len('</div>')
    while True:
        m = re.search(r'<(div|p)\b', s[k:end])
        if not m: break
        ca, cb = block(s, k + m.start()); out.append((ca, cb)); k = cb
    return out

def playground(s):
    ga, gb = by_name(s, 'grade')
    g = s[ga:gb]
    rows = [m.start() for m in re.finditer(r'data-name="linha"', g)]
    row_spans = [block(g, g.rfind('<', 0, r)) for r in rows]
    tiles = {}
    for ra, rb in row_spans:
        for ca, cb in children_blocks(g, ra, rb):
            t = g[ca:cb]; vid = re.search(r'data-name="(\w+_home) \d+"', t).group(1); tiles[vid] = t
    lu = tiles['illustration_home']
    nodes = list(text_nodes(lu))
    lu = set_text(lu, nodes[1][0], LU[1]); lu = set_text(lu, nodes[0][0], LU[0])
    lu = re.sub(r'data-name="illustration_home \d+"', 'data-name="lu_magalu 1"', lu)
    tiles['LU'] = prefix_ids(lu, 'L')
    order = [tiles[k] for k in PLAY_ORDER]
    new = g
    for i in range(len(row_spans) - 1, -1, -1):
        ra, rb = row_spans[i]; kids = children_blocks(g, ra, rb)
        inner = order[2 * i] + order[2 * i + 1]
        new = new[:kids[0][0]] + inner + new[kids[-1][1]:]
    return s[:ga] + new + s[gb:]

# ---------------------------------------------------------------- Home
HM = {
 'Desenho a campanha inteira e escrevo o código\nque a entrega — com IA dentro do fluxo, não ao lado dele.': 'Desenho produto, campanha e design system em escala — e uso IA para prototipar em código e tirar o trabalho repetitivo do time.',
 'Desenho a campanha inteira e escrevo o código que a entrega — com IA dentro do fluxo, não ao lado dele.': 'Desenho produto, campanha e design system em escala — e uso IA para prototipar em código e tirar o trabalho repetitivo do time.',
 'Treze anos de design. Comecei em direção de arte, passei por marca, campanha, produto e design system — e hoje faço as cinco na mesma entrega, com IA no meio do processo e o código saindo junto. Os quatro cases abaixo estão documentados de ponta a ponta, inclusive onde a IA não decidiu nada.': 'Treze anos de design. Comecei em direção de arte, passei por marca, campanha, produto e design system — e hoje faço tudo isso na mesma entrega. Também construo as ferramentas de IA do time: skills para agentes como o Claude Code, ligadas ao Figma via MCP e ao nosso design system. Os cinco cases abaixo estão documentados de ponta a ponta, inclusive onde a IA não decidiu nada.',
 'Hoje, entrego a visão completa: do conceito inicial ao código com IA, conectando estratégia, pessoas e eficiência operacional em cada projeto.': 'Hoje, entrego a visão completa: do conceito ao código, e construo skills de IA que tiram o trabalho repetitivo do time — conectando estratégia, pessoas e eficiência operacional em cada projeto.',
 'Treze anos de design, cinco deles no Canaltech entre design system, marketing e comercial. Se você tem uma superfície que precisa sair pronta e medida, e não especificada, me chama.': 'Treze anos de design, cinco deles no Canaltech entre design system, marketing e comercial. Se você tem um produto para desenhar ou um fluxo que precisa escalar com IA, me chama.',
 'Front-end com IA': 'Prototipagem com IA',
 '3 min': '30 → 3 min',
 'por thumb, contra 30 min no fluxo antigo': 'por thumb, contra a média do fluxo antigo',
}
DISC = [('Produto', 'UX, UI e fluxo até o handoff'), ('Design system', 'Tokens, variantes e estados documentados'),
        ('IA aplicada', 'Skills e agentes de IA ligados ao Figma via MCP'), ('Marca e campanha', 'Identidade, conceito e desdobramento por canal'),
        ('Protótipo em código', 'HTML, CSS e JS com IA, testados')]
ROW = ['JOVI Y21 · Skill de IA no Figma', 'Escrevi o nosso time de design como uma skill de IA que desdobra campanhas inteiras dentro do Figma, via MCP e com o design system. Validada na Black Friday da JOVI: aprovada sem nenhum ajuste.',
       '11 min', 'para 30 peças de ads, medido e gravado', 'Skill de IA', 'Claude Code', 'Figma MCP', 'Design system', 'Escala']

def home():
    for v in 'dm':
        n = '%s_home.jsx' % v; s = rd(n)
        s, _ = replace_texts(s, COMMON)
        s, done = replace_texts(s, HM)
        assert len(done) >= 5, (n, done)
        a, b = by_name(s, 'disciplinas'); d = s[a:b]
        nodes = list(text_nodes(d))
        for i in range(len(nodes) - 1, -1, -1):
            d = set_text(d, nodes[i][0], DISC[i // 2][i % 2])
        s = s[:a] + d + s[b:]
        # trajectory: add "Skills de IA" after the last step
        if 'data-name="trajetória"' not in s:
            a = b = None
        else:
            a, b = by_name(s, 'trajetória'); t = s[a:b]
        if a is None: pass
        else:
          t = s[a:b]
          steps = [m.start() for m in re.finditer(r'data-name="passo"', t)]
          carets = [m.start() for m in re.finditer(r'data-name="CaretRight"', t)]
          ca, cb = block(t, t.rfind('<', 0, carets[-1])); sa, sb = block(t, t.rfind('<', 0, steps[-1]))
          new = prefix_ids(t[ca:cb], 'T') + prefix_ids(t[sa:sb], 'T')
          new = re.sub(r'(<p [^>]*>)\s*Prototipagem com IA\s*(</p>)', r'\1Skills de IA\2', new)
          t = t[:sb] + new + t[sb:]
          s = s[:a] + t + s[b:]
        # JOVI row first in Projetos
        if v == 'd':
            a, b = by_name(s, 'Projetos'); pj = s[a:b]
            k = pj.index('>') + 1; m = re.search(r'<div ', pj[k:]); ra, rb = block(pj, k + m.start())
        else:  # mobile: the rows are the 'projeto 01' frames themselves
            a, b = 0, len(s); pj = s
            ra, rb = by_name(pj, 'projeto 01')
        row = pj[ra:rb]
        nodes = list(text_nodes(row))
        for i in range(len(nodes) - 1, -1, -1):
            if i < len(ROW): row = set_text(row, nodes[i][0], ROW[i])
        mm = re.search(r'<div className="([^"]*)" data-node-id="([^"]+)" data-name="(capa[^"]*)"', row)
        ia, ib = block(row, mm.start())
        row = row[:ia] + '<div className="%s" data-node-id="%s" data-name="capa_jovi" />' % (mm.group(1), mm.group(2)) + row[ib:]
        row = prefix_ids(row, 'H')
        pj = pj[:ra] + row + pj[ra:]
        s = s[:a] + pj + s[b:]
        s = playground(s)
        wr(n, s); print('ok', n)

if __name__ == '__main__':
    sizes = jovi()   # from the untouched CT em Campo export
    cases()
    home()
    print('mobile sizes', sizes)
