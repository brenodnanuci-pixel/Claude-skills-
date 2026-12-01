// Render the film defined by video/filme.json.
//   node video/render.js                  -> video/saida/filme-sem-audio.mp4
//   node video/render.js --stills 1.2,8.5 -> video/saida/still-<t>.jpg (quick checks)
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const path = require("path");
const fs = require("fs");

const DIR = __dirname;
const filme = JSON.parse(fs.readFileSync(path.join(DIR, "filme.json"), "utf8"));
const OUT = path.join(DIR, "saida");
fs.mkdirSync(OUT, { recursive: true });
const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on("pageerror", (e) => { console.error("pageerror:", e.message); process.exitCode = 1; });
  await page.goto("file://" + path.join(DIR, "filme.html"));
  const dur = await page.evaluate((f) => window.montarFilme(f), filme);
  await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all([...document.images].map((i) => (i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; }))));
  });
  const fps = filme.formato.fps;

  if (arg("--stills")) {
    for (const t of arg("--stills").split(",").map(Number)) {
      await page.evaluate((x) => window.render(x), t);
      await page.screenshot({ path: path.join(OUT, `still-${t.toFixed(2)}.jpg`), type: "jpeg", quality: 85 });
    }
    console.log("stills ok, duração", dur.toFixed(2));
    await browser.close();
    return;
  }

  const n = Math.round(dur * fps);
  const dst = path.join(OUT, "filme-sem-audio.mp4");
  const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "mjpeg", "-i", "-",
    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", String(fps), dst], { stdio: ["pipe", "inherit", "inherit"] });
  const t0 = Date.now();
  for (let f = 0; f < n; f++) {
    await page.evaluate((x) => window.render(x), f / fps);
    const buf = await page.screenshot({ type: "jpeg", quality: 93 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    if (f % 150 === 0) console.log(`frame ${f}/${n} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on("close", r));
  console.log("ok", dst, n, "frames");
  await browser.close();
})();
