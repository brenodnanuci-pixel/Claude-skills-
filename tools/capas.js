// Capas 1200x630 dos guias (og:image e postagem no Google). Rode da raiz com site/ servido em localhost:8124; precisa do Playwright.
const {chromium}=require('playwright');const cp=require('child_process');
const G=JSON.parse(cp.execSync(`python3 -c "import sys,json;sys.path.insert(0,'tools');from guias import GUIAS;print(json.dumps([[g['slug'],g['h1'],g['bicho']] for g in GUIAS]))"`));
const achar=b=>cp.execSync(`find site/assets -name '${b}.*' | head -1`).toString().trim().replace('site','');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630}});
for(const [s,h,x] of G){await p.goto('http://localhost:8124/robots.txt');
await p.setContent(`<link rel=stylesheet href="/sarue.css"><body style="width:1200px;height:630px;display:grid;place-content:center;justify-items:center;text-align:center;gap:26px;background:var(--areia)"><img src="${achar(x)}" style="height:210px;width:auto"><h1 style="font-size:64px;max-width:760px;line-height:1.02">${h}</h1><p style="font:600 22px var(--sans);color:var(--mata)">Agência Saruê</p></body>`,{waitUntil:'networkidle'});
await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`site/assets/capas/${s}.jpg`,type:'jpeg',quality:88})}
await b.close()})()
