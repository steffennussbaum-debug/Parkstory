# prodtabs2_patch.py in.html out.html
# Product details stay closed until a product card or link is used, and then only that product opens.
# The tabs listen on window (capture), so they run before the page's chapter-view link handling.
import re, sys
src, dst = sys.argv[1:3]
h = open(src, encoding='utf-8').read()
JS = r'''<script id="prodtabs-js">(function(){
 var cards=[].slice.call(document.querySelectorAll('#products .pg-card')),panels=[].slice.call(document.querySelectorAll('.pg-panel'));if(!cards.length||!panels.length)return;
 function off(){var hx=document.querySelector('.hx');if(hx&&getComputedStyle(hx).display!=='none')return hx.offsetHeight;var t=document.querySelector('.hr-tab');return t&&getComputedStyle(t).display!=='none'?t.offsetHeight:0}
 function show(k){panels.forEach(function(p){p.hidden=p.dataset.prod!==k});
  cards.forEach(function(c){var on=c.dataset.prod===k;c.classList.toggle('on',on);c.setAttribute('aria-selected',on);c.setAttribute('aria-expanded',on)});
  setTimeout(function(){dispatchEvent(new Event('resize'))},30)}
 function jump(el){requestAnimationFrame(function(){scrollTo({top:el.getBoundingClientRect().top+scrollY-off()-8,behavior:'instant'})})}
 function panelOf(k){return panels.filter(function(p){return p.dataset.prod===k})[0]}
 cards.forEach(function(c){c.setAttribute('role','button');c.setAttribute('tabindex','0');c.setAttribute('aria-expanded','false')});
 addEventListener('click',function(e){
  var c=e.target.closest&&e.target.closest('#products .pg-card');
  if(c){e.preventDefault();e.stopImmediatePropagation();
   if(c.classList.contains('on')){show(null);jump(document.getElementById('products'));return}
   show(c.dataset.prod);jump(panelOf(c.dataset.prod));return}
  var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;
  var t=document.getElementById(a.getAttribute('href').slice(1)),p=t&&t.closest('.pg-panel');if(p&&p.hidden)show(p.dataset.prod)},true);
 addEventListener('keydown',function(e){var c=e.target.closest&&e.target.closest('#products .pg-card');if(c&&(e.key==='Enter'||e.key===' ')){e.preventDefault();c.click()}});
 function fromHash(){var t=location.hash&&document.getElementById(location.hash.slice(1)),p=t&&t.closest('.pg-panel');if(p&&p.hidden){show(p.dataset.prod);jump(t)}}
 addEventListener('hashchange',fromHash);
 show(null);fromHash();
})();</script>'''
n = len(re.findall(r'<script id="prodtabs-js">[\s\S]*?</script>', h)); assert n == 1, n
h = re.sub(r'<script id="prodtabs-js">[\s\S]*?</script>', lambda m: JS, h)
CSS = '<style id="prodtabs2-css">#products .pg-card{cursor:pointer}#products .pg-card:focus-visible{outline:2px solid var(--green);outline-offset:3px}</style>'
h = h.replace('</head>', CSS + '</head>', 1)
open(dst, 'w', encoding='utf-8').write(h); print('ok')
