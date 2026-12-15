// usage: node sheetflat.js SVGDIR OUT.png
const { chromium } = require('playwright'); const fs=require('fs'); const path=require('path');
const [dir,out]=process.argv.slice(2);
const svg=(n,w)=>fs.readFileSync(path.join(dir,n+'.svg'),'utf8').replace('<svg','<svg width="'+w+'" height="'+Math.round(w*470/480)+'"');
const cell=(n,label,sub,w=250)=>`<figure><div class="art">${svg(n,w)}</div><figcaption><b>${label}</b>${sub?`<span>${sub}</span>`:''}</figcaption></figure>`;
const chips=[['Feltro','#D3602A'],['Sombra','#BF5222'],['Braço','#B4471A'],['Pé','#8E3714'],['Cabelo','#24120B'],['Gomo','#4A2A1C'],['Luz do gomo','#6B402B'],['Risca','#9A4420'],['Ouro','#E9B33B'],['Madeira','#9C5E36'],['Olho','#1D0E08'],['Bochecha','#E9765B']];
const html=`<!doctype html><html><head><meta charset="utf-8"><style>
body{margin:0;background:#FBF4EC;font-family:Inter,"Helvetica Neue",Arial,sans-serif;color:#3A1D10;width:1440px}
.wrap{padding:64px 72px 72px}
h1{font-size:44px;margin:0 0 8px;letter-spacing:-.5px} .lead{font-size:18px;margin:0 0 48px;color:#7A5440;max-width:900px;line-height:1.5}
h2{font-size:14px;letter-spacing:2px;text-transform:uppercase;color:#B4471A;margin:56px 0 20px}
.row{display:flex;gap:24px;flex-wrap:wrap} figure{margin:0;width:300px;background:#FFF9F2;border-radius:20px;padding:20px 25px 18px;box-sizing:border-box}
.art{display:flex;justify-content:center} figcaption{margin-top:6px;font-size:16px;display:flex;flex-direction:column;gap:4px}
figcaption span{font-size:13px;color:#8A6650;line-height:1.4}
.chips{display:flex;gap:16px;flex-wrap:wrap} .chip{width:88px;font-size:13px;color:#5A3A2A} .chip i{display:block;height:56px;border-radius:12px;margin-bottom:8px}
.scale{display:flex;align-items:flex-end;gap:32px;background:#FFF9F2;border-radius:20px;padding:24px 32px;width:fit-content}
.scale div{font-size:13px;color:#8A6650;text-align:center}
.note{font-size:15px;color:#7A5440;line-height:1.5;max-width:900px;margin:-6px 0 20px}
</style></head><body><div class="wrap">
<h1>Nagô · a personagem da Nega Nagô</h1>
<p class="lead">2D flat, cor chapada, sem simular volume. A Nagô aparece no fluxo de agendamento para dar retorno à cliente: cumprimenta, espera junto, avisa, comemora e cuida. E veste as campanhas da marca.</p>
<h2>Turnaround</h2>
<div class="row">${cell('turn-0','Frente')}${cell('turn-35','3/4')}${cell('turn-90','Perfil')}${cell('turn-180','Costas')}</div>
<h2>Expressões e onde aparecem</h2>
<div class="row">
${cell('neutra','Neutra','Padrão, ícone do app')}${cell('oi','Oi','Home e boas-vindas')}${cell('pensando','Pensando','Carregando a agenda')}${cell('avisando','Avisando','Sinal no PIX e regrinhas')}
${cell('comemorando','Comemorando','Horário agendado')}${cell('cuidando','Cuidando','Cuidados pós-trança')}${cell('ops','Ops','Erro no formulário')}${cell('dormindo','Dormindo','Dia sem vaga')}
</div>
<h2>Ocasiões (camada de campanha)</h2>
<p class="note">As miçangas são o espaço da campanha: trocam de cor a cada ocasião, junto com um acessório e um objeto na mão. A silhueta, as tranças e o rosto nunca mudam.</p>
<div class="row">${cell('copa','Copa do Mundo','Miçangas verde e amarelo, pintura no rosto, bola')}${cell('carnaval','Carnaval','Tiara de plumas, brilho no rosto, confete')}${cell('natal','Natal','Gorro, miçangas vermelho e verde, presente')}</div>
<h2>Paleta</h2>
<div class="chips">${chips.map(([n,c])=>`<div class="chip"><i style="background:${c}"></i>${n}<br>${c}</div>`).join('')}</div>
<h2>Escala</h2>
<div class="scale"><div>${svg('neutra',120)}<br>120 px</div><div>${svg('neutra',64)}<br>64 px</div><div>${svg('neutra',40)}<br>40 px</div><div>${svg('comemorando',64)}<br>64 px</div><div>${svg('oi',40)}<br>40 px</div></div>
</div></body></html>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:2,viewport:{width:1440,height:900}});await p.setContent(html);await p.screenshot({path:out,fullPage:true});await b.close();})();
