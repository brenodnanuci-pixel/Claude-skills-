// Agência Saruê: navegação fluida, sem dependências
const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
const raiz = document.documentElement;

// Abertura só na primeira visita da sessão
try { if (sessionStorage.getItem('sarue-visitou')) raiz.classList.add('ja-visitou'); sessionStorage.setItem('sarue-visitou', '1'); } catch (e) {}
const abertura = document.querySelector('.abertura');
abertura?.addEventListener('animationend', e => { if (e.animationName === 'sobeCortina') abertura.remove(); });

// Saudação e recado conforme a hora (ideia da Huge, com o saruê noturno)
const h = new Date().getHours();
const saudacao = document.querySelector('[data-saudacao]');
if (saudacao) saudacao.textContent = (h < 5 || h >= 19 ? 'Boa noite. Hora do saruê.' : h < 12 ? 'Bom dia.' : 'Boa tarde.') + ' Agência criativa de Ubatuba, Mata Atlântica.';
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

// Menu acende na seção atual
const links = [...document.querySelectorAll('.menu a')];
const secao = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) links.forEach(a => a.setAttribute('aria-current', String(a.getAttribute('href') === '#' + e.target.id)));
}), { rootMargin: '-45% 0px -50% 0px' });
links.forEach(a => { const s = document.querySelector(a.getAttribute('href')); if (s) secao.observe(s); });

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
document.querySelectorAll('.faixa-trilho, .esteira-trilho').forEach(t => {
  t.insertAdjacentHTML('beforeend', [...t.children].map(c => c.outerHTML.replace(/^<(\w+)/, '<$1 aria-hidden="true"')).join(''));
});

// Prévia da imagem seguindo o mouse na lista de trabalhos
const previa = document.querySelector('.previa');
if (previa && matchMedia('(hover: hover)').matches) {
  document.querySelectorAll('.lista-trabalhos [data-img]').forEach(a => {
    a.addEventListener('mouseenter', () => { previa.src = a.dataset.img; previa.classList.add('on'); });
    a.addEventListener('mouseleave', () => previa.classList.remove('on'));
    a.addEventListener('mousemove', e => { previa.style.left = e.clientX + 'px'; previa.style.top = e.clientY + 'px'; });
  });
}
