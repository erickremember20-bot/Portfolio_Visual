// html -> pdf (A4). usage: node render.js out/NAME.html
const {chromium}=require('/opt/node22/lib/node_modules/playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
for(const f of process.argv.slice(2)){await p.goto('file://'+path.resolve(f));await p.pdf({path:f.replace(/\.html$/,'.pdf'),format:'A4',preferCSSPageSize:true,printBackground:true});console.log(f.replace(/\.html$/,'.pdf'));}
await b.close();})();
