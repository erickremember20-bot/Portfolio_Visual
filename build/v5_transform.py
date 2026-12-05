#!/usr/bin/env python3
"""One-off: applies the v5 handoff (Figma page 'V4 · handoff', sections '08 · Case CT em Campo v5' and
'09 · Home v5') to the exports in src/fig. Run once; the result is committed.

CT em Campo: research + approvals in 03, new design system / CTA / AI flow / funnel videos, new 05 · IA section,
07 · Resultado with the results static; key visual, components and social statics removed.
Home: Nega Nagô before ThumbDrop on mobile, CT em Campo metric +63%, Hub de links row becomes Branding."""
import os
import re
from v4_transform import rd, wr, by_name, block, replace_texts, prefix_ids

# ------------------------------------------------------------------ helpers


def must_replace(s, M):
    s, done = replace_texts(s, M)
    missing = [k for k in M if k not in done]
    assert not missing, missing
    return s


def remove_named(s, name):
    a, b = by_name(s, name)
    # drop the whole line(s) the block sits on
    a = s.rfind('\n', 0, a) + 1
    if s[b:b + 1] == '\n':
        b += 1
    return s[:a] + s[b:]


def media(s, wrapper, new_wrapper, layer, w, h, view):
    """Resize a media wrapper + its image layer to w x h (desktop) or aspect w/h (mobile) and rename the layer."""
    a, b = by_name(s, wrapper)
    el = s[a:b]
    head_end = el.index('>') + 1
    head = el[:head_end]
    head = re.sub(r'\bh-\[\d+(?:\.\d+)?px\]', 'h-[%dpx]' % h, head)
    head = re.sub(r' px-\[\d+px\]', '', head)
    head = head.replace('data-name="%s"' % wrapper, 'data-name="%s"' % new_wrapper)
    body = el[head_end:]
    m = re.search(r'<div className="([^"]*)" data-node-id="([^"]+)" data-name="([^"]+)"', body)
    cls = m.group(1)
    if view == 'd':
        cls = re.sub(r'\bh-\[\d+(?:\.\d+)?px\]', 'h-[%dpx]' % h, cls)
    else:
        cls = re.sub(r'aspect-\[[\d.]+/[\d.]+\]', 'aspect-[%d/%d]' % (w, h), cls)
    body = body[:m.start()] + '<div className="%s" data-node-id="%s" data-name="%s"' % (cls, m.group(2), layer) + body[m.end():]
    return s[:a] + head + body + s[b:]


def copy_block(s, name, prefix):
    a, b = by_name(s, name)
    return prefix_ids(s[a:b], prefix)


def insert_after(s, name, frag, start=0):
    a, b = by_name(s, name, start)
    return s[:b] + '\n' + frag + s[b:]


def section_span(s, name):
    return by_name(s, name)


# ------------------------------------------------------------------ CT em Campo copy (PT; EN lives in src/i18n/en_ct.py)

CT_TEXT = {
    'Restrições': 'Pesquisa',
    'Números': 'Resultado',
    'PROJETO REAL · DESIGN SYSTEM, MOTION E CÓDIGO · 15 DIAS, SOLO': 'PROJETO REAL · DESIGN SYSTEM, IA E MOTION · 15 DIAS, SOLO',
    'Campanha entregue e publicada. O que está medido aqui é o produto — contraste, tokens, escopo, prazo. Não tenho dado de conversão da Netshoes, e a seção 06 diz isso explicitamente em vez de estimar.':
        'Campanha entregue e publicada. Os números de resultado, +63% de engajamento e +27% nos cliques para concluir a compra, vêm da página da campanha e estão na seção 07. O resto é medido no produto: contraste, tokens, escopo e prazo.',
    'Claude Code ⇄ Figma via MCP\nAfter Effects · Higgsfield': 'Claude Code ⇄ Figma via MCP\nClaude ⇄ Higgsfield via MCP\nPhotoshop · After Effects',
    '03 · RESTRIÇÕES': '03 · PESQUISA E RESTRIÇÕES',
    'As decisões de tela vieram do contrato, não do gosto.': 'Antes do primeiro pixel, ouvi comercial, marketing e tecnologia.',
    'Três restrições comerciais definiram a superfície antes de existir qualquer pixel. Elas explicam por que a página tem a forma que tem.':
        'Conversei com uma pessoa de cada área, e dessas conversas saíram três restrições que explicam a forma da página. O PM do Canaltech revisou e aprovou a proposta, e o designer líder da época também. Hoje sou eu quem lidera o design de growth.',
    '05 · ALCANCE': '06 · ALCANCE',
    'Sem verba de mídia, o que leva alguém até o produto é o reconhecimento. Todo formato saiu dos mesmos tokens e da mesma linguagem de movimento.':
        'Sem verba de mídia, o que leva alguém até o produto é o reconhecimento. O caminho real foi do story para a comunidade de 400 mil+ membros no WhatsApp, e dela para a página exclusiva.',
    '06 · NÚMEROS': '07 · RESULTADO',
    'O que dá para medir, e o que eu não tenho.': 'Mais engajamento, mais cliques na compra, e um esqueleto que ficou.',
    'Os do produto qualquer pessoa confere abrindo o arquivo ou o inspetor. Os de negócio eu não tenho, e prefiro dizer isso a estimar.':
        'Os dois primeiros números vêm da página da campanha. O terceiro resultado não é número: o wireframe da página virou o template de outras campanhas especiais do Canaltech.',
    'ALCANCE, NÃO RESULTADO': 'ALCANCE',
    'São audiências, não conversões — o tamanho dos canais onde a campanha circulou, não quantas pessoas compraram. Não tenho acesso ao lado do e-commerce da Netshoes, então não há taxa de conversão nesta página. O resultado que eu consigo afirmar é interno: depois desta campanha, o formato foi adotado pelo Canaltech como modelo de referência para ativações patrocinadas com qualquer marca parceira. Deixou de ser peça pontual e virou produto.':
        'São audiências: o tamanho dos canais onde a campanha circulou, não quantas pessoas compraram. O que a página mediu está acima, +63% de engajamento e +27% nos cliques para concluir a compra. E o resultado interno: o esqueleto da página passou a ser reaproveitado em outras campanhas especiais do Canaltech. Deixou de ser peça pontual e virou produto.',
    'O formato foi aprovado como padrão e está preparado para dois modos de marca, mas rodou com um patrocinador só — a prova de que é reaproveitável só existe quando a segunda marca entrar sem eu mexer no sistema. Entreguei a página sem instrumentar conversão do meu lado, que é exatamente a pergunta que um patrocinador faz. A contagem regressiva é da campanha, não do estoque do parceiro. E a geração das imagens é assistida por IA, isso está escrito aqui e não no produto — quem chega pela campanha não tem como saber. É uma correção de uma linha e devia estar lá.':
        'A contagem regressiva é da campanha, não do estoque do parceiro. E a geração das imagens é assistida por IA: isso está escrito aqui e não no produto, então quem chega pela campanha não tem como saber. É uma correção de uma linha e devia estar lá.',
    '07 · MAIS': '08 · MAIS',
}
IA_HEAD = {
    '03 · PESQUISA E RESTRIÇÕES': '05 · FLUXO DE IA',
    'Antes do primeiro pixel, ouvi comercial, marketing e tecnologia.': 'As seis imagens da campanha saíram de uma conversa com o Claude.',
    'Conversei com uma pessoa de cada área, e dessas conversas saíram três restrições que explicam a forma da página. O PM do Canaltech revisou e aprovou a proposta, e o designer líder da época também. Hoje sou eu quem lidera o design de growth.':
        'Escrevi os prompts com o Claude já entendendo a campanha inteira e mandei os assets: o logo e as referências. Conectado ao Higgsfield via MCP, o Claude gerou as seis imagens. Os ajustes finais eu fiz no Photoshop, antes de cada imagem entrar nas peças.',
}


def ct(view):
    f = '%s_ct.jsx' % view
    s = rd(f)
    W, R = (1160, 653), (1160, 550)
    if view == 'm':
        W, R = (336, 189), (336, 159)
    # menu: "IA" after "Sistema"
    if 'data-name="menu"' in s:
        a, b = by_name(s, 'menu')
        menu = s[a:b]
        m = re.search(r'<p className="[^"]*" data-node-id="([^"]+)"[^>]*>\s*Sistema\s*</p>', menu)
        ia = prefix_ids(m.group(0), 'A').replace('Sistema', 'IA')
        ia = re.sub(r'w-\[[\d.]+px\]', 'w-[16px]', ia)
        menu = menu[:m.end()] + ia + menu[m.end():]
        s = s[:a] + menu + s[b:]

    s = must_replace(s, {k: v for k, v in CT_TEXT.items() if view == 'd' or k not in ('Restrições', 'Números')})
    # the "Cinco etapas" card closes the old 04 · Sistema; it moves to the new 05 · IA section
    a, b = by_name(s, '04 · Sistema')
    sist = s[a:b]
    k = sist.index('Cinco etapas.')
    ca = sist.rfind('<div ', 0, sist.rfind('data-name="card"', 0, k) + 1)
    ca, cb = block(sist, ca)
    etapas = sist[ca:cb]
    s = s[:a] + sist[:ca] + sist[cb:] + s[b:]

    # hero, CTA and the old WhatsApp static become videos (16:9)
    s = media(s, '[mockup] a página da campanha · desktop e celular', '[vídeo] a página da campanha · notebook e celular',
              'card - hero - ct em campo 1', W[0], W[1], view)
    s = media(s, '[mockup] o CTA antes e depois da correção no token', '[vídeo] o CTA falha 3,84:1, o token sobe um degrau e passa 4,55:1',
              'card - CTA correção 1', W[0], W[1], view)
    s = media(s, '[mockup] o ponto de entrada real · a comunidade no WhatsApp', '[vídeo] o caminho real · story, comunidade no WhatsApp, página exclusiva',
              'card - funil 1', W[0], W[1], view)

    # new media blocks from the components block (then the components static goes away)
    tpl = '[mockup] componentes e estados · mobile e desktop'
    ds = copy_block(s, tpl, 'D').replace(tpl, '[vídeo] o design system da campanha · estilos e componentes reais').replace('card - componentes e estado 1', 'card - design system ct 1')
    ia_media = copy_block(s, tpl, 'I').replace(tpl, '[vídeo] o fluxo de IA · prompt real, Higgsfield via MCP, as 6 imagens nas peças').replace('card - componentes e estado 1', 'card - fluxo de ia 1')
    res = copy_block(s, tpl, 'R').replace(tpl, '[mockup] o resultado · números e o wireframe reaproveitado').replace('card - componentes e estado 1', 'card - resultado 1')
    s = remove_named(s, tpl)
    s = remove_named(s, '[mockup] o key visual da campanha')
    s = remove_named(s, 'Social Media')

    def sized(frag, w, h):
        frag = re.sub(r'\bh-\[\d+px\]', 'h-[%dpx]' % h, frag)
        return re.sub(r'aspect-\[[\d.]+/[\d.]+\]', 'aspect-[%d/%d]' % (w, h), frag)
    ds, ia_media, res = sized(ds, *W), sized(ia_media, *W), sized(res, *R)

    # 04 · Sistema: design system video right after the header
    a, b = by_name(s, '04 · Sistema')
    ha, hb = by_name(s, 'cabeçalho', a)
    s = s[:hb] + '\n' + ds + s[hb:]

    # 05 · IA: header (copy of 03's), AI flow video, "Cinco etapas" card
    a, b = by_name(s, '03 · Restrições')
    sec = s[a:b]
    open_tag = sec[:sec.index('>') + 1]
    ha, hb = by_name(sec, 'cabeçalho')
    head = prefix_ids(sec[ha:hb], 'A')
    head = must_replace(head, IA_HEAD)
    new_sec = prefix_ids(open_tag, 'A').replace('03 · Restrições', '05 · IA') + '\n' + head + '\n' + ia_media + '\n' + etapas + '\n</div>'
    a, b = by_name(s, '04 · Sistema')
    s = s[:b] + '\n' + new_sec + s[b:]

    # 07 · Resultado: results static right after the header
    a, b = by_name(s, '06 · Números')
    ha, hb = by_name(s, 'cabeçalho', a)
    s = s[:hb] + '\n' + res + s[hb:]

    # section names (the site builds section ids and menu anchors from them)
    for old, new in (('03 · Restrições', '03 · Pesquisa'), ('05 · Alcance', '06 · Alcance'), ('06 · Números', '07 · Resultado')):
        s = s.replace('data-name="%s"' % old, 'data-name="%s"' % new)
    wr(f, s)


# ------------------------------------------------------------------ Home

BRANDING = {
    'Canaltech · Hub de links': 'Podcast Canaltech e CT News · Identidade visual',
    'A página de links deixou de ser alugada e passou a medir a si mesma. Design system, acessibilidade, consentimento e telemetria dentro de um HTML único.':
        'Duas marcas do Canaltech nascidas do mesmo balão. Desenhei à mão o núcleo de cada uma, e a IA, o Claude dentro do Figma via MCP, desdobrou em patterns, social, envelopamento e motion.',
    '176': '2',
    'asserções automatizadas · 0 dependências': 'identidades aprovadas, no ar em 2027',
}
CHIPS = ['Identidade visual', 'Patterns', 'Motion', 'Figma MCP', 'IA']


def rows(s):
    a, b = by_name(s, 'Projetos')
    box = s[a:b]
    k = box.index('>') + 1
    out = []
    while True:
        m = re.search(r'<div [^>]*data-name="(projeto 01|JOVI row)"', box[k:])
        if not m:
            break
        ra, rb = block(box, k + m.start())
        out.append((a + ra, a + rb))
        k = rb
    return out


def home(view):
    f = '%s_home.jsx' % view
    s = rd(f)

    def row_with(title):
        for ra, rb in rows(s):
            if title in s[ra:rb]:
                return ra, rb
        raise KeyError(title)

    # CT em Campo: headline metric
    ra, rb = row_with('CT em Campo · Canaltech × Netshoes')
    r = must_replace(s[ra:rb], {'18': '+63%', 'peças em 6 posicionamentos, em 15 dias': 'de engajamento na página da campanha'})
    s = s[:ra] + r + s[rb:]
    # Hub de links row -> Branding row
    ra, rb = row_with('Canaltech · Hub de links')
    r = must_replace(s[ra:rb], BRANDING)
    chip_texts = re.findall(r'data-name="(?:chip|pill · Bateria)".*?<p [^>]*>\s*([^<]+?)\s*</p>', r, flags=re.S)
    assert len(chip_texts) == 5, chip_texts
    r = must_replace(r, dict(zip(chip_texts, CHIPS)))
    r = r.replace('data-name="capa_ct_links 1"', 'data-name="capa_branding 1"')
    s = s[:ra] + r + s[rb:]
    # mobile: Nega Nagô before ThumbDrop
    if view == 'm':
        (ta, tb), (na, nb) = row_with('ThumbDrop'), row_with('Nega Nagô')
        assert ta < na
        thumb, nega = s[ta:tb], s[na:nb]
        s = s[:ta] + nega + s[tb:na] + thumb + s[nb:]
    wr(f, s)


if __name__ == '__main__':
    for v in ('d', 'm'):
        ct(v)
        home(v)
    print('v5 ok')
