// EscaEsco · "A Fita" — reusable components (HTML strings).
// Used by componentes.html (PNG export gallery) and cenas.html (style frames).
// All numbers are illustrative mock-ups, not client results.

const A = "../assets"; // asset root relative to this folder

const C = {
  // SVG filter that roughens stamp edges; include once per page.
  filtros: () => `
    <svg width="0" height="0" style="position:absolute">
      <filter id="aspero" x="-5%" y="-5%" width="110%" height="110%">
        <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7" result="n"/>
        <feDisplacementMap in="SourceGraphic" in2="n" scale="5"/>
      </filter>
    </svg>`,

  topo: (esq, dir) => `<div class="topo"><span><i class="ponto"></i>${esq}</span><span>${dir}</span></div>`,
  credito: (txt) => `<div class="credito">${txt}</div>`,

  selo: (num, nome) => `<div class="selo"><span class="num">${num}</span><span class="nome">${nome}</span></div>`,

  carimbo: (txt, extra = "") => `<div class="carimbo ${extra}">${extra.includes("redondo") ? `<span>${txt}</span>` : txt}</div>`,

  cardCanalParado: () => `
    <div class="card" style="width:640px">
      <div class="cab"><span>Visualizações · 90 dias</span><span class="tag">Canal</span></div>
      <div><span class="grande">1.204</span><span class="delta neg">−38%</span></div>
      <svg viewBox="0 0 600 190" style="margin-top:18px">
        <g stroke="#eee9e1" stroke-width="2"><line x1="0" y1="40" x2="600" y2="40"/><line x1="0" y1="95" x2="600" y2="95"/><line x1="0" y1="150" x2="600" y2="150"/></g>
        <path d="M0 96 L60 88 L120 98 L180 92 L240 104 L300 112 L360 110 L420 124 L480 130 L540 138 L600 146 V190 H0 Z" fill="#f1eee8"/>
        <path d="M0 96 L60 88 L120 98 L180 92 L240 104 L300 112 L360 110 L420 124 L480 130 L540 138 L600 146" fill="none" stroke="#9b958b" stroke-width="6" stroke-linejoin="round"/>
        <circle cx="600" cy="146" r="9" fill="#E5322D"/>
      </svg>
      <div class="rod"><span>Inscritos novos <b>3</b></span><span>Retenção <b>21%</b></span></div>
    </div>`,

  cardCanalCrescendo: () => `
    <div class="card" style="width:860px">
      <div class="cab"><span>Visualizações · 90 dias</span><span class="tag" style="background:#e8edff;color:#2F5BFF">Gestão EscaPlay</span></div>
      <div><span class="grande">184 mil</span><span class="delta pos">▲ crescendo</span></div>
      <svg viewBox="0 0 600 200" style="margin-top:16px">
        <defs><linearGradient id="gAzul" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#2F5BFF" stop-opacity=".22"/><stop offset="1" stop-color="#2F5BFF" stop-opacity="0"/></linearGradient></defs>
        <g stroke="#eee9e1" stroke-width="2"><line x1="0" y1="50" x2="600" y2="50"/><line x1="0" y1="110" x2="600" y2="110"/><line x1="0" y1="170" x2="600" y2="170"/></g>
        <path d="M0 176 L60 172 L120 166 L180 158 L240 146 L300 128 L360 108 L420 84 L480 62 L540 36 L600 14 V200 H0 Z" fill="url(#gAzul)"/>
        <path d="M0 176 L60 172 L120 166 L180 158 L240 146 L300 128 L360 108 L420 84 L480 62 L540 36 L600 14" fill="none" stroke="#2F5BFF" stroke-width="6" stroke-linejoin="round"/>
        <circle cx="600" cy="14" r="10" fill="#2F5BFF"/>
      </svg>
      <div class="rod"><span>Retenção <b>58%</b></span><span>Membros <b>ativos</b></span><span>Monetização <b>ligada</b></span></div>
    </div>`,

  cardCliques: () => `
    <div class="card" style="width:640px">
      <div class="cab"><span>Campanha · semana 3</span><span class="tag">Anúncios</span></div>
      <div style="display:grid;grid-template-columns:1fr 1.45fr;gap:10px 20px;margin-top:24px;white-space:nowrap">
        <div><div style="font:800 68px/1 Inter;letter-spacing:-.04em">1.240</div><div style="font:600 24px/1.4 Inter;color:#777">cliques</div></div>
        <div><div style="font:800 68px/1 Inter;letter-spacing:-.04em">R$ 2.180</div><div style="font:600 24px/1.4 Inter;color:#777">investidos</div></div>
        <div style="grid-column:1/3;display:flex;align-items:baseline;gap:18px;margin-top:10px"><div id="zeroVendas" style="font:800 120px/1 Inter;letter-spacing:-.04em;color:#E5322D">0</div><div style="font:700 36px/1 Inter">vendas</div></div>
      </div>
    </div>`,

  pilhaSistemas: () => `
    <div style="position:relative;width:680px;height:420px">
      <div class="janela abs" style="left:0;top:0;width:520px;transform:rotate(-3deg)"><div class="barra-j"><i></i><i></i><i></i>planilha_FINAL_v7.xlsx</div><div class="corpo">#REF! #REF! #REF!<br>=PROCV(...)  ???</div></div>
      <div class="janela abs" style="left:150px;top:110px;width:520px;transform:rotate(2deg)"><div class="barra-j"><i></i><i></i><i></i>sistema-antigo.exe</div><div class="corpo">Não respondendo…<br>Tente novamente mais tarde.</div></div>
      <div class="janela abs" style="left:40px;top:230px;width:560px;transform:rotate(-1deg)"><div class="barra-j"><i></i><i></i><i></i>whatsapp · 213 não lidas</div><div class="corpo">"manda o orçamento de novo?"<br>"cadê a OS do cliente?"</div></div>
    </div>`,

  cardDigitalizacao: () => `
    <div class="card" style="width:620px">
      <div class="cab"><span>Lab EscaEsco · São Paulo</span><span class="tag" style="background:#fde9e8;color:#E5322D">● Rec</span></div>
      <div style="font:800 46px/1.1 Inter;margin-top:22px;letter-spacing:-.02em">Fita 03 de 12 · VHS</div>
      <div style="display:flex;justify-content:space-between;font:600 24px/1 Inter;color:#777;margin:22px 0 12px"><span>Digitalizando</span><b style="color:#111">87%</b></div>
      <div class="barra"><i style="width:87%"></i></div>
      <div class="lista-ok"><span>Limpeza</span><span>Captura</span><span>Cor</span><span>Som</span></div>
      <div class="arquivo"><span class="ext">MP4</span>NATAL_98.mp4</div>
    </div>`,

  notif: (ini, cor, nome, linha, tempo) => `
    <div class="notif">
      <div class="av" style="background:${cor}">${ini}</div>
      <div class="txt">
        <div class="t1"><span>Novo lead<span class="selinho">válido</span></span><small>${tempo}</small></div>
        <div class="t2"><b style="color:#111">${nome}</b> · ${linha}</div>
      </div>
    </div>`,

  cardCRM: () => `
    <div class="card" style="width:900px">
      <div class="cab"><span>Painel · feito sob medida</span><span class="tag" style="background:#e8edff;color:#2F5BFF">EscaCode</span></div>
      <div class="kpis">
        <div class="kpi"><small>Leads hoje</small><b>37</b></div>
        <div class="kpi"><small>Conversão</small><b style="color:#1FA463">18%</b></div>
        <div class="kpi"><small>OS abertas</small><b>12</b></div>
      </div>
      <div class="pipeline">
        <div class="col"><h6>Novo</h6><div></div><div></div><div></div></div>
        <div class="col"><h6>Contato</h6><div></div><div></div></div>
        <div class="col"><h6>Proposta</h6><div></div><div></div></div>
        <div class="col fechado"><h6>Fechado</h6><div></div><div></div><div></div></div>
      </div>
      <svg viewBox="0 0 820 120" style="margin-top:18px">
        ${[38, 52, 46, 64, 58, 76, 70, 88, 84, 100, 96, 112].map((h, i) => `<rect x="${i * 68 + 6}" y="${120 - h}" width="44" height="${h}" rx="8" fill="${i > 8 ? "#2F5BFF" : "#d9e1ff"}"/>`).join("")}
      </svg>
    </div>`,

  cardAnuncioAprovado: () => `
    <div class="card" style="width:600px">
      <div class="cab"><span>Impulsionamento</span><span class="tag">Campanha</span></div>
      <div style="display:flex;align-items:center;gap:20px;margin-top:24px">
        <span style="flex:none;display:grid;place-items:center;width:84px;height:84px;border-radius:50%;background:#1FA463;color:#fff;font:800 48px/1 Inter">✓</span>
        <span style="font:800 52px/1.05 Inter;letter-spacing:-.03em">Anúncio aprovado</span>
      </div>
      <div class="rod"><span>Status <b>no ar</b></span><span>Cortes <b>3 novos</b></span></div>
    </div>`,

  celularCorte: () => `
    <div style="width:330px;height:600px;border-radius:46px;background:#121212;padding:14px;box-shadow:var(--sombra-card)">
      <div style="height:100%;border-radius:34px;overflow:hidden;position:relative;background:linear-gradient(160deg,#3a3530,#1c1a18)">
        <div style="position:absolute;inset:0;background:url(${A}/texturas/halftone-tile.png) 0 0/22px 22px;opacity:.25"></div>
        <div style="position:absolute;left:50%;top:44%;transform:translate(-50%,-50%);width:110px;height:110px;border-radius:50%;background:rgba(255,255,255,.9);display:grid;place-items:center"><div style="width:0;height:0;border-left:38px solid #121212;border-top:24px solid transparent;border-bottom:24px solid transparent;margin-left:10px"></div></div>
        <div style="position:absolute;left:22px;right:22px;bottom:70px;background:#fff;color:#111;font:400 40px/1 Anton,sans-serif;text-transform:uppercase;padding:10px 12px 6px;text-align:center">"A gente vai…"</div>
        <div style="position:absolute;left:22px;bottom:30px;font:700 18px/1 'JetBrains Mono',monospace;color:#fff;letter-spacing:.1em">CORTE 03 · 0:28</div>
      </div>
    </div>`,

  thumbs: () => `
    <div style="position:relative;width:900px;height:300px">
      <div class="thumb" style="position:absolute;left:0;top:40px;background:#121212;transform:rotate(-4deg)"><span>Como eu<br>comecei</span><em>12:04</em></div>
      <div class="thumb" style="position:absolute;left:290px;top:0;background:#E5322D;transform:rotate(2deg);z-index:2"><span>Ninguém<br>te conta</span><em>08:37</em></div>
      <div class="thumb" style="position:absolute;left:570px;top:56px;background:#2F5BFF;transform:rotate(-1.5deg)"><span>Testei por<br>30 dias</span><em>15:20</em></div>
    </div>`,

  lockup: (cor = "var(--papel-claro)") => `
    <div style="color:${cor};position:relative;display:inline-block">
      <div class="display" style="font-size:330px;line-height:.8">Esca</div>
      <div class="display" style="font-size:330px;line-height:.8;margin-left:180px">Esco</div>
    </div>`,

  vhs: (largura = 900, etiqueta = "Natal · 98") => `
    <div style="position:relative;width:${largura}px;height:${largura * 580 / 960}px">
      <img src="${A}/svg/fita-vhs.svg" style="width:100%;height:100%;display:block">
      <div class="serif" style="position:absolute;left:${largura * 0.16}px;top:${largura * 0.105}px;font-size:${largura * 0.105}px;color:#1b1b1b;transform:rotate(-2deg)">${etiqueta}</div>
    </div>`,
};
