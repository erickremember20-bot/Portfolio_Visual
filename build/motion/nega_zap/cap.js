// Real captures of neganago.com for "O pedido viaja" (Nega Nagô case, slot 04-whatsapp).
// Never clicks or triggers "Finalizar e enviar no Zap" / enviarZap(): the message is rebuilt here from the
// template in the site's own code. Demo data: client "Luana", fictitious address (ViaCEP is mocked), PIX.
// usage: node cap.js OUT_DIR
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const O=process.argv[2];fs.mkdirSync(O,{recursive:true});
const J={};
(async()=>{const b=await chromium.launch();
const ctx=await b.newContext({viewport:{width:360,height:780},deviceScaleFactor:3});
await ctx.route(/wa\.me|whatsapp/,r=>r.abort());
await ctx.route(/googletagmanager|google-analytics/,r=>r.abort());
await ctx.route(/viacep\.com\.br/,r=>r.fulfill({status:200,contentType:'application/json',headers:{'access-control-allow-origin':'*'},
  body:JSON.stringify({cep:'04455-000',logradouro:'Rua das Palmeiras',bairro:'Jardim Miriam',localidade:'São Paulo',uf:'SP'})}));
const p=await ctx.newPage();
await p.goto('https://neganago.com',{waitUntil:'networkidle'});await p.waitForTimeout(1200);
await p.addStyleTag({content:'html{scroll-behavior:auto!important}*{transition:none!important;animation:none!important;caret-color:transparent!important}'});
const away=async()=>{await p.mouse.move(180,30);await p.waitForTimeout(120);};
const geo=async(l)=>l.evaluate(e=>{const r=e.getBoundingClientRect();return [r.x,r.y+scrollY,r.width,r.height,parseFloat(getComputedStyle(e).borderTopLeftRadius)||0]});
const shot=async(n,clip)=>{await away();await p.screenshot(clip?{path:`${O}/${n}.png`,clip}:{path:`${O}/${n}.png`});};
// avatar for the chat header: the brand mark on the home
const logo=p.locator('header img, header svg').first();
if(await logo.count()){const g=await logo.boundingBox();await p.screenshot({path:`${O}/logo.png`,clip:{x:g.x,y:g.y,width:g.height,height:g.height}});}
await shot('home');

// ---------------------------------------------------------------- PDP
await p.getByText('Box Braids',{exact:true}).first().click();await p.waitForTimeout(1000);await p.evaluate(()=>scrollTo(0,0));
const opt=p.locator('button.opt').nth(2);
const cont=p.locator('button.btn').filter({hasText:'CONTINUAR'}).first();
J.pdp_scroll=await p.evaluate(()=>scrollY);
await shot('pdp0');
J.opt=await geo(opt);
J.hero=await p.evaluate(()=>{const h=[...document.querySelectorAll('h1,h2,.t-titulo')].find(e=>e.textContent.trim()==='Box Braids');
  let el=h; while(el&&el.parentElement&&!el.querySelector('img')) el=el.parentElement;
  const im=el?el.querySelector('img'):null; const a=im?im.getBoundingClientRect():null; const r=h.getBoundingClientRect();
  return {title:[r.x,r.y+scrollY,r.width,r.height],img:a?[a.x,a.y+scrollY,a.width,a.height,parseFloat(getComputedStyle(im).borderTopLeftRadius)||0]:null}});
await opt.click();await p.waitForTimeout(300);await p.evaluate(()=>scrollTo(0,0));
await shot('pdp1');
J.cont=await geo(cont);
J.pdp_text=await p.evaluate(()=>document.body.innerText.slice(0,600));

// ---------------------------------------------------------------- form
await cont.click();await p.waitForTimeout(1000);await p.evaluate(()=>scrollTo(0,0));
await p.getByPlaceholder('Seu nome').fill('Luana');await p.getByPlaceholder('Seu nome').evaluate(e=>e.blur());
await p.getByText('A domicílio',{exact:true}).first().evaluate(e=>e.click());await p.waitForTimeout(300);
await p.locator('#a-busca').fill('04455000');await p.waitForTimeout(1500);
await p.locator('#a-sugestoes .sugestao').first().click();await p.waitForTimeout(300);
await p.locator('#a-numero').fill('123');await p.locator('#a-confirmar').click();await p.waitForTimeout(400);
const day=p.locator('button.dia:not([disabled])').filter({hasText:/^19$/}).first();
const manha=p.locator('button').filter({hasText:/^\s*Manhã\s*$/}).first();
const pix=p.locator('button').filter({hasText:/^\s*PIX\s*$/}).first();
// hide the sticky header and footer for the long page; they are captured on their own
const HIDE='header.barra,.rodape{visibility:hidden!important}';
const hideOn=async()=>{await p.addStyleTag({content:HIDE}).then(h=>h.evaluate(e=>e.id='hide'));await p.waitForTimeout(80);};
const hideOff=async()=>{await p.evaluate(()=>{const e=document.getElementById('hide');if(e)e.remove();});await p.waitForTimeout(80);};
await hideOn();
const G0={day:await geo(day),manha:await geo(manha),pix:await geo(pix)};
await away();await p.screenshot({path:`${O}/form_pre.png`,fullPage:true});
await day.evaluate(e=>e.click());await manha.evaluate(e=>e.click());await pix.evaluate(e=>e.click());await p.waitForTimeout(400);
J.name=await geo(p.locator('label.campo').filter({has:p.getByPlaceholder('Seu nome')}).first());
J.addr=await geo(p.locator('#a-end-ok'));
J.day=await geo(day);J.manha=await geo(manha);J.pix=await geo(pix);
J.layout_stable=JSON.stringify([G0.day,G0.manha,G0.pix])===JSON.stringify([J.day,J.manha,J.pix]);
await away();await p.screenshot({path:`${O}/form_full.png`,fullPage:true});
J.form_h=await p.evaluate(()=>document.documentElement.scrollHeight);
await hideOff();
// header and footer at the top / bottom of the viewport
await p.evaluate(()=>scrollTo(0,document.documentElement.scrollHeight));await p.waitForTimeout(300);
J.rodape=await p.locator('.rodape').first().evaluate(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]});
J.zap=await p.locator('.rodape button').filter({hasText:'Finalizar'}).first().evaluate(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height,parseFloat(getComputedStyle(e).borderTopLeftRadius)||0]});
await shot('view_bottom');
J.header=await p.locator('header.barra').first().evaluate(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]});
J.summary=await p.evaluate(()=>{const e=[...document.querySelectorAll('*')].find(x=>x.textContent.trim()==='Resumo do agendamento');return e.parentElement.parentElement.innerText});
await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(200);await shot('view_top');

// ---------------------------------------------------------------- the message, rebuilt from enviarZap()'s template
const M=[
 ['g','Oi, Nega Nagô! Vim pelo site e quero agendar 💛'],['sp',''],
 ['estilo','<b>Box Braids</b> — Meio das costas'],['dur','Duração estimada: cerca de 6 a 8 horas'],['sp',''],
 ['h1','<b>Meus dados</b>'],['nome','Nome: Luana'],['local','Local: A domicílio'],
 ['end1','Endereço: Rua das Palmeiras, 123'],['end2','           Jardim Miriam · São Paulo · SP · CEP 04455-000'],
 ['dia','Dia: 19/12/2026'],['per','Período: Manhã'],['sp',''],
 ['h2','<b>Valores</b>'],['tot','Total estimado: R$ 380,00'],['sinal','Sinal agora (30%): R$ 114,00 via PIX'],['nodia','No dia da beleza: R$ 266,00'],['sp',''],
 ['fim','Já vou mandar a foto do meu cabelo solto!']];
const logoUri=fs.existsSync(`${O}/logo.png`)?'data:image/png;base64,'+fs.readFileSync(`${O}/logo.png`).toString('base64'):'';
const html=(full)=>`<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box;margin:0}body{width:360px;height:780px;font-family:Roboto,sans-serif;background:#efe7dd;overflow:hidden;position:relative}
.top{height:96px;background:#fbf7f2;display:flex;align-items:flex-end;padding:0 12px 12px;gap:10px;border-bottom:1px solid #e4dbd0}
.back{font-size:22px;color:#4a3b31;width:16px}.av{width:40px;height:40px;border-radius:50%;background:#5a2a16 center/cover;flex:none;${logoUri?`background-color:#4a2412;background-image:url(${logoUri});background-position:center;background-size:62%;background-repeat:no-repeat`:''}}
.nm{font-weight:500;font-size:17px;color:#1f1a17}.st{font-size:12.5px;color:#7a6d63;margin-top:2px}
.wall{position:absolute;inset:96px 0 64px 0;background-image:radial-gradient(#e2d7c9 1px,transparent 1px);background-size:18px 18px}
.day{position:absolute;top:110px;left:50%;transform:translateX(-50%);background:#fbf7f2;color:#6b5f56;font-size:12px;padding:5px 12px;border-radius:8px}
.b{position:absolute;right:8px;bottom:76px;max-width:340px;background:#dcf3d0;border-radius:12px 2px 12px 12px;padding:8px 10px 6px 10px;box-shadow:0 1px 1px rgba(0,0,0,.12);font-size:13.5px;line-height:19px;color:#1d2a1f}
.l{white-space:pre}.l.sp{height:19px}.ft{display:flex;justify-content:flex-end;gap:4px;font-size:11px;color:#6f7d70;margin-top:2px;align-items:center}
.tk{color:#4aa3df;font-size:13px;letter-spacing:-5px;padding-right:5px}
.in{position:absolute;left:8px;right:56px;bottom:10px;height:44px;border-radius:22px;background:#fff;color:#9a9087;font-size:15px;padding:12px 16px}
.send{position:absolute;right:8px;bottom:10px;width:44px;height:44px;border-radius:50%;background:#3b7a57;display:flex;align-items:center;justify-content:center}
.send svg{width:20px;height:20px}

</style></head><body>
<div class="top"><span class="back">‹</span><div class="av"></div><div><div class="nm">Nega Nagô</div><div class="st">online</div></div></div>
<div class="wall"></div><div class="day">Hoje</div>
${full?`<div class="b" id="bub">${M.map(([k,s])=>`<div class="l ${k==='sp'?'sp':''} " id="m_${k}${k==='sp'?Math.random().toString(36).slice(2,6):''}">${s}</div>`).join('')}<div class="ft" id="ft"><span>09:41</span><span class="tk" id="tk">✓✓</span></div></div>`:''}
<div class="in">Mensagem</div><div class="send"><svg viewBox="0 0 24 24"><path d="M3 20l18-8L3 4v6l12 2-12 2z" fill="#fff"/></svg></div>
</body></html>`;
const c=await ctx.newPage();
for(const [n,f] of [['chat_empty',0],['chat_full',1]]){
  fs.writeFileSync(`${O}/${n}.html`,html(f));await c.goto('file://'+path.resolve(`${O}/${n}.html`),{waitUntil:'networkidle'});await c.waitForTimeout(400);
  await c.screenshot({path:`${O}/${n}.png`});
}
J.bubble=await c.locator('#bub').evaluate(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]});
J.lines=await c.evaluate(()=>[...document.querySelectorAll('#bub .l')].map(e=>{const r=e.getBoundingClientRect();
  const rr=document.createRange();rr.selectNodeContents(e);const t=rr.getBoundingClientRect();
  return {id:e.id,x:r.x,y:r.y,w:Math.max(1,t.width),h:r.height,text:e.innerText}}));
J.ft=await c.locator('#ft').evaluate(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]});
J.tk=await c.locator('#tk').evaluate(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]});
fs.writeFileSync(`${O}/j.json`,JSON.stringify(J,null,1));
console.log(JSON.stringify({layout_stable:J.layout_stable,form_h:J.form_h,hero:J.hero,opt:J.opt,cont:J.cont,zap:J.zap,rodape:J.rodape,header:J.header,bubble:J.bubble}));
console.log(J.summary);
await b.close();})();
