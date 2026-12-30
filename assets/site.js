(function(){
var WA='525553513925',W3F='40337e2a-322a-47a2-91eb-873abf2c7eee';
var C={'Arena':'#cdb48e','Azul Cielo':'#8ec5e8','Azul Marino':'#1f2a44','Azul Marino Oscuro':'#141b2e','Azul Plumbago':'#7d93b5','Azul Rey':'#2443b5','Azul Turquesa':'#1aa3b5','Beige':'#d9c4a3','Blanco':'#ffffff','Café':'#5b3a26','Camel':'#b88a52','Canario':'#f7dc2e','Chocolate':'#4a2c1d','Cielo':'#a7d3ee','Creme Brulee':'#e6c99a','Fiusha':'#e0218a','Fiusha Claro':'#f06bb0','Fiusha Intenso':'#d10f7a','Fresa':'#e23a5b','Grey':'#9b9da2','Gris Oxford':'#4a4c52','Gris Perla':'#c9cacd','Hot Pink':'#ff3fa4','Hueso':'#efe8d8','Jaspe Claro':'#c4c4c2','Jaspe Oscuro':'#55565a','Jaspe Oxford':'#6b6c6f','Kelly':'#2a9a3e','Lila':'#b79ad6','Magenta':'#c2187a','Menta':'#9fe0c4','Militar':'#4b5320','Moka':'#7a5a45','Mostaza':'#d4a12a','Naranja':'#f07a1e','Naranja Neón':'#ff6a1a','Negro':'#151515','Nude':'#e2bfa3','Palo de Rosa':'#e7b3b8','Pastel Green':'#b9e3b0','Pizarra':'#5a6470','Rojo':'#c4202c','Rosa Baby':'#f6c6d6','Rosa Mexicano':'#e4007c','Rust':'#a2482a','Turquesa':'#1fb3b0','Verde Bandera':'#127a3b','Verde Botella':'#0f4630','Verde Cemento':'#8a8f86','Verde Esmeralda':'#0f8a5f','Verde Jade':'#1f9e7a','Verde Kelly':'#2a9a3e','Verde Sage':'#9caf88','Vino':'#6b1a2b','Amarillo':'#f2c230'};
var $=function(i){return document.getElementById(i)};
var esc=function(s){return String(s).replace(/[&<>"']/g,function(c){return '&#'+c.charCodeAt(0)+';'})};
var cart=[];try{cart=JSON.parse(localStorage.getItem('beitex_cotizacion')||'[]')}catch(e){}
function toast(m){var t=$('toast');t.textContent=m;t.classList.add('on');clearTimeout(toast.h);toast.h=setTimeout(function(){t.classList.remove('on')},1800)}
function drawLines(){$('lines').innerHTML=cart.length?cart.map(function(l,i){return '<div class="line"><i style="background:'+(C[l.color]||'#ddd')+'"></i><span><b>'+esc(l.n)+'</b><small>'+esc(l.color)+' · '+esc(l.qty)+' · '+esc(l.pres)+'</small></span><button class="x" data-del="'+i+'" aria-label="Quitar '+esc(l.n)+'">Quitar</button></div>'}).join(''):'<p class="note">Tu lista está vacía. Agrega telas desde el catálogo.</p>'}
function save(){try{localStorage.setItem('beitex_cotizacion',JSON.stringify(cart))}catch(e){}$('count').textContent=cart.length;drawLines()}
function add(n,u,color,pres,qty){cart.push({n:n,color:color||'Color por elegir',pres:pres||('Por '+u),qty:qty||1});save();toast(n+' agregada a tu cotización')}
function openWA(txt){var a=document.createElement('a');a.href='https://wa.me/'+WA+'?text='+encodeURIComponent(txt);a.target='_blank';a.rel='noopener';document.body.appendChild(a);a.click();a.remove()}
function setD(o){$('drawer').classList.toggle('open',o);$('drawer').setAttribute('aria-hidden',!o)}
/* catálogo */
var cat=$('cat'),filter='all';
function filterCat(f){if(!cat)return;filter=f;var q=(($('q')||{}).value||'').toLowerCase(),n=0;
 cat.querySelectorAll('.card').forEach(function(c){var ok=(f==='all'||(' '+c.dataset.tags+' ').indexOf(' '+f+' ')>-1||c.dataset.unit===f)&&(!q||c.dataset.search.indexOf(q)>-1);c.hidden=!ok;if(ok)n++});
 $('cnt').textContent=n+(n===1?' tela':' telas');$('none').hidden=!!n;
 document.querySelectorAll('[data-f]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.f===f)})}
document.addEventListener('click',function(e){var el=e.target.closest('[data-add],[data-f],[data-wa],[data-col],[data-del]');if(!el)return;
 if(el.dataset.add){add(el.dataset.add,el.dataset.unit)}
 else if(el.dataset.f){filterCat(el.dataset.f);if(history.replaceState)history.replaceState(null,'',el.dataset.f==='all'?location.pathname:'#'+el.dataset.f)}
 else if(el.dataset.wa){e.preventDefault();openWA(el.dataset.wa)}
 else if(el.dataset.col){document.querySelectorAll('.col').forEach(function(c){c.setAttribute('aria-pressed',c===el)});$('selN').textContent=el.dataset.col;$('selI').style.background=C[el.dataset.col]||'#ddd'}
 else if(el.dataset.del){cart.splice(+el.dataset.del,1);save()}});
document.addEventListener('input',function(e){if(e.target.id==='q')filterCat(filter)});
function nm(c){return c.dataset.name.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
function sortCat(m){if(!cat)return;var a=[].slice.call(cat.querySelectorAll('.card'));a.sort(function(x,y){var p=(+x.dataset.price)-(+y.dataset.price),n=nm(x).localeCompare(nm(y),'es');if(m==='za')return -n;if(m==='pa')return p||n;if(m==='pd')return -p||n;return n});a.forEach(function(c){cat.appendChild(c)})}
document.addEventListener('change',function(e){if(e.target.id==='sort')sortCat(e.target.value)});
document.addEventListener('change',function(e){if(e.target.name==='requiere_envio')$('cpWrap').hidden=e.target.value!=='Si'});
document.addEventListener('submit',function(e){var f=e.target;
 if(f.id==='hs'){if(cat){e.preventDefault();$('q').value=$('hq').value;filterCat('all')}return}
 e.preventDefault();
 if(f.id==='pform'){var col=document.querySelector('.col[aria-pressed=true]');if(!col){toast('Elige un color para agregarla a tu cotización');var cs=$('cols');if(cs){cs.classList.add('need');setTimeout(function(){cs.classList.remove('need')},1600);$('colores').scrollIntoView({behavior:'smooth',block:'center'})}return}add(f.dataset.n,f.dataset.unit,col.dataset.col,$('pPres').value,$('pQty').value)}
 if(f.id==='qform'){if(!cart.length){toast('Agrega al menos una tela a tu cotización');return}
  if(cart.some(function(l){return !l.color||l.color==='Color por elegir'})){toast('Cada tela necesita un color. Quita la que no tiene y agrégala desde su ficha.');return}
  var g=function(n){var el=f.querySelector('[name="'+n+'"]');return el?el.value.trim():''};
  var nombre=g('cn'),correo=g('ce'),tel=g('ct')||'No proporcionado',notas=g('co'),cp=g('cp_envio');
  var fact=(f.querySelector('input[name="factura"]:checked')||{}).value||'No';
  var env=(f.querySelector('input[name="requiere_envio"]:checked')||{}).value||'No';
  if(!nombre||!correo){toast('Escribe tu nombre y correo');return}
  var envio=env==='Si'?('Si'+(cp?' - CP: '+cp:' (sin CP)')):'No requiere envio';
  var lista=cart.map(function(l){return l.n+' | '+l.color+' | '+l.qty+' ('+l.pres.toLowerCase()+')'});
  var waTxt='Hola, soy '+nombre+'. Quiero cotizar:\n'+lista.map(function(x){return '- '+x}).join('\n')+'\nFactura: '+fact+'\nEnvío: '+envio+(notas?'\nNotas: '+notas:'');
  var waWin=window.open('https://wa.me/'+WA+'?text='+encodeURIComponent(waTxt),'_blank');if(waWin)try{waWin.opener=null}catch(_){}
  var btn=f.querySelector('[type=submit]');btn.disabled=true;btn.textContent='Enviando...';
  var fallback=function(){btn.disabled=false;btn.textContent='Enviar cotización';var body='Nombre: '+nombre+'\nCorreo: '+correo+'\nTelefono: '+tel+'\nFactura: '+fact+'\nEnvio: '+envio+'\n\nProductos:\n'+lista.join('\n')+(notas?'\n\nNotas: '+notas:'');location.href='mailto:ventas@textilesbeitex.mx?subject='+encodeURIComponent('Cotizacion - '+nombre)+'&body='+encodeURIComponent(body)};
  fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify({access_key:W3F,subject:'Cotizacion Beitex - '+nombre,from_name:'Textiles Beitex Web',replyto:correo,Nombre:nombre,Correo:correo,Telefono:tel,Factura:fact==='Si'?'Si requiere factura':'No requiere factura',Envio:envio,Productos:lista.join(' | '),Notas:notas||'Sin notas'})})
  .then(function(r){return r.json()}).then(function(d){if(d.success){cart=[];save();f.reset();$('cpWrap').hidden=true;btn.disabled=false;btn.textContent='Enviar cotización';$('lines').innerHTML='<p class="extra">¡Cotización enviada! Gracias '+esc(nombre)+', te responderemos a '+esc(correo)+' en menos de 24 horas.</p>'}else fallback()}).catch(fallback)}
 if(f.id==='cform'){var v=function(n){return (f.querySelector('[name="'+n+'"]').value||'').trim()};var nombre=v('nombre'),correo=v('email'),tel=v('tel'),cp=v('cp'),msg=v('msg');if(!nombre||!correo){toast('Escribe tu nombre y correo');return}
  var b=f.querySelector('[type=submit]');b.disabled=true;b.textContent='Enviando...';
  var fb=function(){b.disabled=false;b.textContent='Enviar mensaje';location.href='mailto:ventas@textilesbeitex.mx?subject='+encodeURIComponent('Contacto - '+nombre)+'&body='+encodeURIComponent('Nombre: '+nombre+'\nCorreo: '+correo+'\nTelefono: '+tel+'\nCodigo postal: '+cp+'\n\n'+msg)};
  fetch('https://formspree.io/f/mzdweadd',{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify({nombre:nombre,email:correo,telefono:tel,codigo_postal:cp,mensaje:msg,_subject:'Contacto Beitex - '+nombre,_replyto:correo})}).then(function(r){if(r.ok){f.innerHTML='<h3 style="margin:0">¡Mensaje enviado!</h3><p>Gracias '+esc(nombre)+', te respondemos a '+esc(correo)+' en menos de 24 horas.</p>'}else fb()}).catch(fb)}});

var cwa=$('cWA');if(cwa)cwa.onclick=function(){var f=$('cform');var v=function(n){return (f.querySelector('[name="'+n+'"]').value||'').trim()};openWA('Hola, soy '+(v('nombre')||'cliente')+'. Busco: '+(v('msg')||'telas')+(v('cp')?'. Código postal: '+v('cp'):''))};
[].forEach.call(document.querySelectorAll('[data-carousel]'),function(c){var t=c.querySelector('.ctrack');var step=function(d){var card=t.firstElementChild;var w=card?card.getBoundingClientRect().width+18:300;if(d>0&&t.scrollLeft+t.clientWidth>=t.scrollWidth-4)t.scrollTo({left:0,behavior:'smooth'});else t.scrollBy({left:d*w,behavior:'smooth'})};c.querySelector('.prev').onclick=function(){step(-1)};c.querySelector('.next').onclick=function(){step(1)};var paused=false;c.addEventListener('mouseenter',function(){paused=true});c.addEventListener('mouseleave',function(){paused=false});c.addEventListener('focusin',function(){paused=true});c.addEventListener('touchstart',function(){paused=true},{passive:true});if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches))setInterval(function(){if(!paused&&!document.hidden)step(1)},4000)});
$('cartBtn').onclick=function(){setD(true)};$('closeD').onclick=$('shade').onclick=function(){setD(false)};
addEventListener('keydown',function(e){if(e.key==='Escape')setD(false)});
$('menuBtn').onclick=function(){var o=$('nav').classList.toggle('open');$('menuBtn').setAttribute('aria-expanded',o)};
document.querySelectorAll('.yr').forEach(function(y){y.textContent=new Date().getFullYear()});
save();
if(cat){var qs=new URLSearchParams(location.search).get('q');if(qs){$('q').value=qs}var h=location.hash.slice(1);filterCat(document.querySelector('[data-f="'+h+'"]')?h:'all')}
})();
(function(){
if(!('IntersectionObserver' in window)||(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches))return;
var S='.hcontent>*,.pagehead .wrap>*,section .wrap>*,.grid>*,.ctrack>*,.uses>*,.steps>*,.facts>*,.visit>*,.revs>*,.prod>*,.cols>*,.pbox>*,.specs tr,.cattop,.seochips,footer .cols4>*';
var c=[].slice.call(document.querySelectorAll(S)).filter(function(e){return !e.closest('.side,header,.drawer')&&!e.matches('.side,script,style,.grid,.ctrack,.carousel,.uses,.steps,.facts,.visit,.revs,.catlay')&&!e.querySelector('.card,.specs')});
if(!c.length)return;
c.forEach(function(e){e.classList.add('rv')});
var io=new IntersectionObserver(function(en){
  var v=en.filter(function(x){return x.isIntersecting}).map(function(x){return x.target});
  v.sort(function(a,b){var r=a.getBoundingClientRect(),s=b.getBoundingClientRect();return (r.top-s.top)||(r.left-s.left)});
  v.forEach(function(e,i){e.style.transitionDelay=Math.min(i*70,420)+'ms';e.classList.add('in');io.unobserve(e);
    setTimeout(function(){e.style.transitionDelay=''},1200)});
},{rootMargin:'0px 0px -8% 0px',threshold:.08});
c.forEach(function(e){io.observe(e)});
})();

/* Cuadros de la ficha: llevan al cotizador de la misma tela */
(function(){document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.pbox a[data-pres]');if(!a)return;var s=document.getElementById('pPres'),q=document.getElementById('pQty'),t=document.getElementById('colores');if(!t)return;e.preventDefault();if(s)s.selectedIndex=+a.dataset.pres||0;if(q){if(a.dataset.qty)q.value=a.dataset.qty;else if(a.dataset.pres==='1')q.value=1}t.scrollIntoView({behavior:'smooth',block:'center'})})})();
