// Agência Saruê: navegação fluida, sem dependências
const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
const raiz = document.documentElement;

// Abertura só na primeira visita da sessão
try { if (sessionStorage.getItem('sarue-visitou')) raiz.classList.add('ja-visitou'); sessionStorage.setItem('sarue-visitou', '1'); } catch (e) {}
const abertura = document.querySelector('.abertura');
abertura?.addEventListener('animationend', e => { if (e.animationName === 'sobeCortina') abertura.remove(); });

// Saudação e recado conforme a hora (ideia da Huge, com o saruê noturno)
const h = new Date().getHours();
const recado = document.querySelector('[data-recado]');
if (recado) recado.textContent = h >= 6 && h < 19 ? 'Bom dia! O saruê tá dormindo, mas a gente tá aqui.' : 'Hora do saruê. Manda sua ideia que a gente responde rapidinho.';
document.querySelectorAll('[data-ano]').forEach(el => el.textContent = new Date().getFullYear());

// Revelação escalonada ao rolar
document.querySelectorAll('.surge').forEach(el => {
  const irmaos = [...el.parentElement.children].filter(c => c.classList.contains('surge'));
  el.style.setProperty('--d', Math.min(irmaos.indexOf(el), 6));
});
const revela = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visivel'); revela.unobserve(e.target); } }), { threshold: .15, rootMargin: '0px 0px -8% 0px' });
document.querySelectorAll('.surge').forEach(el => revela.observe(el));

// Topo some ao descer, volta ao subir; cipó de progresso; parallax das folhas e telas
const topo = document.querySelector('.topo'), cipo = document.querySelector('.cipo');
const camadas = calmo ? [] : [...document.querySelectorAll('[data-depth]')];
let ultimoY = 0, pedido = false;
function quadro() {
  const y = scrollY, max = raiz.scrollHeight - innerHeight;
  if (!topo.classList.contains('aberto')) topo.classList.toggle('escondido', y > 400 && y > ultimoY);
  cipo.style.transform = `scaleX(${max > 0 ? y / max : 0})`;
  camadas.forEach(el => {
    const d = +el.dataset.depth, r = el.getBoundingClientRect(), centro = r.top + r.height / 2 - innerHeight / 2;
    el.style.translate = el.classList.contains('folha') ? `${(el.dataset.side ? 1 : -1) * y * d}px ${y * d * .5}px` : `0 ${centro * d}px`;
  });
  ultimoY = y; pedido = false;
}
addEventListener('scroll', () => { if (!pedido) { pedido = true; requestAnimationFrame(quadro); } }, { passive: true });

// Menu acende na página atual
const links = [...document.querySelectorAll('.menu a')];
links.forEach(a => { if (location.pathname.startsWith(a.getAttribute('href'))) a.setAttribute('aria-current', 'page'); });

// Menu do celular em tela cheia
const botao = document.querySelector('.abre-menu');
botao.addEventListener('click', () => { const aberto = topo.classList.toggle('aberto'); botao.setAttribute('aria-expanded', String(aberto)); botao.setAttribute('aria-label', aberto ? 'Fechar menu' : 'Abrir menu'); });
links.forEach(a => a.addEventListener('click', () => { topo.classList.remove('aberto'); botao.setAttribute('aria-expanded', 'false'); }));

// Números do case sobem quando aparecem
const conta = new IntersectionObserver(es => es.forEach(e => {
  if (!e.isIntersecting) return;
  conta.unobserve(e.target);
  if (calmo) return;
  const el = e.target, fim = +el.dataset.count, dec = +(el.dataset.dec || 0), t0 = performance.now();
  const passo = t => {
    const p = Math.min((t - t0) / 1600, 1), v = fim * (1 - Math.pow(1 - p, 3));
    el.textContent = v.toLocaleString('pt-BR', { minimumFractionDigits: dec, maximumFractionDigits: dec });
    if (p < 1) requestAnimationFrame(passo);
  };
  requestAnimationFrame(passo);
}), { threshold: .6 });
document.querySelectorAll('[data-count]').forEach(el => conta.observe(el));

// Esteiras: duplica o conteúdo para o laço não ter emenda
document.querySelectorAll('.faixa-trilho').forEach(t => {
  t.insertAdjacentHTML('beforeend', [...t.children].map(c => c.outerHTML.replace(/^<(\w+)/, '<$1 aria-hidden="true"')).join(''));
});

// Métricas próprias (worker.js): visitas, cliques e plays, sem cookies
const origem = (() => {
  const u = new URLSearchParams(location.search).get('utm_source');
  if (u) return u;
  try { const r = new URL(document.referrer).hostname; return r && r !== location.hostname ? r.replace(/^www\./, '') : 'direto'; } catch (e) { return 'direto'; }
})();
const envia = (t, l, d) => { try { navigator.sendBeacon('/api/e', JSON.stringify({ t, p: location.pathname, l, o: origem, d })); } catch (e) {} };
envia('visita');
document.addEventListener('click', e => {
  const a = e.target.closest('a, button.btn');
  if (!a || a.closest('.reel')) return;
  const href = a.getAttribute('href') || '';
  const tipo = href.includes('wa.me') ? 'WhatsApp' : href.includes('instagram.com') ? 'Instagram' : '';
  const rotulo = a.dataset.rotulo || [tipo, a.textContent.trim().replace(/\s+/g, ' ').slice(0, 40)].filter(Boolean).join(' · ');
  if (tipo || a.dataset.rotulo || a.classList.contains('btn')) envia('clique', rotulo);
});

// Portfólio: o Reel se mexe no hover (computador) ou quando aparece na tela (celular)
const toca = b => {
  if (calmo) return;
  let v = b.querySelector('video');
  if (!v) { v = Object.assign(document.createElement('video'), { muted: true, loop: true, playsInline: true, src: b.dataset.loop }); v.setAttribute('aria-hidden', 'true'); b.prepend(v); }
  v.play().catch(() => {});
};
const para = b => b.querySelector('video')?.pause();
const cards = [...document.querySelectorAll('.reel[data-loop]')];
if (matchMedia('(hover: hover)').matches) {
  cards.forEach(b => { b.addEventListener('mouseenter', () => toca(b)); b.addEventListener('mouseleave', () => para(b)); });
} else {
  const vis = new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? toca(e.target) : para(e.target)), { threshold: .6 });
  cards.forEach(b => vis.observe(b));
}

// Calculadoras dos guias: quanto a plataforma leva por mês e por ano
const CONTAS = { booking: d => d.valor * d.reservas * d.taxa / 100, delivery: d => d.valor * d.pedidos * d.taxa / 100 };
const reais = v => v.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL', maximumFractionDigits: 0 });
document.querySelectorAll('[data-calc]').forEach(f => {
  const calc = () => {
    const d = Object.fromEntries([...f.querySelectorAll('input')].map(i => [i.name, Math.max(0, +i.value || 0)]));
    const mes = CONTAS[f.dataset.calc](d);
    f.querySelector('[data-saida="mes"]').textContent = reais(mes);
    f.querySelector('[data-saida="ano"]').textContent = reais(mes * 12);
  };
  f.addEventListener('input', calc);
  f.addEventListener('submit', e => e.preventDefault());
  calc();
});

// Calendário: qual é a próxima data (a tabela aberta é a de 2027)
const agenda = document.querySelector('.calendario');
if (agenda) {
  const hoje = new Date(); hoje.setHours(0, 0, 0, 0);
  for (const tr of document.querySelectorAll('.calendario tbody tr')) {
    const m = tr.cells[0].querySelector('b').textContent.match(/^(\d\d)\/(\d\d)$/);
    if (!m) continue;
    const dias = Math.round((new Date(2027, m[2] - 1, +m[1]) - hoje) / 864e5);
    if (dias < 0) continue;
    const p = document.createElement('p'); p.className = 'proxima';
    p.textContent = `Próxima data: ${tr.cells[1].querySelector('strong').textContent}, ${dias ? `daqui a ${dias} dia${dias > 1 ? 's' : ''}` : 'é hoje'}.`;
    agenda.prepend(p); break;
  }
}

// Filtros
const filtros = [...document.querySelectorAll('.filtros button')];
filtros.forEach(f => f.addEventListener('click', () => {
  filtros.forEach(o => o.setAttribute('aria-pressed', String(o === f)));
  document.querySelectorAll('.grade-reels li').forEach(li => li.hidden = !!f.dataset.filtro && !li.dataset.cat.split(' ').includes(f.dataset.filtro));
  envia('clique', 'Filtro · ' + f.textContent.trim());
}));

// /portfolio/?filtro=turismo já abre filtrado (depois do rastreio, para não contar como clique)
const filtroPedido = new URLSearchParams(location.search).get('filtro');
if (filtroPedido) filtros.find(f => f.dataset.filtro === filtroPedido)?.click();

// Player com som em tela cheia (dialog nativo: Esc fecha, foco volta ao card)
const player = document.querySelector('.player'), pv = player?.querySelector('video');
document.querySelectorAll('.reel[data-video]').forEach(b => b.addEventListener('click', () => {
  pv.src = b.dataset.video; pv.poster = b.querySelector('img')?.src || ''; player.showModal(); pv.play().catch(() => {});
  envia('play', b.getAttribute('aria-label').replace('Assistir: ', ''));
}));
player?.querySelector('.fecha').addEventListener('click', () => player.close());
player?.addEventListener('click', e => { if (e.target === player) player.close(); });
player?.addEventListener('close', () => { pv.pause(); pv.removeAttribute('src'); pv.load(); });

// Formulários (diagnóstico e calendário): guarda o contato e segue para o WhatsApp ou libera o conteúdo
document.querySelectorAll('form[data-lead]').forEach(f => f.addEventListener('submit', e => {
  e.preventDefault();
  const d = Object.fromEntries(new FormData(f));
  envia('lead', f.dataset.lead, d);
  if (f.dataset.lead === 'diagnostico') {
    const txt = `Olá! Quero o diagnóstico gratuito da Saruê.\nNome: ${d.nome}\nNegócio: ${d.negocio} (${d.tipo})\nCidade: ${d.cidade}\nInstagram: ${d.instagram}\nMaior desafio: ${d.desafio}`;
    location.href = 'https://wa.me/5512991152935?text=' + encodeURIComponent(txt);
  } else {
    document.querySelector('[data-liberado]')?.removeAttribute('hidden');
    f.hidden = true;
    document.querySelector('[data-liberado]')?.scrollIntoView({ behavior: calmo ? 'auto' : 'smooth' });
  }
}));
