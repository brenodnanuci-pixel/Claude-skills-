const header=document.querySelector('.site-header');const toggle=document.querySelector('.menu-toggle');toggle?.addEventListener('click',()=>{const open=header.classList.toggle('menu-open');toggle.setAttribute('aria-expanded',String(open))});document.querySelectorAll('.site-header nav a').forEach(a=>a.addEventListener('click',()=>{header.classList.remove('menu-open');toggle?.setAttribute('aria-expanded','false')}));
const observer=new IntersectionObserver((entries)=>{entries.forEach((entry)=>{if(entry.isIntersecting){entry.target.classList.add('visible');observer.unobserve(entry.target)}})},{threshold:.12});document.querySelectorAll('.reveal').forEach(el=>observer.observe(el));

const casePanels = [...document.querySelectorAll('.arua-panel')];
const caseGallery = document.querySelector('.arua-gallery');
const casePosition = document.querySelector('#case-position');
const caseProof = document.querySelector('.arua-proof-link');
let activeCasePanel = 0;

function activateCasePanel(index) {
  activeCasePanel = (index + casePanels.length) % casePanels.length;
  casePanels.forEach((panel, panelIndex) => {
    const selected = panelIndex === activeCasePanel;
    panel.classList.toggle('active', selected);
    panel.setAttribute('aria-pressed', String(selected));
  });
  casePosition.textContent = String(activeCasePanel + 1).padStart(2, '0') + ' / 04';
  const image = casePanels[activeCasePanel].querySelector('img');
  caseProof.hidden = !image;
  if (image) caseProof.href = image.getAttribute('src');
}

casePanels.forEach((panel, index) => {
  panel.addEventListener('pointerenter', event => {
    if (event.pointerType === 'mouse') activateCasePanel(index);
  });
  panel.addEventListener('click', () => activateCasePanel(index));
  panel.addEventListener('focus', () => activateCasePanel(index));
});

document.querySelectorAll('[data-case-step]').forEach(button => {
  button.addEventListener('click', () => {
    activateCasePanel(activeCasePanel + Number(button.dataset.caseStep));
  });
});

caseGallery.addEventListener('keydown', event => {
  if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
  event.preventDefault();
  const index = event.key === 'Home' ? 0 : event.key === 'End' ? casePanels.length - 1 : activeCasePanel + (event.key === 'ArrowRight' ? 1 : -1);
  activateCasePanel(index);
  casePanels[activeCasePanel].focus();
});

if (matchMedia('(hover: none)').matches) {
  document.querySelector('.case-hint').textContent = 'Toque nos painéis para explorar.';
}
