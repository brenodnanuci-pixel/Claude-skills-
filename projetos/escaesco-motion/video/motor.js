// Deterministic frame renderer: window.render(t) poses every element for time t (seconds).
// Elements animate through data-a="<type> <start> <duration>" (start relative to their scene).
// Scenes: <section class="artboard" data-id data-step="12"?> inside #palco; timing comes from
// window.FILME (filme.json), injected before init().

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const EZ = {
  out: (t) => 1 - Math.pow(1 - t, 4),
  inout: (t) => (t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2),
  back: (t) => { const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); },
};
const hash = (a, b) => { const x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); };
const fmt = (n) => n.toLocaleString("pt-BR");

let CENAS = [];

function init() {
  const F = window.FILME;
  let t0 = 0;
  for (const c of F.cenas) {
    const el = document.querySelector(`section[data-id="${c.id}"]`);
    if (!el) throw new Error("cena sem markup: " + c.id);
    CENAS.push({ ...c, el, ini: t0, cam: el.querySelector(".cam"), step: +el.dataset.step || 0 });
    t0 += c.dur;
  }
  window.DURACAO = t0;
  // overlays are given relative to a scene start
  for (const ev of F.overlays || []) { const c = CENAS.find((x) => x.id === ev.cena); ev.t = (c ? c.ini : 0) + ev.em; }
  document.querySelectorAll("[data-a]").forEach((el, i) => {
    const [tipo, ini, dur] = el.dataset.a.split(/\s+/);
    el._a = { tipo, ini: +ini, dur: +(dur || 0.4), i, base: el.style.transform || "" };
    if (tipo === "words") {
      el.innerHTML = el.innerHTML.split(/(<br>)/).map((p) => (p === "<br>" ? p : p.split(" ").map((w) => `<span class="w">${w}</span>`).join(" "))).join("");
      el._w = [...el.querySelectorAll(".w")];
    }
    if (el instanceof SVGGeometryElement || tipo === "draw") {
      const alvos = el instanceof SVGGeometryElement ? [el] : [...el.querySelectorAll("path,circle,polyline")];
      alvos.forEach((p) => { p.setAttribute("pathLength", "1"); p.style.strokeDasharray = "1 2"; });
      el._p = alvos;
    }
  });
}

function pose(el, tl, cena) {
  const a = el._a;
  const p = a.dur > 0 ? clamp((tl - a.ini) / a.dur) : tl >= a.ini ? 1 : 0;
  const e = EZ.out(p), vis = tl >= a.ini;
  let tr = "", op = vis ? 1 : 0, clip = "";
  switch (a.tipo) {
    case "fade": op = e; break;
    case "up": op = clamp(p * 2.5); tr = `translateY(${(1 - e) * 80}px)`; break;
    case "left": op = clamp(p * 3); tr = `translateX(${(1 - e) * -220}px)`; break;
    case "right": op = clamp(p * 3); tr = `translateX(${(1 - e) * 260}px)`; break;
    case "pop": tr = `scale(${0.4 + 0.6 * EZ.back(p)})`; op = clamp(p * 4); break;
    case "slam": tr = `scale(${1 + 0.7 * (1 - EZ.out(p))})`; op = clamp(p * 5); break;
    case "stamp": tr = `scale(${1 + 0.9 * (1 - EZ.out(p))})`; op = clamp(p * 4); break;
    case "drop": tr = `translateY(${-(1 - EZ.back(p)) * 700}px) rotate(${(1 - e) * 9}deg)`; op = clamp(p * 4); break;
    case "wipe": clip = `inset(0 ${(1 - EZ.inout(p)) * 100}% 0 0)`; op = 1; break;
    case "draw": op = 1; el._p.forEach((q) => (q.style.strokeDashoffset = 1 - EZ.inout(p))); break;
    case "words": op = 1; { const n = el._w.length; el._w.forEach((w, k) => { w.style.opacity = clamp((p * n - k) * 1.5); }); } break;
    case "count": {
      op = clamp(p * 6);
      const de = +(el.dataset.from || 0), ate = +el.dataset.to;
      el.textContent = (el.dataset.pre || "") + (el.dataset.raw ? String : fmt)(Math.round(de + (ate - de) * EZ.out(p))) + (el.dataset.suf || "");
      break;
    }
    case "bar": el.style.width = `${EZ.inout(p) * +el.dataset.to}%`; op = 1; break;
    case "growy": tr = `scaleY(${EZ.back(p)})`; op = vis ? 1 : 0; break;
    case "blink": op = !vis ? 0 : p >= 1 ? 1 : Math.floor(tl * 5) % 2 ? 1 : 0.15; break;
    case "float": op = 1; tr = `rotate(${Math.sin(tl * 2.2 + a.i) * 1.6}deg) translateY(${Math.sin(tl * 1.7) * 6}px)`; break;
    case "move": { op = 1; const [x0, y0] = el.dataset.from.split(",").map(Number), [x1, y1] = el.dataset.to.split(",").map(Number);
      const q = clamp((tl - a.ini) / a.dur); tr = `translate(${x0 + (x1 - x0) * q}px, ${y0 + (y1 - y0) * q}px)`; break; }
    case "desat": op = 1; el.style.filter = `grayscale(${EZ.inout(p)}) contrast(${1 - 0.35 * EZ.inout(p)}) brightness(${1 - 0.25 * EZ.inout(p)})`; break;
    case "spin": op = 1; { const q = Math.max(0, tl - a.ini); tr = `rotate(${q * q * 140}deg)`; } break;
  }
  // stop-motion jitter for Part 1 scenes
  if (cena.step && vis && a.tipo !== "move") {
    const f = Math.floor(tl * cena.step);
    tr += ` translate(${(hash(a.i, f) - 0.5) * 4}px, ${(hash(f, a.i) - 0.5) * 4}px)`;
  }
  if (el instanceof SVGElement && el._p && a.tipo === "draw") return;
  el.style.opacity = op;
  if (tr || a.base) el.style.transform = `${tr} ${a.base}`.trim();
  if (clip) el.style.clipPath = clip;
}

window.render = (t) => {
  const F = window.FILME;
  for (let k = 0; k < CENAS.length; k++) {
    const c = CENAS[k], prox = CENAS[k + 1];
    const tin = c.entrada?.dur || 0;
    const fimVis = c.ini + c.dur + (prox?.entrada?.dur || 0);
    const ativo = t >= c.ini && t < fimVis;
    c.el.style.display = ativo ? "block" : "none";
    if (!ativo) continue;
    let tl = t - c.ini;
    if (c.step) tl = Math.floor(tl * c.step) / c.step;
    c.el.querySelectorAll("[data-a]").forEach((el) => pose(el, tl, c));
    // camera: slow push-in + shake after slams
    let sx = 0, sy = 0;
    c.el.querySelectorAll('[data-a^="slam"],[data-a^="stamp"]').forEach((el) => {
      const d = tl - el._a.ini;
      if (d >= 0.05 && d < 0.22) { const amp = 12 * (1 - (d - 0.05) / 0.17); sx += (hash(t, 1) - 0.5) * amp; sy += (hash(t, 2) - 0.5) * amp; }
    });
    const z = 1 + 0.035 * clamp((t - c.ini) / c.dur);
    c.cam.style.transform = `translate(${sx}px, ${sy}px) scale(${z})`;
    // scene entrance
    const pe = tin ? clamp((t - c.ini) / tin) : 1, ee = EZ.out(pe);
    let tr = "", op = 1;
    switch (c.entrada?.tipo) {
      case "slide": tr = `translateX(${(1 - ee) * 1080}px)`; break;
      case "push": tr = `translateY(${(1 - ee) * 1920}px)`; break;
      case "zoom": tr = `scale(${0.88 + 0.12 * ee})`; op = ee; break;
    }
    c.el.style.transform = tr; c.el.style.opacity = op;
    c.el.style.zIndex = k;
  }
  // grain flicker
  const g = document.documentElement.style;
  g.setProperty("--gx", `${Math.floor(hash(Math.floor(t * 24), 3) * 300)}px`);
  g.setProperty("--gy", `${Math.floor(hash(Math.floor(t * 24), 4) * 300)}px`);
  // global overlays: VHS static bursts and the rewind before the signature
  const ov = document.getElementById("ov"), osd = document.getElementById("ov-osd"), trk = document.getElementById("ov-trk");
  let estatica = 0, rew = 0;
  for (const ev of F.overlays || []) {
    const d = t - ev.t;
    if (d < 0 || d > ev.dur) continue;
    if (ev.tipo === "estatica") estatica = 1;
    if (ev.tipo === "rewind") rew = d / ev.dur;
  }
  ov.style.opacity = estatica ? 0.92 : rew ? 0.35 : 0;
  ov.style.backgroundPosition = `${Math.floor(hash(t, 9) * 500)}px ${Math.floor(hash(t, 8) * 500)}px`;
  osd.style.opacity = rew ? 1 : 0;
  trk.style.opacity = estatica || rew ? 0.8 : 0;
  trk.style.transform = `translateY(${hash(Math.floor(t * 30), 5) * 1700}px)`;
  document.getElementById("palco").style.transform = rew ? `translateX(${(hash(Math.floor(t * 30), 6) - 0.5) * 60 * rew}px)` : "";
  document.getElementById("palco").style.filter = rew ? `contrast(1.3) saturate(${1 - rew * 0.6})` : "";
};

window.iniciar = (filme) => { window.FILME = filme; init(); return window.DURACAO; };
