const imgCardHeroCtEmCampo1 = "https://www.figma.com/api/mcp/asset/c426200b-60c0-40c0-b7be-1adb491fdea4.png";
const imgCardAntes1 = "https://www.figma.com/api/mcp/asset/012c67e0-b080-48c2-aef0-e99598873424.png";
const imgCardDepois1 = "https://www.figma.com/api/mcp/asset/592397a5-d131-400e-8cd1-90a5c355a05f.png";
const imgCardKeyVisual2 = "https://www.figma.com/api/mcp/asset/217ce9e9-13a5-47f5-9806-76aa597e9d09.png";
const imgCardCtaCorrecao1 = "https://www.figma.com/api/mcp/asset/53a0aba2-0cc0-45c9-92ae-0aec01f8dba4.png";
const imgCardComponentesEEstado1 = "https://www.figma.com/api/mcp/asset/9ebc169a-e257-496e-8a2a-4ad3ebbbf817.png";
const imgSocialMedia1 = "https://www.figma.com/api/mcp/asset/c0cf03db-d813-4987-a343-924ed1e3df16.png";
const imgCardPontoDeEntrada3 = "https://www.figma.com/api/mcp/asset/f9a211df-d863-46f4-be92-9bbe0a17c788.png";
const imgFigmaIcon1 = "https://www.figma.com/api/mcp/asset/7dacca3d-b186-4fbe-8978-6682b3afa1c6.svg";
const imgEllipse = "https://www.figma.com/api/mcp/asset/af7df4ac-5eeb-4dfb-85b0-4e70f2c1550c.svg";
const imgCopy = "https://www.figma.com/api/mcp/asset/8e945c5e-56cb-497f-acd9-4840d6c561c5.svg";
const imgReadCvLogo = "https://www.figma.com/api/mcp/asset/bca19b88-a76f-4c35-a051-a5e21fbf50d6.svg";
const imgLinkedInIcon1 = "https://www.figma.com/api/mcp/asset/328ccd99-5686-485e-9d4a-4b384d2f09fc.svg";

type SeletorDeIdiomaProps = {
  className?: string;
  ativo?: "EN";
};

function SeletorDeIdioma({ className, ativo = "EN" }: SeletorDeIdiomaProps) {
  return (
    <div className={className || "border border-[#d0cdca] border-solid content-stretch flex items-center p-[2px] relative rounded-[999px]"} data-node-id="J2264:1585">
      <div className="bg-[#232323] content-stretch flex items-center justify-center overflow-clip px-[9px] py-[2px] relative rounded-[999px] shrink-0" data-node-id="J2264:1586" data-name="EN">
        <p className="[word-break:break-word] font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#fbf7f4] text-[12px] tracking-[0.72px] whitespace-nowrap" data-node-id="J2264:1587">
          EN
        </p>
      </div>
      <div className="content-stretch flex items-center justify-center overflow-clip px-[9px] py-[2px] relative rounded-[999px] shrink-0" data-node-id="J2264:1588" data-name="PT">
        <p className="[word-break:break-word] font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#a39383] text-[12px] tracking-[0.72px] whitespace-nowrap" data-node-id="J2264:1589">
          PT
        </p>
      </div>
    </div>
  );
}

export default function CaseCtEmCampoV3Mobile360() {
  return (
    <div className="bg-[#fbf7f4] content-stretch flex flex-col items-start pb-[32px] px-[12px] relative size-full" data-node-id="J2247:2351" data-name="Case · JOVI v4 · mobile 360">
      <div className="content-stretch flex h-[42px] items-center justify-between overflow-clip pb-[12px] pt-[18px] relative shrink-0 w-full" data-node-id="J2247:2352" data-name="topo">
        <p className="[word-break:break-word] font-['Sofia_Sans:Bold'] font-bold h-full leading-[1.5] relative shrink-0 text-[#232323] text-[16px] tracking-[0.32px] w-[240px]" data-node-id="J2247:2353">Erick · senior product designer</p>
        <SeletorDeIdioma className="border border-[#d0cdca] border-solid content-stretch flex items-center p-[2px] relative rounded-[999px] shrink-0" />
      </div>
      <div className="content-stretch flex flex-col gap-[32px] items-start overflow-clip pt-[32px] relative shrink-0 w-full" data-node-id="J2247:2362" data-name="Hero">
        <p className="[word-break:break-word] font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2363">PROJETO REAL · SKILL DE IA, DESIGN SYSTEM E MCP · BLACK FRIDAY 2026</p>
        <p className="[word-break:break-word] font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[32px] tracking-[0.64px] w-full" data-node-id="J2247:2364">Uma skill. Uma campanha de Black Friday inteira, desdobrada no Figma.</p>
        <div className="bg-[#675d54] content-stretch flex flex-col h-[151px] items-center justify-center overflow-clip relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2365" data-name="[mockup] o KV e as peças">
          <div className="aspect-[336/151] relative shrink-0 w-full" data-node-id="J2247:2366" data-name="jovi · hero">
            <img alt="" className="absolute inset-0 max-w-none object-cover pointer-events-none size-full" src={imgCardHeroCtEmCampo1} />
          </div>
        </div>
        <div className="[word-break:break-word] content-stretch flex flex-col gap-[20px] items-start leading-[1.5] overflow-clip relative shrink-0 w-full" data-node-id="J2247:2367" data-name="chamada + aviso">
          <p className="font-['Sofia_Sans:Regular'] font-normal relative shrink-0 text-[#675d54] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2368">Toda campanha que chega ao Canaltech vira dezenas de peças: envelopamento do site, Meta, Google Display e Performance Max. Na mão, isso tomava cerca de um dia de designer. Escrevi o nosso time de design como uma skill de IA que trabalha dentro do Figma, com o nosso design system, e validei na campanha de Black Friday do JOVI Y21 (a JOVI é uma marca de smartphones), aprovada sem nenhum ajuste.</p>
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] shrink-0 text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2369" data-name="aviso · sobre os números">
            <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#675d54] w-full" data-node-id="J2247:2370">
              Sobre os números.
            </p>
            <p className="font-['Sofia_Sans:Regular'] font-normal relative shrink-0 text-[#232323] w-full" data-node-id="J2247:2371">Os tempos da skill foram medidos e gravados em tela. O tempo na mão (5 a 7,5 h) é estimativa para um designer experiente, e as horas livres por mês são projeção. A seção 06 separa uma coisa da outra.</p>
          </div>
        </div>
        <div className="[word-break:break-word] bg-[#f3f0eb] border border-[#d0cdca] border-solid content-stretch flex flex-col items-start overflow-clip relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2372" data-name="disciplinas">
          <div className="border-[rgba(103,93,84,0.25)] border-b border-solid content-stretch flex flex-col gap-[8px] items-start overflow-clip p-[20px] relative shrink-0 w-full" data-node-id="J2247:2373" data-name="item">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#232323] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2374">
              CLIENTE
            </p>
            <div className="font-['Sofia_Sans:Regular'] font-normal leading-[0] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2375"><p className="leading-[1.5] mb-0">Canaltech × JOVI</p><p className="leading-[1.5]">via Magalu</p></div>
          </div>
          <div className="border-[rgba(103,93,84,0.25)] border-b border-solid content-stretch flex flex-col gap-[8px] items-start overflow-clip p-[20px] relative shrink-0 w-full" data-node-id="J2247:2376" data-name="item">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#232323] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2377">
              PAPEL
            </p>
            <div className="font-['Sofia_Sans:Regular'] font-normal leading-[0] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2378"><p className="leading-[1.5] mb-0">Senior product designer</p><p className="leading-[1.5]">e design systems</p></div>
          </div>
          <div className="border-[rgba(103,93,84,0.25)] border-b border-solid content-stretch flex flex-col gap-[8px] items-start overflow-clip p-[20px] relative shrink-0 w-full" data-node-id="J2247:2379" data-name="item">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#232323] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2380">
              ENTREGAS
            </p>
            <div className="font-['Sofia_Sans:Regular'] font-normal leading-[0] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2381"><p className="leading-[1.5] mb-0">Skill de IA · envelopamento</p><p className="leading-[1.5]">30 peças de ads · motion</p></div>
          </div>
          <div className="border-[rgba(103,93,84,0.25)] border-b border-solid content-stretch flex flex-col gap-[8px] items-start overflow-clip p-[20px] relative shrink-0 w-full" data-node-id="J2247:2382" data-name="item">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#232323] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2383">
              FEITO COM
            </p>
            <div className="font-['Sofia_Sans:Regular'] font-normal leading-[0] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2384"><p className="leading-[1.5] mb-0">Claude Code ⇄ Figma via MCP</p><p className="leading-[1.5]">HTML → GIF no motion</p></div>
          </div>
          <div className="border-0 border-[rgba(103,93,84,0.25)] border-solid content-stretch flex flex-col gap-[8px] items-start overflow-clip p-[20px] relative shrink-0 w-full" data-node-id="J2247:2385" data-name="item">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#232323] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2386">
              PERÍODO
            </p>
            <div className="font-['Sofia_Sans:Regular'] font-normal leading-[0] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2387"><p className="leading-[1.5] mb-0">2026 · Black Friday</p><p className="leading-[1.5]">execução solo, com as regras do time de design</p></div>
          </div>
        </div>
      </div>
      <div className="[word-break:break-word] content-stretch flex flex-col gap-[32px] items-start overflow-clip pt-[32px] relative shrink-0 w-full" data-node-id="J2247:2388" data-name="01 · Problema">
        <div className="content-stretch flex flex-col gap-[16px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2389" data-name="cabeçalho">
          <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2390">
            01 · O PROBLEMA
          </p>
          <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2391">Um KV, trinta tamanhos, um dia inteiro.</p>
          <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2392">O KV chega pronto, mas cada formato pede outra composição: banner largo, retângulo médio, stories com área segura, Performance Max sem texto. Esse trabalho repetitivo ocupava o designer na semana mais apertada do ano.</p>
        </div>
        <div className="content-stretch flex flex-wrap gap-[12px] h-[310px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2393" data-name="números">
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] self-stretch shrink-0 w-[162px]" data-node-id="J2247:2394" data-name="nbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2395">~1 dia</p>
            <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2396">de designer por campanha, no padrão herdado</p>
          </div>
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] self-stretch shrink-0 w-[162px]" data-node-id="J2247:2397" data-name="nbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2398">4 por mês</p>
            <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2399">campanhas desdobradas pelo time</p>
          </div>
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] self-stretch shrink-0 w-[162px]" data-node-id="J2247:2400" data-name="nbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2401">30</p>
            <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2402">peças por campanha, entre site, Meta e Google</p>
          </div>
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] self-stretch shrink-0 w-[162px]" data-node-id="J2247:2403" data-name="nbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2404">PSD</p>
            <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2405">formato em que o KV da JOVI chegou</p>
          </div>
        </div>
      </div>
      <div className="content-stretch flex flex-col gap-[32px] items-start overflow-clip pt-[32px] relative shrink-0 w-full" data-node-id="J2247:2406" data-name="02 · Caminhos">
        <div className="[word-break:break-word] content-stretch flex flex-col gap-[16px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2407" data-name="cabeçalho">
          <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2408">02 · DOIS CAMINHOS</p>
          <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2409">O mesmo KV, dois caminhos.</p>
          <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2410">Na mão, cada tamanho é uma nova composição. Com a skill, as regras já estão escritas, e o designer revisa em vez de redimensionar.</p>
        </div>
        <div className="content-stretch flex flex-col gap-[20px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2411" data-name="antes e depois">
          <div className="content-stretch flex flex-col gap-[24px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2412" data-name="antes">
            <div className="bg-[#675d54] content-stretch flex flex-col h-[225px] items-center justify-center overflow-clip relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2413" data-name="[mockup] na mão · o KV">
              <div className="aspect-[336/225] relative shrink-0 w-full" data-node-id="J2247:2414" data-name="jovi · na mão">
                <img alt="" className="absolute inset-0 max-w-none object-cover pointer-events-none size-full" src={imgCardAntes1} />
              </div>
            </div>
            <div className="[word-break:break-word] bg-[#232323] content-stretch flex flex-col gap-[24px] items-start leading-[1.5] overflow-clip px-[20px] py-[28px] relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2415" data-name="card">
              <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#a39383] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2416">NA MÃO · 5 A 7,5 HORAS</p>
              <p className="font-['Sofia_Sans:Light'] font-light relative shrink-0 text-[#fbf7f4] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2417">Abre o PSD · redimensiona formato por formato · reajusta texto, logo e CTA a cada tamanho · revisa · exporta. E repete tudo na próxima variação de copy.</p>
              <p className="font-['Sofia_Sans:Regular'] font-normal relative shrink-0 text-[#a39383] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2418">Estimativa para um designer experiente, de 10 a 15 minutos por peça. Um designer novo leva mais.</p>
            </div>
          </div>
          <div className="content-stretch flex flex-col gap-[24px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2419" data-name="depois">
            <div className="bg-[#675d54] content-stretch flex flex-col h-[225px] items-center justify-center overflow-clip relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2420" data-name="[mockup] com a skill · 30 peças">
              <div className="aspect-[336/225] relative shrink-0 w-full" data-node-id="J2247:2421" data-name="jovi-dois" />
            </div>
            <div className="[word-break:break-word] bg-[#232323] content-stretch flex flex-col gap-[24px] items-start leading-[1.5] overflow-clip px-[20px] py-[28px] relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2422" data-name="card">
              <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#a39383] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2423">COM A SKILL · 11 MINUTOS</p>
              <p className="font-['Sofia_Sans:Light'] font-light relative shrink-0 text-[#fbf7f4] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2424">Brief com formatos e copy · a skill confere arquivo, fontes e assets · desdobra tudo com componentes e estilos · checagem automática e a minha revisão.</p>
              <p className="font-['Sofia_Sans:Regular'] font-normal relative shrink-0 text-[#a39383] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2425">Medido e gravado em tela: 30 peças, 15 formatos × 2 variações de copy, em 11 min 9 s.</p>
            </div>
          </div>
        </div>
      </div>
      <div className="content-stretch flex flex-col gap-[32px] items-start overflow-clip pt-[32px] relative shrink-0 w-full" data-node-id="J2247:2426" data-name="03 · A skill">
        <div className="[word-break:break-word] content-stretch flex flex-col gap-[16px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2427" data-name="cabeçalho">
          <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2428">03 · A SKILL</p>
          <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2429">Uma skill é o nosso time de design, escrito.</p>
          <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2430">Antes de automatizar, escrevi o que um designer sênior sabe de cabeça. Treinei a skill em projetos anteriores até a JOVI, e ela ficou com três blocos.</p>
        </div>
        <div className="[word-break:break-word] content-stretch flex flex-col gap-[20px] items-start leading-[1.5] overflow-clip relative shrink-0 text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2431" data-name="restrições">
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[16px] items-start overflow-clip px-[24px] py-[36px] relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2432" data-name="dbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#675d54] w-full" data-node-id="J2247:2433">Specs de cada formato</p>
            <p className="font-['Sofia_Sans:Light'] font-light relative shrink-0 text-[#232323] w-full" data-node-id="J2247:2434">Envelopamento, Google Display, Meta e Performance Max, com a área segura de cada um. Nos stories, 14% livres no topo e 35% na base. No Performance Max, só imagem, sem texto e sem logo.</p>
          </div>
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[16px] items-start overflow-clip px-[24px] py-[36px] relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2435" data-name="dbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#675d54] w-full" data-node-id="J2247:2436">Regras de qualidade</p>
            <p className="font-['Sofia_Sans:Light'] font-light relative shrink-0 text-[#232323] w-full" data-node-id="J2247:2437">Texto mínimo de 12 px, inclusive no botão. Tamanhos pares. Versões menores de copy para os banners estreitos. E nada de decoração atrás do texto.</p>
          </div>
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[16px] items-start overflow-clip px-[24px] py-[36px] relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2438" data-name="dbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#675d54] w-full" data-node-id="J2247:2439">Um changelog que aprende</p>
            <p className="font-['Sofia_Sans:Light'] font-light relative shrink-0 text-[#232323] w-full" data-node-id="J2247:2440">Cada correção da revisão vira regra escrita. A próxima campanha começa com tudo o que a anterior ensinou.</p>
          </div>
        </div>
        <div className="bg-[#675d54] content-stretch flex flex-col h-[600px] items-center justify-center overflow-clip relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2441" data-name="[mockup] o fluxo · Claude Code → MCP → Figma">
          <div className="aspect-[336/600] relative shrink-0 w-full" data-node-id="J2247:2442" data-name="jovi-m-fluxo" />
        </div>
      </div>
      <div className="content-stretch flex flex-col gap-[32px] items-start overflow-clip pt-[32px] relative shrink-0 w-full" data-node-id="J2247:2443" data-name="04 · Sistema">
        <div className="[word-break:break-word] content-stretch flex flex-col gap-[16px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2444" data-name="cabeçalho">
          <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2445">
            04 · SISTEMA
          </p>
          <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2446">Primeiro o design system. Depois cada tamanho.</p>
          <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2447">A IA trabalha dentro do arquivo real do Figma via MCP, em seções novas, sem tocar nos originais. Tudo sai de componentes, variáveis e estilos de texto.</p>
        </div>
        <div className="content-stretch flex flex-col gap-[32px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2448" data-name="[mockup anotado] design system → receitas">
          <div className="bg-[#675d54] content-stretch flex flex-col h-[480px] items-center justify-center overflow-clip relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2449" data-name="[mockup] design system → receitas">
            <div className="aspect-[336/480] relative shrink-0 w-full" data-node-id="J2247:2450" data-name="jovi-m-ds" />
          </div>
          <div className="[word-break:break-word] content-stretch flex flex-col gap-[20px] items-start leading-[1.5] overflow-clip relative shrink-0 w-full" data-node-id="J2247:2451" data-name="anotações">
            <div className="bg-[#e5dfd3] content-stretch flex flex-col gap-[16px] items-start overflow-clip px-[24px] py-[36px] relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2452" data-name="anot 1">
              <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2453">
                01
              </p>
              <p className="font-['Sofia_Sans:Light'] font-light relative shrink-0 text-[#232323] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2454">Componentes. Logo JOVI + Magalu, lockup e CTA viram componentes, com o texto do botão como propriedade.</p>
            </div>
            <div className="bg-[#e5dfd3] content-stretch flex flex-col gap-[16px] items-start overflow-clip px-[24px] py-[36px] relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2455" data-name="anot 2">
              <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2456">
                02
              </p>
              <p className="font-['Sofia_Sans:Light'] font-light relative shrink-0 text-[#232323] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2457">Receitas por família. Banner largo, coluna estreita, retângulo médio, paisagem, stories e Performance Max só com imagem.</p>
            </div>
            <div className="bg-[#e5dfd3] content-stretch flex flex-col gap-[16px] items-start overflow-clip px-[24px] py-[36px] relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2458" data-name="anot 3">
              <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2459">
                03
              </p>
              <p className="font-['Sofia_Sans:Light'] font-light relative shrink-0 text-[#232323] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2460">Checagem. Um script confere fonte mínima e nada saindo da peça, antes da minha revisão.</p>
            </div>
          </div>
        </div>
        <div className="[word-break:break-word] content-stretch flex flex-wrap gap-[12px] h-[289px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2461" data-name="contadores">
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] self-stretch shrink-0 w-[162px]" data-node-id="J2247:2462" data-name="nbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2463">8</p>
            <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2464">famílias de layout cobrindo 15 formatos</p>
          </div>
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] self-stretch shrink-0 w-[162px]" data-node-id="J2247:2465" data-name="nbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2466">12 px</p>
            <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2467">texto mínimo, inclusive no botão</p>
          </div>
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] self-stretch shrink-0 w-[162px]" data-node-id="J2247:2468" data-name="nbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2469">34 px</p>
            <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2470">altura mínima do CTA nos banners pequenos</p>
          </div>
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] self-stretch shrink-0 w-[162px]" data-node-id="J2247:2471" data-name="nbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2472">0</p>
            <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2473">alterações nos arquivos originais</p>
          </div>
        </div>
        <div className="bg-[#675d54] content-stretch flex flex-col h-[520px] items-center justify-center overflow-clip relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2474" data-name="[mockup] Google Ads · Display e PMax">
          <div className="aspect-[336/520] relative shrink-0 w-full" data-node-id="J2247:2475" data-name="jovi-m-google" />
        </div>
        <div className="[word-break:break-word] bg-[#232323] content-stretch flex flex-col gap-[16px] items-start leading-[1.5] overflow-clip px-[20px] py-[36px] relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2476" data-name="card">
          <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#a39383] text-[18px] tracking-[0.36px] w-full" data-node-id="J2247:2477">A IA desdobra. A decisão de design continua minha.</p>
          <p className="font-['Sofia_Sans:Regular'] font-normal relative shrink-0 text-[#fbf7f4] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2478">KV, direção de arte e revisão final ficam comigo. A skill cuida do repetitivo: o Claude Code fala com o Figma pelo MCP, usa o design system como fonte única e entrega peças prontas para exportar. Na JOVI, a campanha saiu sem nenhum ajuste, e foi aí que considerei a skill aprovada. O tempo que sobra volta para o que importa: um KV mais forte, ou mais opções de KV.</p>
        </div>
      </div>
      <div className="content-stretch flex flex-col gap-[32px] items-start overflow-clip pt-[32px] relative shrink-0 w-full" data-node-id="J2247:2479" data-name="05 · Entrega">
        <div className="[word-break:break-word] content-stretch flex flex-col gap-[16px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2480" data-name="cabeçalho">
          <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2481">05 · ENTREGA</p>
          <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2482">Envelopamento, redes sociais e Google Ads, da mesma fonte.</p>
          <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2483">No desktop, três banners encaixados no layout do Canaltech: topo 768×250 e duas laterais 140×350. No mobile, um motion de 3 quadros. Depois, Meta e Google em duas variações de copy.</p>
        </div>
        <div className="bg-[#eeeae2] content-stretch flex flex-col items-start overflow-clip relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2484" data-name="Envelopamento">
          <div className="aspect-[1920/1080] relative shrink-0 w-full" data-node-id="J2247:2485" data-name="jovi-env" />
        </div>
        <div className="bg-[#eeeae2] content-stretch flex flex-col items-start overflow-clip relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2486" data-name="Redes sociais">
          <div className="aspect-[336/420] relative shrink-0 w-full" data-node-id="J2247:2487" data-name="jovi-m-social" />
        </div>
        <div className="bg-[#675d54] content-stretch flex flex-col h-[300px] items-center justify-center overflow-clip relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2488" data-name="[mockup] as 30 peças · A e B">
          <div className="aspect-[336/300] relative shrink-0 w-full" data-node-id="J2247:2489" data-name="jovi-m-30" />
        </div>
        <div className="[word-break:break-word] bg-[#232323] content-stretch flex flex-col gap-[16px] items-start leading-[1.5] overflow-clip px-[20px] py-[36px] relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2490" data-name="card">
          <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#a39383] text-[18px] tracking-[0.36px] w-full" data-node-id="J2247:2491">O motion saiu sem After Effects.</p>
          <p className="font-['Sofia_Sans:Regular'] font-normal relative shrink-0 text-[#fbf7f4] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2492">Loop de 5 segundos, 139 KB, feito com código (HTML → GIF) e pronto para o servidor de anúncios. A campanha foi aprovada, e o topo mobile virou padrão do Canaltech em 426×100.</p>
        </div>
      </div>
      <div className="[word-break:break-word] content-stretch flex flex-col gap-[32px] items-start overflow-clip pt-[32px] relative shrink-0 w-full" data-node-id="J2247:2493" data-name="06 · Números">
        <div className="content-stretch flex flex-col gap-[16px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2494" data-name="cabeçalho">
          <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2495">
            06 · NÚMEROS
          </p>
          <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2496">O que foi medido, e o que é projeção.</p>
          <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2497">Separei os tempos medidos e gravados das estimativas e projeções, para velocidade não virar promessa.</p>
        </div>
        <div className="content-stretch flex flex-wrap gap-[12px] h-[289px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2498" data-name="medido no produto">
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] self-stretch shrink-0 w-[162px]" data-node-id="J2247:2499" data-name="nbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2500">27 min</p>
            <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2501">envelopamento completo, contra ~1 dia na mão</p>
          </div>
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] self-stretch shrink-0 w-[162px]" data-node-id="J2247:2502" data-name="nbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2503">11 min</p>
            <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2504">30 peças, medido e gravado em tela</p>
          </div>
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] self-stretch shrink-0 w-[162px]" data-node-id="J2247:2505" data-name="nbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2506">27×</p>
            <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2507">mais rápido, no mínimo, contra 5 a 7,5 h</p>
          </div>
          <div className="bg-[#eeeae2] content-stretch flex flex-col gap-[12px] items-start overflow-clip p-[24px] relative rounded-[12px] self-stretch shrink-0 w-[162px]" data-node-id="J2247:2508" data-name="nbox">
            <p className="font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2509">0</p>
            <p className="font-['Sofia_Sans:Regular'] font-normal leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2510">pedidos de ajuste do cliente</p>
          </div>
        </div>
        <div className="bg-[#232323] content-stretch flex flex-col gap-[16px] items-start leading-[1.5] overflow-clip px-[20px] py-[36px] relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2511" data-name="card">
          <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#a39383] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2512">PROJEÇÃO, NÃO MEDIÇÃO</p>
          <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#a39383] text-[18px] tracking-[0.36px] w-full" data-node-id="J2247:2513">~29 h por mês · ~350 h por ano livres para o time.</p>
          <p className="font-['Sofia_Sans:Regular'] font-normal relative shrink-0 text-[#fbf7f4] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2514">Conta feita com 4 campanhas por mês no padrão de um dia por campanha. É projeção, não medição. O que eu já consigo afirmar é outro ganho: em campanha grande, o designer passa o tempo no KV, e não redimensionando peça.</p>
        </div>
        <div className="bg-[#232323] content-stretch flex flex-col gap-[16px] items-start leading-[1.5] overflow-clip px-[20px] py-[36px] relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2515" data-name="card">
          <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#a39383] text-[18px] tracking-[0.36px] w-full" data-node-id="J2247:2516">
            O que eu não resolvi.
          </p>
          <p className="font-['Sofia_Sans:Regular'] font-normal relative shrink-0 text-[#fbf7f4] text-[16px] tracking-[0.32px] w-full" data-node-id="J2247:2517">Os stories ainda não foram medidos com a mesma régua das outras peças. A skill ainda precisa de um designer conduzindo: o próximo passo é um agente autônomo (API + MCP + skill), com custo estimado de US$ 3 a 10 por campanha. E a versão self-serve para o time comercial existe, mas o teste de verdade é eles rodarem sozinhos.</p>
        </div>
      </div>
      
      <div className="border-[#d0cdca] border-solid border-t content-stretch flex flex-col gap-[24px] items-start overflow-clip py-[32px] relative shrink-0 w-full" data-node-id="J2247:2528" data-name="Ver mais">
        <div className="[word-break:break-word] content-stretch flex flex-col font-['Sofia_Sans:Bold'] font-bold gap-[16px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2529" data-name="cabeçalho">
          <p className="leading-[1.5] relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] uppercase w-full" data-node-id="J2247:2530">
            07 · MAIS
          </p>
          <p className="leading-[1.1] relative shrink-0 text-[#232323] text-[24px] tracking-[0.48px] w-full" data-node-id="J2247:2531">
            Outros projetos
          </p>
        </div>
        <div className="content-stretch flex flex-col gap-[18px] items-start overflow-clip relative shrink-0 w-full" data-node-id="J2247:2532" data-name="projetos">
          <div className="border border-[#d0cdca] border-solid content-stretch flex flex-col items-start overflow-clip relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2533" data-name="projeto · ThumbDrop">
            <div className="bg-[#e9e9ea] border-[#d0cdca] border-b border-solid content-stretch flex flex-col h-[189px] items-center justify-center overflow-clip p-[20px] relative shrink-0 w-full" data-node-id="J2247:2534" data-name="[imagem] capa · ThumbDrop">
              <div className="aspect-[296/166] relative shrink-0 w-full" data-node-id="J2247:2535" data-name="capa · ThumbDrop" />
            </div>
            <div className="[word-break:break-word] content-stretch flex flex-col gap-[16px] items-start leading-[1.5] overflow-clip pb-[22px] pt-[20px] px-[22px] relative shrink-0 w-full" data-node-id="J2247:2536" data-name="texto">
              <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#232323] text-[18px] tracking-[0.36px] w-full" data-node-id="J2247:2537">
                ThumbDrop
              </p>
              <p className="font-['Sofia_Sans:Regular'] font-normal relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2538">
                Ferramenta interna que tirou a thumbnail da fila do time de design. Duas versões testadas com seis pessoas cada, IA dentro do editor, e o custo por thumb visível antes de cada clique.
              </p>
            </div>
          </div>
          <div className="border border-[#b2afad] border-solid content-stretch flex flex-col items-start overflow-clip relative rounded-[12px] shrink-0 w-full" data-node-id="J2247:2539" data-name="projeto · Nega Nagô">
            <div className="bg-[#e9e9ea] border-[#d0cdca] border-b border-solid content-stretch flex flex-col h-[189px] items-center justify-center overflow-clip p-[20px] relative shrink-0 w-full" data-node-id="J2247:2540" data-name="[imagem] capa · Nega Nagô">
              <div className="aspect-[296/166] relative shrink-0 w-full" data-node-id="J2247:2541" data-name="capa_nega_nago 4" />
            </div>
            <div className="[word-break:break-word] content-stretch flex flex-col gap-[16px] items-start leading-[1.5] overflow-clip pb-[22px] pt-[20px] px-[22px] relative shrink-0 w-full" data-node-id="J2247:2542" data-name="texto">
              <p className="font-['Sofia_Sans:Bold'] font-bold relative shrink-0 text-[#232323] text-[18px] tracking-[0.36px] w-full" data-node-id="J2247:2543">
                Nega Nagô
              </p>
              <p className="font-['Sofia_Sans:Regular'] font-normal relative shrink-0 text-[#675d54] text-[14px] tracking-[0.28px] w-full" data-node-id="J2247:2544">
                O catálogo de uma trancista virou agendamento sem sair do WhatsApp. Pesquisa, design system e front-end — no ar em neganago.com, com a disponibilidade saindo da agenda dela.
              </p>
            </div>
          </div>
        </div>
      </div>
      <div className="bg-[#232323] content-stretch flex flex-col gap-[24px] items-start overflow-clip px-[20px] py-[40px] relative rounded-[16px] shrink-0 w-full" data-node-id="J2247:2545" data-name="Contato">
        <div className="content-stretch flex gap-[9px] items-center overflow-clip pb-[6px] relative shrink-0 w-full" data-node-id="J2247:2546" data-name="disponível">
          <div className="relative shrink-0 size-[8px]" data-node-id="J2247:2547" data-name="Ellipse">
            <img alt="" className="absolute block inset-0 max-w-none size-full" src={imgEllipse} />
          </div>
          <p className="[word-break:break-word] font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#99928c] text-[14px] tracking-[0.28px] uppercase w-[193px]" data-node-id="J2247:2548">
            Disponível para trabalhar
          </p>
        </div>
        <p className="[word-break:break-word] font-['Sofia_Sans:Bold'] font-bold leading-[1.1] relative shrink-0 text-[#fbf7f4] text-[32px] tracking-[0.64px] w-full" data-node-id="J2247:2549">Desenho, prototipo com IA e digo o que não deu certo.</p>
        <p className="[word-break:break-word] font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#d0cdca] text-[18px] tracking-[0.36px] w-full" data-node-id="J2247:2550">Disponível para projetos e oportunidades remotas (Brasil e internacional) em Design de Produto, Growth, Sistemas e IA.</p>
        <div className="content-start flex flex-wrap gap-[12px] items-start overflow-clip pt-[22px] relative shrink-0 w-full" data-node-id="J2247:2551" data-name="ações">
          <div className="bg-[#fbf7f4] content-stretch flex gap-[8px] items-center justify-center overflow-clip px-[24px] py-[14px] relative rounded-[999px] shrink-0" data-node-id="J2247:2552" data-name="botão">
            <div className="relative shrink-0 size-[24px]" data-node-id="J2247:2553" data-name="Copy">
              <img alt="" className="absolute block inset-0 max-w-none size-full" src={imgCopy} />
            </div>
            <p className="[word-break:break-word] font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#232323] text-[16px] tracking-[0.32px] w-[98px]" data-node-id="J2247:2555">
              Copiar e-mail
            </p>
          </div>
          <div className="border border-[#675d54] border-solid content-stretch flex gap-[8px] items-center justify-center overflow-clip px-[24px] py-[14px] relative rounded-[999px] shrink-0" data-node-id="J2247:2556" data-name="botão">
            <div className="relative shrink-0 size-[24px]" data-node-id="J2247:2557" data-name="ReadCvLogo">
              <img alt="" className="absolute block inset-0 max-w-none size-full" src={imgReadCvLogo} />
            </div>
            <p className="[word-break:break-word] font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#fbf7f4] text-[16px] tracking-[0.32px] w-[106px]" data-node-id="J2247:2559">
              Ver Currículo
            </p>
          </div>
          <div className="border border-[#675d54] border-solid content-stretch flex gap-[8px] items-center justify-center overflow-clip px-[24px] py-[14px] relative rounded-[999px] shrink-0" data-node-id="J2247:2560" data-name="botão">
            <div className="overflow-clip relative shrink-0 size-[24px]" data-node-id="J2247:2561" data-name="LinkedIn_icon 1">
              <img alt="" className="absolute block inset-0 max-w-none size-full" src={imgLinkedInIcon1} />
            </div>
            <p className="[word-break:break-word] font-['Sofia_Sans:Bold'] font-bold leading-[1.5] relative shrink-0 text-[#fbf7f4] text-[16px] tracking-[0.32px] w-[62px]" data-node-id="J2247:2565">
              LinkedIn
            </p>
          </div>
        </div>
        <div className="[word-break:break-word] border-[#39332e] border-solid border-t content-stretch flex flex-col font-['Sofia_Sans:Regular'] font-normal gap-[6px] items-start leading-[1.5] overflow-clip pt-[36px] relative shrink-0 text-[#675d54] text-[12px] tracking-[0.24px] w-full" data-node-id="J2247:2566" data-name="base">
          <p className="relative shrink-0 whitespace-nowrap" data-node-id="J2247:2567">
            © 2026–2027 Erick Teixeira
          </p>
          <p className="relative shrink-0 whitespace-pre" data-node-id="J2247:2568">{`oerickteixeira@gmail.com  ·  São Paulo`}</p>
        </div>
      </div>
    </div>
  );
}