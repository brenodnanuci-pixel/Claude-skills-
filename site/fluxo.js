{ // bloco próprio: script.js já declara header/toggle no escopo global
// Navegação fluida: escalonamento, menu que some, seção ativa, cipó de progresso, contadores
const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;

// Cada .reveal entra depois do irmão anterior
document.querySelectorAll('.reveal').forEach(el => {
  const irmaos = [...el.parentElement.children].filter(c => c.classList.contains('reveal'));
  el.style.setProperty('--i', Math.min(irmaos.indexOf(el), 6));
});

// Abertura sai do DOM quando termina
const abertura = document.querySelector('.abertura');
if (abertura) abertura.addEventListener('animationend', e => { if (e.animationName === 'abre') abertura.remove(); });

// Menu some ao descer e volta ao subir; cipó acompanha a leitura
const header = document.querySelector('.site-header');
const cipo = document.querySelector('.cipo');
let ultimoY = 0, pedido = false;
addEventListener('scroll', () => {
  if (pedido) return; pedido = true;
  requestAnimationFrame(() => {
    const y = scrollY, max = document.documentElement.scrollHeight - innerHeight;
    if (!header.classList.contains('menu-open')) header.classList.toggle('escondido', y > 300 && y > ultimoY);
    if (cipo) cipo.style.transform = `scaleX(${max > 0 ? y / max : 0})`;
    ultimoY = y; pedido = false;
  });
}, { passive: true });

// Item do menu acende na seção em que a pessoa está
const links = [...document.querySelectorAll('.site-header nav a[href^="#"]')];
const alvo = new IntersectionObserver(entradas => entradas.forEach(e => {
  if (!e.isIntersecting) return;
  links.forEach(a => a.setAttribute('aria-current', String(a.getAttribute('href') === '#' + e.target.id)));
}), { rootMargin: '-45% 0px -50% 0px' });
links.forEach(a => { const s = document.querySelector(a.getAttribute('href')); if (s) alvo.observe(s); });

// Números sobem quando aparecem
const formata = n => n.toLocaleString('pt-BR');
const conta = new IntersectionObserver(entradas => entradas.forEach(e => {
  if (!e.isIntersecting) return;
  conta.unobserve(e.target);
  const el = e.target, fim = +el.dataset.count, sufixo = el.dataset.suffix || '';
  if (calmo) return;
  const t0 = performance.now(), dur = 1400;
  const passo = t => {
    const p = Math.min((t - t0) / dur, 1), v = Math.round(fim * (1 - Math.pow(1 - p, 3)));
    el.textContent = formata(v) + sufixo;
    if (p < 1) requestAnimationFrame(passo);
  };
  requestAnimationFrame(passo);
}), { threshold: .6 });
document.querySelectorAll('[data-count]').forEach(el => conta.observe(el));

// Clientes em esteira: duplica a lista para o laço não ter emenda
const lista = document.querySelector('.clients-list');
if (lista && !calmo) {
  lista.insertAdjacentHTML('beforeend', [...lista.children].map(li => li.outerHTML.replace('<li', '<li aria-hidden="true"')).join(''));
  lista.classList.add('esteira');
  const trilho = document.createElement('div'); trilho.className = 'clients-trilho';
  lista.before(trilho); trilho.append(lista);
}
}
