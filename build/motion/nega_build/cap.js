// Real captures of neganago.com (product page, 360 px, DPR 3) + real CSS + Figma-vs-code measurement. Never clicks Zap.
const {chromium}=require('playwright');const fs=require('fs');const O=process.argv[2];
// Figma values: frame "1.2 Produto — Mobile 360" (file Nega_Nago_Final, node 415:514), read via the MCP.
const FIG={'#tela-produto .barra__in':{h:64,pad:'16px'},'.pdp':{gap:'16px'},'.pdp__foto':{h:140},'.pdp__h2':{h:53,gap:'8px'},'.opt-lista':{w:328,h:392,gap:'8px'},
 'button.opt':{w:328,h:72,gap:'12px',pad:'12px'},'button.opt svg':{w:48,h:48},'#p-cachos':{w:328,h:48,gap:'10px',pad:'12px'},
 '.rodape':{gap:'8px',pad:'12px 16px'},'#p-cta':{w:328,h:51,pad:'12px 16px'}};
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:360,height:948},deviceScaleFactor:3});
await ctx.route(/wa\.me|whatsapp/,r=>r.abort());const p=await ctx.newPage();
await p.goto('https://neganago.com',{waitUntil:'networkidle'});await p.waitForTimeout(1200);
await p.addStyleTag({content:'*{transition:none!important;animation:none!important;caret-color:transparent!important}'});
await p.getByText('Box Braids',{exact:true}).first().click();await p.waitForTimeout(1000);await p.evaluate(()=>scrollTo(0,0));await p.mouse.move(180,30);await p.waitForTimeout(200);
await p.screenshot({path:O+'/site0.png'});
const J={};J.boxes=await p.evaluate(()=>Object.fromEntries([['top','#tela-produto .barra'],['foto','.pdp__foto'],['h2','.pdp__h2'],['lista','.opt-lista'],['cachos','#p-cachos-bloco'],['rodape','.rodape']].map(([k,s])=>{const r=document.querySelector(s).getBoundingClientRect();return [k,[r.x,r.y,r.width,r.height]]})));
J.meas=await p.evaluate(F=>{const R=[];for(const [s,v] of Object.entries(F)){const e=document.querySelector(s);const r=e.getBoundingClientRect();const cs=getComputedStyle(e);
 const got={w:Math.round(r.width),h:Math.round(r.height),gap:cs.rowGap==='normal'?cs.columnGap:cs.rowGap,pad:cs.padding};
 for(const k in v)R.push({sel:s,prop:k,figma:v[k],code:got[k],ok:String(v[k])===String(got[k])})}return R},FIG);
// real CSS rules for the built blocks
J.css=await p.evaluate(()=>{const want=['.barra__in','.pdp','.pdp__foto','.pdp__h2','.opt-lista','.opt','.check','.rodape','.btn'];const out={};
 for(const sh of document.styleSheets){let rs;try{rs=sh.cssRules}catch(e){continue}for(const r of rs){if(r.selectorText&&want.includes(r.selectorText.trim())&&!out[r.selectorText.trim()])out[r.selectorText.trim()]=r.cssText}}return out});
await p.locator('button.opt').first().click();await p.mouse.move(180,30);await p.waitForTimeout(400);await p.screenshot({path:O+'/site1.png'});
J.tap=await p.locator('button.opt').first().evaluate(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]});
// phone screens (360x780): Chanel selected, then a real tap on Long Bob updates the total
await p.setViewportSize({width:360,height:780});await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(300);await p.screenshot({path:O+'/phone1.png'});
const o2=p.locator('button.opt').nth(1);J.tap2=await o2.evaluate(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]});
await o2.click();await p.mouse.move(180,30);await p.waitForTimeout(400);await p.screenshot({path:O+'/phone2.png'});
J.total2=await p.evaluate(()=>document.querySelector('#tela-produto .linha--total').textContent.replace(/\s+/g,' ').trim());
fs.writeFileSync(O+'/j.json',JSON.stringify(J,null,1));console.log(JSON.stringify(J,null,1));await b.close();})();
