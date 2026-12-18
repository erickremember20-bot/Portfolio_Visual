// resume HTML -> A4 PDF.  usage: node resume/render.js
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const dir = __dirname;
(async () => {
  fs.mkdirSync(path.join(dir, 'out'), { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage();
  for (const [src, out] of [['resume-en.html', 'Erick-Teixeira-Resume.pdf'], ['resume-pt.html', 'Erick-Teixeira-Curriculo.pdf'], ['resume-senior-designer.html', 'Erick-Teixeira-Resume-Senior-Designer.pdf'], ['resume-rga-en.html', 'Erick-Teixeira-Resume-RGA-Design-Engineer.pdf'], ['cover-letter-rga-en.html', 'Erick-Teixeira-Cover-Letter-RGA.pdf'], ['resume-higgsfield-en.html', 'Erick-Teixeira-Resume-UIUX-AI-Creative.pdf'], ['cover-letter-higgsfield-en.html', 'Erick-Teixeira-Cover-Letter-UIUX-AI-Creative.pdf'], ['resume-toggl-en.html', 'Erick-Teixeira-Resume-Toggl.pdf'], ['cover-letter-toggl-en.html', 'Erick-Teixeira-Cover-Letter-Toggl.pdf'], ['resume-ai-product-en.html', 'Erick-Teixeira-Resume-Product-Designer-AI.pdf'], ['resume-production-en.html', 'Erick-Teixeira-Resume-Senior-Production-Designer.pdf']]) {
    await p.goto('file://' + path.join(dir, src));
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: path.join(dir, 'out', out), format: 'A4', printBackground: true, preferCSSPageSize: true });
    console.log('resume/out/' + out);
  }
  await b.close();
})();
