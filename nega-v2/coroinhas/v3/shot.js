// usage: node shotflat.js DIR out.png name1,name2,... [cell px]
const { chromium } = require('playwright'); const fs=require('fs'); const path=require('path');
const [dir,out,names,cellArg]=process.argv.slice(2); const cell=+(cellArg||360);
const list=names.split(',');
const html=`<html><body style="margin:0;background:#FBF4EC;display:flex;flex-wrap:wrap;gap:8px;padding:16px;width:${(cell+8)*Math.min(4,list.length)+24}px">${list.map(n=>`<div style="width:${cell}px;height:${cell}px">${fs.readFileSync(path.join(dir,n+'.svg'),'utf8').replace('<svg','<svg width="'+cell+'" height="'+cell+'"')}</div>`).join('')}</body></html>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:1,viewport:{width:1600,height:900}});await p.setContent(html);const el=await p.$('body');await el.screenshot({path:out});await b.close();})();
