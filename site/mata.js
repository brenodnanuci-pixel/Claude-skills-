// Parallax das folhas do hero e recado do saruê conforme a hora
const camadas = document.querySelectorAll('.mata-layer');
if (camadas.length && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  let tick = false;
  addEventListener('scroll', () => {
    if (tick) return; tick = true;
    requestAnimationFrame(() => {
      const y = Math.min(scrollY, 900);
      camadas.forEach(el => { const d = +el.dataset.depth; el.style.translate = `${(el.dataset.side === 'r' ? 1 : -1) * y * d}px ${y * d * .6}px`; });
      tick = false;
    });
  }, { passive: true });
}
const recado = document.querySelector('[data-recado]');
if (recado) {
  const h = new Date().getHours();
  recado.textContent = h >= 6 && h < 18
    ? 'Bom dia! O saruê tá dormindo, mas a gente tá aqui.'
    : 'Hora do saruê. Manda sua ideia que a gente responde rapidinho.';
}
