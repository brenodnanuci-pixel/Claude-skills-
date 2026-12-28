// Agência Saruê: serve o site (pasta site/) e guarda as métricas próprias.
// POST /api/e      -> registra visita, clique, play ou lead (sem cookies, sem IP)
// GET  /painel?k=  -> painel com os números (chave no segredo PAINEL_CHAVE do Cloudflare)
import { DurableObject } from 'cloudflare:workers';

const TIPOS = new Set(['visita', 'clique', 'play', 'lead']);
const corta = (v, n = 120) => String(v ?? '').slice(0, n);

export class Metricas extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.sql = ctx.storage.sql;
    this.sql.exec(`CREATE TABLE IF NOT EXISTS eventos (dia TEXT, tipo TEXT, pagina TEXT, rotulo TEXT, origem TEXT, aparelho TEXT, n INTEGER,
      PRIMARY KEY (dia, tipo, pagina, rotulo, origem, aparelho))`);
    this.sql.exec(`CREATE TABLE IF NOT EXISTS leads (quando TEXT, origem TEXT, dados TEXT)`);
  }
  registra(e) {
    this.sql.exec(`INSERT INTO eventos VALUES (?,?,?,?,?,?,1) ON CONFLICT DO UPDATE SET n = n + 1`,
      e.dia, e.tipo, e.pagina, e.rotulo, e.origem, e.aparelho);
    if (e.tipo === 'lead') this.sql.exec(`INSERT INTO leads VALUES (?,?,?)`, new Date().toISOString(), e.pagina, e.dados);
  }
  resumo(dias) {
    const desde = new Date(Date.now() - dias * 864e5).toISOString().slice(0, 10);
    const q = (s, ...a) => [...this.sql.exec(s, ...a)];
    return {
      porDia: q(`SELECT dia, SUM(CASE WHEN tipo='visita' THEN n END) v, SUM(CASE WHEN tipo='clique' THEN n END) c, SUM(CASE WHEN tipo='lead' THEN n END) l
                 FROM eventos WHERE dia >= ? GROUP BY dia ORDER BY dia DESC`, desde),
      paginas: q(`SELECT pagina, SUM(n) n FROM eventos WHERE tipo='visita' AND dia >= ? GROUP BY pagina ORDER BY n DESC LIMIT 20`, desde),
      origens: q(`SELECT origem, SUM(n) n FROM eventos WHERE tipo='visita' AND dia >= ? GROUP BY origem ORDER BY n DESC LIMIT 15`, desde),
      cliques: q(`SELECT rotulo, SUM(n) n FROM eventos WHERE tipo='clique' AND dia >= ? GROUP BY rotulo ORDER BY n DESC LIMIT 25`, desde),
      plays: q(`SELECT rotulo, SUM(n) n FROM eventos WHERE tipo='play' AND dia >= ? GROUP BY rotulo ORDER BY n DESC LIMIT 25`, desde),
      aparelhos: q(`SELECT aparelho, SUM(n) n FROM eventos WHERE tipo='visita' AND dia >= ? GROUP BY aparelho ORDER BY n DESC`, desde),
      leads: q(`SELECT quando, origem, dados FROM leads ORDER BY quando DESC LIMIT 100`),
    };
  }
}

const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const tabela = (titulo, linhas, cols) => `<section><h2>${titulo}</h2><table>${linhas.length ? linhas.map(l =>
  `<tr>${cols.map(c => `<td>${esc(l[c] ?? 0)}</td>`).join('')}</tr>`).join('') : '<tr><td>Nada ainda</td></tr>'}</table></section>`;

function painel(r, dias) {
  const total = k => r.porDia.reduce((s, d) => s + (d[k] || 0), 0);
  const leads = r.leads.map(l => { let d = {}; try { d = JSON.parse(l.dados); } catch {} return { quando: l.quando.slice(0, 16).replace('T', ' '), origem: l.origem, ...d }; });
  const colsLead = [...new Set(leads.flatMap(Object.keys))];
  return `<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Painel · Agência Saruê</title>
<style>body{font:15px/1.5 system-ui;margin:0;padding:24px;background:#f5efe4;color:#1d1712}h1{font:600 28px Georgia}h2{font-size:15px;margin:0 0 8px}
.cards{display:flex;gap:12px;flex-wrap:wrap}.card{background:#fff;border-radius:14px;padding:16px 20px;min-width:150px}.card b{display:block;font:600 32px Georgia}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px;margin-top:20px}section{background:#fff;border-radius:14px;padding:16px;overflow:auto}
table{width:100%;border-collapse:collapse}td{padding:5px 6px;border-top:1px solid #eee;font-size:14px;vertical-align:top}td:last-child{text-align:right}
nav a{margin-right:12px;color:#1f3b2c}</style>
<h1>Painel da Agência Saruê</h1><nav>${[7, 30, 90].map(d => `<a href="?k=__K__&dias=${d}">${d} dias</a>`).join('')}</nav>
<p>Últimos ${dias} dias. Visitas contam cada página aberta. Nada aqui usa cookies ou guarda IP.</p>
<div class="cards"><div class="card"><b>${total('v')}</b>visitas</div><div class="card"><b>${total('c')}</b>cliques</div><div class="card"><b>${total('l')}</b>contatos pelo formulário</div></div>
<main>${tabela('Por dia', r.porDia, ['dia', 'v', 'c', 'l'])}${tabela('Páginas mais vistas', r.paginas, ['pagina', 'n'])}
${tabela('De onde vieram', r.origens, ['origem', 'n'])}${tabela('Cliques (WhatsApp, Instagram, botões)', r.cliques, ['rotulo', 'n'])}
${tabela('Vídeos mais assistidos', r.plays, ['rotulo', 'n'])}${tabela('Aparelho', r.aparelhos, ['aparelho', 'n'])}</main>
<main><section style="grid-column:1/-1"><h2>Contatos (diagnóstico e calendário)</h2><table><tr>${colsLead.map(c => `<td><b>${esc(c)}</b></td>`).join('')}</tr>
${leads.map(l => `<tr>${colsLead.map(c => `<td>${esc(l[c])}</td>`).join('')}</tr>`).join('')}</table></section></main></html>`;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.hostname.startsWith('www.')) { url.hostname = url.hostname.slice(4); return Response.redirect(url.href, 301); }
    const metricas = env.METRICAS.get(env.METRICAS.idFromName('sarue'));
    if (url.pathname === '/api/e' && req.method === 'POST') {
      let b; try { b = JSON.parse(await req.text()); } catch { return new Response('json', { status: 400 }); }
      if (!TIPOS.has(b.t)) return new Response('tipo', { status: 400 });
      const ua = req.headers.get('user-agent') || '';
      if (/bot|crawl|spider|preview|facebookexternalhit|whatsapp/i.test(ua)) return new Response(null, { status: 204 });
      // Hora de Brasília para o dia bater com o do Breno
      const dia = new Date(Date.now() - 3 * 36e5).toISOString().slice(0, 10);
      await metricas.registra({
        dia, tipo: b.t, pagina: corta(b.p, 80), rotulo: corta(b.l), origem: corta(b.o || 'direto', 60),
        aparelho: /mobi|android|iphone/i.test(ua) ? 'celular' : 'computador',
        dados: b.t === 'lead' ? corta(JSON.stringify(b.d || {}), 1500) : '',
      });
      return new Response(null, { status: 204 });
    }
    if (url.pathname === '/painel') {
      const k = url.searchParams.get('k');
      if (!env.PAINEL_CHAVE) return new Response('Painel sem chave: crie o segredo PAINEL_CHAVE no Cloudflare.', { status: 503 });
      if (k !== env.PAINEL_CHAVE) return new Response('Chave errada.', { status: 403 });
      const dias = Math.min(+url.searchParams.get('dias') || 30, 365);
      const html = painel(await metricas.resumo(dias), dias).replaceAll('__K__', encodeURIComponent(k));
      return new Response(html, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });
    }
    return env.ASSETS.fetch(req);
  },
};
