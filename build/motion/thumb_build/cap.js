// ThumbDrop build animation: capture the editor coded from Figma (Desktop · Passo 1) and measure it against Figma.
// Usage: node cap.js OUTDIR
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const OUT=process.argv[2];const PAGE='file://'+path.join(__dirname,'page/index.html');
// Figma values (frame "Desktop · Passo 1 · Imagem" 1:324, file Thumbdrop_mockups), read via MCP: [x,y,w,h]
const FIG={'#topbar':[0,0,1440,88],'.close':[48,25,38,38],'#creditos':[1029,26,65,36],'#keys':[1106,24,127,40],'#dl':[1245,24,147,40],
 '#canvas':[48,206,1024,576],'#painel':[1120,88,320,812],'#cab':[1144,88,272,71],'.passo--ativo':[1168,167,224,57],'#trilha .passo:nth-child(2)':[1168,232,224,40],
 '#trilha .passo:nth-child(4)':[1168,328,224,40],'#parada h3':[1168,385,224,27],'#upload':[1168,499,224,40],'#remover':[1168,551,224,49],'#continuar':[1168,827,224,49]};
(async()=>{
 fs.mkdirSync(OUT,{recursive:true});
 const b=await chromium.launch();
 const p=await b.newPage({viewport:{width:1440,height:900},deviceScaleFactor:2});
 await p.goto(PAGE);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
 await p.screenshot({path:OUT+'/page.png'});
 const meas=await p.evaluate(FIG=>{const r={};for(const s in FIG){const e=document.querySelector(s).getBoundingClientRect();r[s]=[e.x,e.y,e.width,e.height].map(v=>Math.round(v*10)/10)}return r},FIG);
 const rows=[];let ok=0;for(const s in FIG){const f=FIG[s],m=meas[s];const same=f.every((v,i)=>Math.abs(v-m[i])<=1);ok+=same;rows.push({sel:s,fig:f,site:m,same})}
 // live: the empty editor, then a real file chosen through the page's own input (read locally, placed on the canvas)
 await p.goto('about:blank');await p.goto(PAGE+'#vazio');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
 await p.screenshot({path:OUT+'/vazio.png'});
 const up=await p.evaluate(()=>{const e=document.querySelector('#upload').getBoundingClientRect();return[e.x,e.y,e.width,e.height]});
 await p.setInputFiles('#arquivo',path.join(__dirname,'page/i/foto.jpg'));await p.waitForTimeout(300);
 await p.screenshot({path:OUT+'/escolhida.png'});
 const has=await p.evaluate(()=>document.body.classList.contains('tem-imagem'));
 fs.writeFileSync(OUT+'/j.json',JSON.stringify({rows,ok,total:rows.length,up,has},null,1));
 console.log(ok+'/'+rows.length,'image placed:',has);for(const r of rows) if(!r.same) console.log('DIFF',r.sel,r.fig,r.site);
 await b.close();
})();
