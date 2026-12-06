// CT em Campo build animation: capture the landing coded from Figma and measure it against Figma.
// Usage: node cap.js OUTDIR
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const OUT=process.argv[2];const PAGE='file://'+path.join(__dirname,'page/index.html');
// Figma values (frame "Mobile — 360" 23:2695, file CT_em_Campo), read via MCP: [x,y,w,h]
const FIG={
 '#header':[0,0,360,62], '#vip':[0,62,360,66], '#galeria':[16,144,328,256], '#titulo':[16,416,328,58],
 '#preco':[16,490,328,94], '#countdown':[16,600,328,91], '#cupom':[16,707,328,48], '#cta':[16,771,328,56],
 '#selos':[0,843,360,24], '#selecao':[16,883,328,380], '#wa':[16,1279,328,170], '#sticky':[0,1465,360,79], '#cta2':[161,1477,183,56]};
(async()=>{
 fs.mkdirSync(OUT,{recursive:true});
 const b=await chromium.launch();
 // full page, frozen countdown (as designed)
 let p=await b.newPage({viewport:{width:360,height:1544},deviceScaleFactor:3});
 await p.addInitScript(()=>{window.__freeze=true});
 await p.goto(PAGE);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
 await p.screenshot({path:OUT+'/page.png'});
 const meas=await p.evaluate(FIG=>{const r={};for(const s in FIG){const e=document.querySelector(s).getBoundingClientRect();r[s]=[e.x,e.y,e.width,e.height].map(v=>Math.round(v*10)/10)}return r},FIG);
 const css=await p.evaluate(()=>{const g=(s,k)=>getComputedStyle(document.querySelector(s))[k];return{cta_bg:g('#cta','backgroundColor'),cta_h:g('#cta','height'),cupom_bg:g('#cupom','backgroundColor'),hdr_bg:g('#header','backgroundColor')}});
 const rows=[];let ok=0;for(const s in FIG){const f=FIG[s],m=meas[s];const same=f.every((v,i)=>Math.abs(v-m[i])<=1);ok+=same;rows.push({sel:s,fig:f,site:m,same})}
 // pieces for the composition (what the browser itself composes: page + fixed sticky bar + live countdown)
 await p.evaluate(()=>document.querySelector('#sticky').style.visibility='hidden');
 await p.screenshot({path:OUT+'/page_ns.png'});
 await p.evaluate(()=>document.querySelector('#sticky').style.visibility='');
 await (await p.$('#sticky')).screenshot({path:OUT+'/sticky.png'});
 for(let k=0;k<=14;k++){await p.evaluate(k=>window.__setElapsed(k),k);await (await p.$('#countdown')).screenshot({path:`${OUT}/cd_${k}.png`})}
 await p.evaluate(()=>window.__setElapsed(0));
 await p.evaluate(()=>document.querySelector('#cta2').classList.add('is-pressed'));await p.waitForTimeout(250);
 await (await p.$('#sticky')).screenshot({path:OUT+'/sticky_pressed.png'});
 const tapS=await p.evaluate(()=>{const s=document.querySelector('#sticky').getBoundingClientRect(),e=document.querySelector('#cta2').getBoundingClientRect();return[e.x-s.x,e.y-s.y,e.width,e.height]});
 await p.evaluate(()=>document.querySelector('#cta2').classList.remove('is-pressed'));await p.waitForTimeout(250);
 // phone screens: 360x780 viewport, countdown running from the designed value
 p=await b.newPage({viewport:{width:360,height:780},deviceScaleFactor:3});
 await p.addInitScript(()=>{window.__freeze=true});
 await p.goto(PAGE);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
 for(let k=0;k<4;k++){await p.evaluate(k=>window.__setElapsed(k),k);await p.screenshot({path:`${OUT}/phone_t${k}.png`})}
 // scrolled so the sticky bar shows over content, then press COMPRAR AGORA (pressed state = green-900)
 await p.evaluate(()=>window.scrollTo(0,420));await p.evaluate(()=>window.__setElapsed(3));await p.screenshot({path:OUT+'/phone_scroll.png'});
 const tap=await p.evaluate(()=>{const e=document.querySelector('#cta2').getBoundingClientRect();return[e.x,e.y,e.width,e.height]});
 await p.evaluate(()=>document.querySelector('#cta2').classList.add('is-pressed'));await p.waitForTimeout(250);
 const pressed=await p.evaluate(()=>getComputedStyle(document.querySelector('#cta2')).backgroundColor);
 await p.screenshot({path:OUT+'/phone_pressed.png'});
 fs.writeFileSync(OUT+'/j.json',JSON.stringify({rows,ok,total:rows.length,css,tap,tapS,pressed},null,1));
 console.log(ok+'/'+rows.length, JSON.stringify(css), pressed);
 for(const r of rows) if(!r.same) console.log('DIFF',r.sel,r.fig,r.site);
 await b.close();
})();
