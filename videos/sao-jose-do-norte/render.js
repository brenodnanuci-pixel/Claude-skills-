// html->png em lote (substitui o Edge headless do PC). uso: node render.js lista.json  ([{html, png, transparent}])
const { chromium } = require('playwright');
const fs = require('fs'), url = require('url');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const j of jobs) {
    await p.goto(url.pathToFileURL(j.html).href);
    await p.evaluate(async () => { await Promise.all([...document.fonts].map(f => f.load().catch(() => 0))); await document.fonts.ready; });
    await p.waitForTimeout(60);
    await p.screenshot({ path: j.png, omitBackground: !!j.transparent });
  }
  await b.close();
})();
