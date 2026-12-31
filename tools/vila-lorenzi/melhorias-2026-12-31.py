"""Aplica as melhorias de 31/12 no index.html passado como argumento. Falha se algum trecho mudou."""
import sys
from urllib.parse import quote
f=sys.argv[1]; t=open(f,encoding='utf-8').read()
def sub(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:80]); t=t.replace(a,b)
def zap(m): return 'href="https://wa.me/5512997925445?text='+quote(m,safe='')+'"'
Z='href="https://wa.me/5512997925445"'
R=' target="_blank" rel="noopener"'
sub(f'<a class="btn" {Z}{R}>Tirar dúvidas', f'<a class="btn" {zap("Olá! Vi a parte da praia no site da Vila Lorenzi e tenho uma dúvida.")}{R}>Tirar dúvidas')
sub(f'<a class="btn" {Z}{R}>Falar no', f'<a class="btn" {zap("Olá! Vi o contato no site da Vila Lorenzi e quero uma informação.")}{R}>Falar no')
sub(f'<a class="zap" {Z}', f'<a class="zap" {zap("Olá! Estou no site da Vila Lorenzi e quero uma informação.")}')
sub('<a href="#cidade">A cidade</a>\n','<a href="#cidade">A cidade</a>\n      <a href="#como-chegar">Como chegar</a>\n')
sub('<section class="sec" id="contato">','''<section class="sec" id="como-chegar">
  <div class="w dois" style="align-items:start">
    <div>
    <p class="rot">Como chegar</p>
    <h2>O caminho até a Vila</h2>
    <svg class="onda" viewBox="0 0 96 10" aria-hidden="true"><path d="M1 5q6-7 12 0t12 0 12 0 12 0 12 0 12 0 12 0 10 0"/></svg>
    <p><strong>De São Paulo e do Vale do Paraíba:</strong> pela Rodovia Oswaldo Cruz, que desce a serra de Taubaté até Ubatuba, ou pela Tamoios até Caraguatatuba e depois pela Rio-Santos.</p>
    <p><strong>Do Rio de Janeiro:</strong> pela Rio-Santos, passando por Paraty.</p>
    <p><strong>De ônibus:</strong> a rodoviária fica a 2,5 km da Vila.</p>
    <a class="btn" href="https://www.google.com/maps/dir/?api=1&amp;destination=Vila+Lorenzi%2C+Rua+Perequ%C3%AA+A%C3%A7u%2C+73%2C+Ubatuba" target="_blank" rel="noopener">Traçar rota no Google Maps</a>
    </div>
    <div>
    <h3 style="margin-bottom:14px">Taxa ambiental para veículos</h3>
    <p>Ubatuba cobra a Taxa de Preservação Ambiental (TPA) por diária do veículo. As câmeras leem a placa nos acessos à cidade, e você não precisa parar.</p>
    <ul class="dist" style="margin-bottom:20px">
      <li>Automóvel de passeio <span>R$ 14,58</span></li>
      <li>Utilitário <span>R$ 21,87</span></li>
      <li>Moto <span>R$ 3,91</span></li>
    </ul>
    <p>Valores a partir de 1º de janeiro de 2027, do <a href="https://www.ubatuba.sp.gov.br/diario-oficial/01a251eb-923c-7336-8eeb-7018f36de548/download" target="_blank" rel="noopener">Decreto 9.247/2026</a>. Isenções e pagamento ficam no <a href="https://www.ubatuba.sp.gov.br/tpa/" target="_blank" rel="noopener">portal da Prefeitura</a>.</p>
    </div>
  </div>
</section>

<section class="sec cinza" id="contato">''')
# tropeços vistos na revisão em 390 e 1366 px
sub('@media(max-width:1240px)','@media(max-width:1400px)')
sub('margin:18px auto 28px;max-width:40ch}','margin:18px auto 28px;max-width:40ch;text-wrap:balance}')
sub('address{font-style:normal;margin-bottom:24px}','address{font-style:normal;margin-bottom:24px}\naddress a{display:inline-block;padding-block:9px}')
sub('grid-auto-rows:170px}','grid-auto-rows:170px;grid-auto-flow:dense}')
sub('\n.zap svg{','\n.zap[hidden]{display:none}\n.zap svg{')
sub("form.addEventListener('submit'","// o botão flutuante cobria o \"Consultar\" no celular\nnew IntersectionObserver(([e]) => { document.querySelector('.zap').hidden = e.isIntersecting; }).observe(form);\nform.addEventListener('submit'")
open(f,'w',encoding='utf-8',newline='\n').write(t)
