// Render style frames, transparent component PNGs and the storyboard sheet.
// Usage (from the project folder):  node ferramentas/render.js [frames|componentes|storyboard|all]
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

const RAIZ = path.resolve(__dirname, "..");
const url = (p) => "file://" + path.join(RAIZ, p);
const alvo = process.argv[2] || "all";

async function pronto(page) {
  await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all([...document.images].map((i) => (i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; }))));
  });
}

(async () => {
  const browser = await chromium.launch();

  if (alvo === "all" || alvo === "frames") {
    const page = await browser.newPage({ viewport: { width: 1300, height: 2100 }, deviceScaleFactor: 1 });
    await page.goto(url("cenas/cenas.html"));
    await pronto(page);
    fs.mkdirSync(path.join(RAIZ, "styleframes"), { recursive: true });
    for (const el of await page.$$("section.artboard")) {
      const id = await el.getAttribute("id");
      await el.screenshot({ path: path.join(RAIZ, "styleframes", `${id}.jpg`), type: "jpeg", quality: 92 });
      console.log("frame", id);
    }
    await page.close();
  }

  if (alvo === "all" || alvo === "componentes") {
    const page = await browser.newPage({ viewport: { width: 2400, height: 1600 }, deviceScaleFactor: 2 });
    await page.goto(url("cenas/componentes.html"));
    await pronto(page);
    fs.mkdirSync(path.join(RAIZ, "assets/png"), { recursive: true });
    for (const el of await page.$$("[data-export]")) {
      const nome = await el.getAttribute("data-export");
      await el.screenshot({ path: path.join(RAIZ, "assets/png", `${nome}.png`), omitBackground: true });
      console.log("png", nome);
    }
    await page.close();
  }

  if (alvo === "all" || alvo === "storyboard") {
    const page = await browser.newPage({ viewport: { width: 2000, height: 1200 }, deviceScaleFactor: 1 });
    await page.goto(url("cenas/storyboard.html"));
    const shots = JSON.parse(fs.readFileSync(path.join(RAIZ, "shotlist.json"), "utf8"));
    await page.evaluate((d) => window.montar(d), shots);
    await pronto(page);
    await page.screenshot({ path: path.join(RAIZ, "storyboard.jpg"), fullPage: true, type: "jpeg", quality: 90 });
    console.log("storyboard.jpg");
    await page.close();
  }

  await browser.close();
})();
