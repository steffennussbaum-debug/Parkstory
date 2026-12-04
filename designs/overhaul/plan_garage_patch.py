# plan_garage_patch.py public/overhaul
# Post-build patch (the single-file master is no longer available): adds the chapter "Plan your garage" to the
# part "Plan your TilePark" in every design page. Customers upload their plans, always describe curb cuts and
# entry/exit ways, choose the same settings as in the page's simulators, and request their individual 3D
# simulation. Submission works like the feasibility form: POST to data-endpoint when set, otherwise a prepared
# email (files are then attached by the customer). Texts in EN, DE, FR and ES.
import json, os, re, sys
OUT = sys.argv[1]
PAGES = ['index.html', 'as-sent.html'] + ['design-%s.html' % c for c in 'abcdefgh']

# example buildings from the case study renders (assets named by build.py), for the live preview
POSTERS = {20: '57052b732059', 40: '0d939ea8c9c8', 60: '1c036d6d926b', 80: 'ad28f487191f', 100: '129fc3eb7786',
           150: 'a8b97046482f', 200: '73df09759d84', 250: '8bbf82e59f80', 300: 'd7cb622f9d87'}

def sel(name, opts, req=False, first=True):
    o = ('<option value="">Please choose</option>' if first else '') + ''.join(f'<option value="{v}">{v}</option>' for v in opts)
    return f'<select name="{name}"{" required" if req else ""}>{o}</select>'
def lab(text, ctrl, req=False, wide=False):
    cls = ' '.join(c for c in ('req' if req else '', 'wide' if wide else '') if c)
    return f'<label{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}><span>{text}</span>{ctrl}</label>'

SECTION = ('<section class="pf pg2" id="plan-garage"><div class="pf-in">'
 '<div class="pf-head"><p class="pl-eye">Plan your garage</p><h2>Your site, your settings. <em>Your own 3D simulation.</em></h2>'
 '<p class="pf-lead">Upload your plans and choose your settings. Our engineers build an individual 3D simulation of TilePark on your site, with the same options you can try on this page, and send it to you.</p></div>'
 '<div class="pg2-grid"><form class="pf-form pg2-form" id="pgForm" novalidate data-endpoint="">'
 # 1 plans
 '<fieldset><legend><span>1</span>Your plans</legend>'
 '<div class="pf-drop" id="pgDrop" tabindex="0" role="button" aria-label="Upload plans"><input type="file" id="pgFiles" name="plans" multiple accept=".dwg,.dxf,.pdf,.ifc,.rvt,.jpg,.jpeg,.png,.zip">'
 '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 16V4m0 0-4.5 4.5M12 4l4.5 4.5M4 15v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
 '<b>Drop your plans here or <u>choose files</u></b><span>Preferred: CAD (DWG, DXF) or PDF in scale. Sketches and photos are welcome for a first check. Up to 10 files, 50 MB each.</span></div>'
 '<ul class="pf-files" id="pgList" data-noi18n></ul>'
 '<ul class="pf-tips"><li>Site plan with plot boundaries and the surrounding streets</li><li>Floor plans and sections of the parking levels</li><li>Curb cuts and entry and exit ways marked on the site plan</li></ul></fieldset>'
 # 2 access (always required)
 '<fieldset class="pg2-access"><legend><span>2</span>Access to the site</legend>'
 '<p class="pg2-why">Curb cuts and entry and exit ways decide where the transfer cabins can go and how cars reach them. We need them for every simulation.</p><div class="pf-g">'
 + lab('Number of curb cuts', sel('curbcuts', ['1', '2', '3 or more', 'Not decided yet'], True), True)
 + lab('Entry and exit', sel('entryexit', ['One shared entry and exit', 'Separate entry and exit', 'Not decided yet'], True), True)
 + lab('Where are the curb cuts?', '<textarea name="curbwhere" rows="2" required placeholder="Street, side of the plot, distance from the corner, width"></textarea>', True, True)
 + lab('Entry and exit ways', '<textarea name="ways" rows="2" required placeholder="From which street and direction cars arrive and leave; ramps, gates, turning space"></textarea>', True, True)
 + lab('Traffic on the street', sel('traffic', ['Two-way street', 'One-way street', 'Not sure']))
 + lab('Waiting space in front of the entry', sel('queue', ['On the plot', 'Not available', 'Not sure']))
 + '</div><label class="pf-ok pg2-conf"><input type="checkbox" name="accessok" required><span>I have marked the curb cuts and entry and exit ways on my plans or described them above.</span></label></fieldset>'
 # 3 settings
 '<fieldset><legend><span>3</span>Settings for your simulation</legend><p class="pg2-why">The same options you can try in the simulators on this page. Not sure? Leave the recommendation to us.</p><div class="pf-g">'
 + lab('Parking spaces needed', '<input name="spaces" type="number" min="1" inputmode="numeric" required placeholder="e.g. 120">', True)
 + lab('System', sel('product', ['Let Parkstory recommend', 'TilePark', 'TilePark Automated Stackers', 'TilePark Tower', 'Semi-automated systems'], False, False))
 + lab('Parking levels available', sel('levels', ['1', '2', '3', '4', '5 or more', 'Not sure']))
 + lab('Clear height available', '<input name="height" placeholder="e.g. 3.0 m or 9′10″">')
 + lab('Stackers', sel('stackers', ['Let Parkstory recommend', 'XY only', 'Selected stackers', 'Stackers everywhere'], False, False))
 + lab('Levels per stack', sel('stacklevels', ['2', '3', '4']))
 + lab('Empty spaces per level', sel('empty', ['Let Parkstory recommend', '1', '2', '3', '4'], False, False))
 + lab('Transfer cabins', sel('cabins', ['Let Parkstory recommend', '1', '2', '3', '4'], False, False))
 + lab('EV chargers', sel('chargers', ['None', '1', '2', '3', '4', 'More'], False, False))
 + lab('Max charge per car', sel('kwh', ['10 kWh', '20 kWh', '30 kWh', '50 kWh']))
 + lab('Use of the area that parking frees up', sel('use', ['Apartments', 'Offices', 'Retail', 'Not decided yet']))
 + lab('Is the extra area sold or rented?', sel('sale', ['Sellable area', 'Rentable area', 'Not decided yet']))
 + '</div></fieldset>'
 # 4 deliverables
 '<fieldset><legend><span>4</span>What you would like to receive</legend><div class="pg2-checks">'
 '<label class="pf-ok"><input type="checkbox" name="want" value="3D film" checked><span>3D film of your building, before and after</span></label>'
 '<label class="pf-ok"><input type="checkbox" name="want" value="Interactive 3D" checked><span>Interactive 3D view of the garage</span></label>'
 '<label class="pf-ok"><input type="checkbox" name="want" value="Layout"><span>Layout plan with capacity and clear heights</span></label></div></fieldset>'
 # 5 about you
 '<fieldset><legend><span>5</span>About you</legend><div class="pf-g">'
 + lab('Name', '<input name="name" autocomplete="name" required>', True)
 + lab('Company', '<input name="company" autocomplete="organization">')
 + lab('Email', '<input name="email" type="email" autocomplete="email" required>', True)
 + lab('Phone', '<input name="phone" type="tel" autocomplete="tel">')
 + lab('Project location', '<input name="location" placeholder="City, country" required>', True)
 + lab('You are', sel('role', ['Developer', 'Architect or planner', 'Owner or investor', 'Bank or lender', 'Operator', 'City or public authority', 'Other']))
 + lab('Anything else we should know?', '<textarea name="message" rows="3" placeholder="Site conditions, timeline, questions"></textarea>', False, True)
 + '</div></fieldset>'
 '<label class="pf-ok"><input type="checkbox" name="consent" required><span>I agree that Parkstory may use my details and plans to prepare my 3D simulation and contact me about it.</span></label>'
 '<p class="pf-err" id="pgErr" data-noi18n role="alert"></p>'
 '<button class="pf-send" type="submit">Request my 3D simulation <span aria-hidden="true">→</span></button></form>'
 # preview
 '<aside class="pg2-prev" aria-live="polite"><figure><img id="pgImg" src="assets/%s.jpeg" alt="Example building from the case study" loading="lazy"><figcaption id="pgCap" data-noi18n></figcaption></figure>'
 '<h3>Your simulation</h3><ul id="pgSum" data-noi18n></ul><p class="pg2-small">Example building. Your simulation is built for your own site and numbers.</p></aside></div>'
 '<div class="pf-done" id="pgDone" hidden data-noi18n></div></div></section>') % POSTERS[100]

CSS = '''<style id="pg2-css">
.pg2-grid{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:clamp(20px,3vw,40px);align-items:start}
.pg2-prev{position:sticky;top:84px;border:1px solid var(--line-soft);border-radius:var(--r-lg,12px);padding:16px;background:var(--surface)}
.pg2-prev figure{margin:0 0 12px}.pg2-prev img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:var(--r,8px)}
.pg2-prev figcaption{font-size:.8rem;color:var(--muted);margin-top:6px}
.pg2-prev h3{margin:0 0 8px;font-size:1.1rem}
.pg2-prev ul{list-style:none;margin:0;padding:0;display:grid;gap:6px;font-size:.9rem}
.pg2-prev li{display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid var(--line-soft);padding-bottom:6px}
.pg2-prev li b{font-weight:600;color:var(--ink);text-align:right}.pg2-prev li span{color:var(--muted)}
.pg2-prev li.miss b{color:#e0a23a}
.pg2-small{font-size:.8rem;color:var(--muted);margin:10px 0 0}
.pg2-why{margin:0 0 12px;color:var(--text);font-size:.92rem;max-width:68ch}
.pg2-access{border-left:3px solid var(--green)!important;padding-left:14px!important}
.pg2-conf{margin-top:12px}
.pg2-checks{display:grid;gap:8px}
#plan-garage .pf-in{display:block!important;max-width:var(--wrap-max,1200px)}#plan-garage .pf-head{position:static!important;top:auto!important;max-width:72ch;margin-bottom:clamp(20px,3vw,32px)}#plan-garage .pf-form{max-width:none}
@media (max-width:960px){.pg2-grid{grid-template-columns:1fr}.pg2-prev{position:static}}
</style>'''

X = {  # dynamic texts (preview, messages, email)
 'en': dict(cap='Example building with {n} spaces', miss='please fill in', req='Please fill in the highlighted fields.', acc='Please describe the curb cuts and entry and exit ways, and confirm them.', mail='Please enter a valid email address.', ok='Please confirm that we may use your details.', big='{n} is larger than 50 MB.', max='Up to 10 files, please.', rm='Remove', send='Sending…', thx='Thank you. Your request is with our engineers.', thxP='We will be in touch with your individual 3D simulation and any questions about your site.', prev='Your request is ready.', prevP='This preview is not yet connected to our inbox. Send it by email instead, and attach your plans to the email.', prevB='Send by email', fail='Sending failed. Please try again, or send your plans to info@parkstory.com.', files='Plans to attach', subj='Plan my garage: 3D simulation request', cc='Curb cuts', ee='Entry and exit'),
 'de': dict(cap='Beispielgebäude mit {n} Stellplätzen', miss='bitte ausfüllen', req='Bitte füllen Sie die markierten Felder aus.', acc='Bitte beschreiben Sie Gehwegüberfahrten sowie Ein- und Ausfahrten und bestätigen Sie sie.', mail='Bitte geben Sie eine gültige E-Mail-Adresse ein.', ok='Bitte bestätigen Sie, dass wir Ihre Angaben verwenden dürfen.', big='{n} ist größer als 50 MB.', max='Bitte maximal 10 Dateien.', rm='Entfernen', send='Wird gesendet …', thx='Vielen Dank. Ihre Anfrage liegt jetzt bei unseren Ingenieuren.', thxP='Wir melden uns mit Ihrer individuellen 3D-Simulation und mit Fragen zu Ihrem Grundstück.', prev='Ihre Anfrage ist bereit.', prevP='Diese Vorschau ist noch nicht mit unserem Postfach verbunden. Senden Sie die Anfrage per E-Mail und hängen Sie Ihre Pläne an.', prevB='Per E-Mail senden', fail='Senden fehlgeschlagen. Bitte versuchen Sie es erneut oder senden Sie Ihre Pläne an info@parkstory.com.', files='Anzuhängende Pläne', subj='Garage planen: Anfrage 3D-Simulation', cc='Gehwegüberfahrten', ee='Ein- und Ausfahrt'),
 'fr': dict(cap='Bâtiment exemple avec {n} places', miss='à compléter', req='Veuillez remplir les champs signalés.', acc='Veuillez décrire les bateaux de trottoir et les voies d’entrée et de sortie, puis les confirmer.', mail='Veuillez saisir une adresse e-mail valide.', ok='Veuillez confirmer que nous pouvons utiliser vos informations.', big='{n} dépasse 50 Mo.', max='10 fichiers maximum, s’il vous plaît.', rm='Supprimer', send='Envoi…', thx='Merci. Votre demande est entre les mains de nos ingénieurs.', thxP='Nous revenons vers vous avec votre simulation 3D individuelle et nos questions éventuelles sur votre site.', prev='Votre demande est prête.', prevP='Cet aperçu n’est pas encore relié à notre boîte de réception. Envoyez-la par e-mail et joignez vos plans.', prevB='Envoyer par e-mail', fail='L’envoi a échoué. Réessayez ou envoyez vos plans à info@parkstory.com.', files='Plans à joindre', subj='Planifier mon garage : demande de simulation 3D', cc='Bateaux de trottoir', ee='Entrée et sortie'),
 'es': dict(cap='Edificio de ejemplo con {n} plazas', miss='por completar', req='Rellene los campos marcados.', acc='Describa los vados y las vías de entrada y salida, y confírmelos.', mail='Introduzca un correo electrónico válido.', ok='Confirme que podemos usar sus datos.', big='{n} supera los 50 MB.', max='Como máximo 10 archivos.', rm='Quitar', send='Enviando…', thx='Gracias. Su solicitud ya está con nuestros ingenieros.', thxP='Nos pondremos en contacto con su simulación 3D individual y con las preguntas que tengamos sobre su parcela.', prev='Su solicitud está lista.', prevP='Esta vista previa aún no está conectada a nuestro buzón. Envíela por correo electrónico y adjunte sus planos.', prevB='Enviar por correo', fail='No se pudo enviar. Inténtelo de nuevo o envíe sus planos a info@parkstory.com.', files='Planos para adjuntar', subj='Planificar mi garaje: solicitud de simulación 3D', cc='Vados', ee='Entrada y salida'),
}
JS = '''<script id="pg2-js">(()=>{const f=document.getElementById('pgForm');if(!f)return;const H=document.documentElement,X=%s,P=%s;
const L=()=>X[H.lang]||X.en,$=s=>f.querySelector(s),inp=document.getElementById('pgFiles'),drop=document.getElementById('pgDrop'),list=document.getElementById('pgList'),err=document.getElementById('pgErr'),done=document.getElementById('pgDone'),img=document.getElementById('pgImg'),cap=document.getElementById('pgCap'),sum=document.getElementById('pgSum');
let files=[];const MB=1048576,fmt=b=>b>=MB?(b/MB).toFixed(1)+' MB':Math.max(1,Math.round(b/1024))+' KB';
const lbl=el=>{const l=el.closest('label');const s=l&&l.querySelector('span');return s?s.textContent.trim():el.name};
const val=el=>el.tagName==='SELECT'?(el.value?el.options[el.selectedIndex].textContent.trim():''):el.value.trim();
function draw(){list.innerHTML='';files.forEach((x,i)=>{const li=document.createElement('li');li.innerHTML='<i></i><b></b><small></small><button type="button">×</button>';li.querySelector('b').textContent=x.name;li.querySelector('small').textContent=fmt(x.size);const b=li.querySelector('button');b.title=L().rm;b.onclick=()=>{files.splice(i,1);draw();prev()};list.appendChild(li)})}
function add(fl){err.textContent='';for(const x of fl){if(files.length>=10){err.textContent=L().max;break}if(x.size>50*MB){err.textContent=L().big.replace('{n}',x.name);continue}files.push(x)}draw();prev()}
inp.addEventListener('change',()=>{add(inp.files);inp.value=''});
['dragover','dragenter'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.add('on')}));['dragleave','drop'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.remove('on')}));
drop.addEventListener('drop',ev=>add(ev.dataTransfer.files));drop.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();inp.click()}});
function prev(){const n=+($('[name=spaces]').value||0),sizes=Object.keys(P).map(Number);let z=sizes.find(s=>s>=n)||sizes[sizes.length-1];if(!n)z=100;img.src=P[z];cap.textContent=L().cap.replace('{n}',z);
 const rows=[];const push=(k,v,req)=>{rows.push('<li'+(req&&!v?' class="miss"':'')+'><span></span><b></b></li>');return [k,v||(req?L().miss:'–')]};const data=[];
 f.querySelectorAll('.pg2-access select,.pg2-access textarea').forEach(el=>data.push(push(lbl(el),val(el),el.required)));
 ['spaces','product','levels','stackers','stacklevels','chargers','use'].forEach(nm=>{const el=$('[name='+nm+']');data.push(push(lbl(el),val(el),el.required))});
 sum.innerHTML=rows.join('');[...sum.children].forEach((li,i)=>{li.firstChild.textContent=data[i][0];li.lastChild.textContent=data[i][1]});
 const want=[...f.querySelectorAll('[name=want]:checked')].map(c=>c.nextElementSibling.textContent.trim());if(files.length){const li=document.createElement('li');li.innerHTML='<span></span><b></b>';li.firstChild.textContent=L().files;li.lastChild.textContent=files.length;sum.appendChild(li)}}
f.addEventListener('input',prev);f.addEventListener('change',prev);new MutationObserver(prev).observe(H,{attributes:true,attributeFilter:['lang']});prev();
function check(){err.textContent='';let bad=null;f.querySelectorAll('.bad').forEach(x=>x.classList.remove('bad'));
 f.querySelectorAll('[required]').forEach(el=>{const ok=el.type==='checkbox'?el.checked:!!el.value.trim();if(!ok){(el.closest('label')||el).classList.add('bad');bad=bad||el}});
 if(bad){const a=bad.closest('.pg2-access');err.textContent=a?L().acc:bad.name==='consent'?L().ok:L().req;bad.focus();return false}
 const em=$('[name=email]');if(!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(em.value.trim())){em.closest('label').classList.add('bad');err.textContent=L().mail;em.focus();return false}return true}
function body(){const out=[];f.querySelectorAll('input:not([type=file]):not([type=checkbox]),select,textarea').forEach(el=>{const v=val(el);if(v)out.push(lbl(el)+': '+v)});
 const want=[...f.querySelectorAll('[name=want]:checked')].map(c=>c.nextElementSibling.textContent.trim());if(want.length)out.push('—',...want);if(files.length)out.push('—',L().files+': '+files.map(x=>x.name).join(', '));return out.join('\\n')}
f.addEventListener('submit',async e=>{e.preventDefault();if(!check())return;const ep=f.dataset.endpoint,btn=f.querySelector('.pf-send');
 if(ep){btn.disabled=true;const t=btn.innerHTML;btn.textContent=L().send;try{const fd=new FormData(f);fd.delete('plans');files.forEach(x=>fd.append('plans',x,x.name));fd.append('summary',body());const r=await fetch(ep,{method:'POST',body:fd});if(!r.ok)throw 0;f.hidden=true;done.hidden=false;done.innerHTML='<h3></h3><p></p>';done.querySelector('h3').textContent=L().thx;done.querySelector('p').textContent=L().thxP}catch(x){err.textContent=L().fail}btn.disabled=false;btn.innerHTML=t;return}
 const href='mailto:info@parkstory.com?subject='+encodeURIComponent(L().subj)+'&body='+encodeURIComponent(body());
 done.hidden=false;done.innerHTML='<h3></h3><p></p><a class="pf-send"></a>';done.querySelector('h3').textContent=L().prev;done.querySelector('p').textContent=L().prevP;const a=done.querySelector('a');a.textContent=L().prevB;a.href=href;done.scrollIntoView({block:'center'})});
})();</script>''' % (json.dumps(X, ensure_ascii=False), json.dumps({str(k): 'assets/%s.jpeg' % v for k, v in POSTERS.items()}))

T = {  # static texts for the page dictionary (EN text -> DE, FR, ES)
 'Plan your garage': ['Garage planen', 'Planifier votre garage', 'Planifique su garaje'],
 'Your site, your settings.': ['Ihr Grundstück, Ihre Einstellungen.', 'Votre site, vos réglages.', 'Su parcela, sus ajustes.'],
 'Your own 3D simulation.': ['Ihre eigene 3D-Simulation.', 'Votre propre simulation 3D.', 'Su propia simulación 3D.'],
 'Upload your plans and choose your settings. Our engineers build an individual 3D simulation of TilePark on your site, with the same options you can try on this page, and send it to you.': ['Laden Sie Ihre Pläne hoch und wählen Sie Ihre Einstellungen. Unsere Ingenieure erstellen eine individuelle 3D-Simulation von TilePark auf Ihrem Grundstück, mit denselben Optionen, die Sie auf dieser Seite ausprobieren können, und senden sie Ihnen zu.', 'Téléversez vos plans et choisissez vos réglages. Nos ingénieurs réalisent une simulation 3D individuelle de TilePark sur votre site, avec les mêmes options que celles que vous pouvez essayer sur cette page, et vous l’envoient.', 'Suba sus planos y elija sus ajustes. Nuestros ingenieros crean una simulación 3D individual de TilePark en su parcela, con las mismas opciones que puede probar en esta página, y se la envían.'],
 'Your plans': ['Ihre Pläne', 'Vos plans', 'Sus planos'],
 'Site plan with plot boundaries and the surrounding streets': ['Lageplan mit Grundstücksgrenzen und den angrenzenden Straßen', 'Plan de situation avec les limites de la parcelle et les rues voisines', 'Plano de situación con los límites de la parcela y las calles colindantes'],
 'Floor plans and sections of the parking levels': ['Grundrisse und Schnitte der Parkebenen', 'Plans et coupes des niveaux de stationnement', 'Plantas y secciones de los niveles de aparcamiento'],
 'Curb cuts and entry and exit ways marked on the site plan': ['Gehwegüberfahrten sowie Ein- und Ausfahrten im Lageplan markiert', 'Bateaux de trottoir et voies d’entrée et de sortie indiqués sur le plan de situation', 'Vados y vías de entrada y salida marcados en el plano de situación'],
 'Access to the site': ['Zufahrt zum Grundstück', 'Accès au site', 'Acceso a la parcela'],
 'Curb cuts and entry and exit ways decide where the transfer cabins can go and how cars reach them. We need them for every simulation.': ['Gehwegüberfahrten sowie Ein- und Ausfahrten bestimmen, wo die Übergabekabinen liegen können und wie die Autos sie erreichen. Wir brauchen sie für jede Simulation.', 'Les bateaux de trottoir et les voies d’entrée et de sortie déterminent où peuvent se trouver les cabines de transfert et comment les voitures y accèdent. Nous en avons besoin pour chaque simulation.', 'Los vados y las vías de entrada y salida deciden dónde pueden ir las cabinas de transferencia y cómo llegan los coches a ellas. Los necesitamos para cada simulación.'],
 'Number of curb cuts': ['Anzahl der Gehwegüberfahrten', 'Nombre de bateaux de trottoir', 'Número de vados'],
 '3 or more': ['3 oder mehr', '3 ou plus', '3 o más'],
 'Not decided yet': ['Noch nicht entschieden', 'Pas encore décidé', 'Aún sin decidir'],
 'Entry and exit': ['Ein- und Ausfahrt', 'Entrée et sortie', 'Entrada y salida'],
 'One shared entry and exit': ['Gemeinsame Ein- und Ausfahrt', 'Une entrée et sortie commune', 'Una entrada y salida compartida'],
 'Separate entry and exit': ['Getrennte Ein- und Ausfahrt', 'Entrée et sortie séparées', 'Entrada y salida separadas'],
 'Where are the curb cuts?': ['Wo liegen die Gehwegüberfahrten?', 'Où se trouvent les bateaux de trottoir ?', '¿Dónde están los vados?'],
 'Entry and exit ways': ['Ein- und Ausfahrtswege', 'Voies d’entrée et de sortie', 'Vías de entrada y salida'],
 'Traffic on the street': ['Verkehr auf der Straße', 'Circulation dans la rue', 'Tráfico en la calle'],
 'Two-way street': ['Straße mit Gegenverkehr', 'Rue à double sens', 'Calle de doble sentido'],
 'One-way street': ['Einbahnstraße', 'Rue à sens unique', 'Calle de sentido único'],
 'Not sure': ['Nicht sicher', 'Pas sûr', 'No estoy seguro'],
 'Waiting space in front of the entry': ['Stauraum vor der Einfahrt', 'Zone d’attente devant l’entrée', 'Espacio de espera ante la entrada'],
 'On the plot': ['Auf dem Grundstück', 'Sur la parcelle', 'En la parcela'],
 'Not available': ['Nicht vorhanden', 'Non disponible', 'No disponible'],
 'I have marked the curb cuts and entry and exit ways on my plans or described them above.': ['Ich habe Gehwegüberfahrten sowie Ein- und Ausfahrten in meinen Plänen markiert oder oben beschrieben.', 'J’ai indiqué les bateaux de trottoir et les voies d’entrée et de sortie sur mes plans ou je les ai décrits ci-dessus.', 'He marcado los vados y las vías de entrada y salida en mis planos o los he descrito arriba.'],
 'Settings for your simulation': ['Einstellungen für Ihre Simulation', 'Réglages de votre simulation', 'Ajustes de su simulación'],
 'The same options you can try in the simulators on this page. Not sure? Leave the recommendation to us.': ['Dieselben Optionen wie in den Simulatoren auf dieser Seite. Nicht sicher? Überlassen Sie die Empfehlung uns.', 'Les mêmes options que dans les simulateurs de cette page. Pas sûr ? Laissez-nous la recommandation.', 'Las mismas opciones que en los simuladores de esta página. ¿No está seguro? Déjenos la recomendación.'],
 'System': ['System', 'Système', 'Sistema'],
 'Let Parkstory recommend': ['Empfehlung von Parkstory', 'Recommandation de Parkstory', 'Recomendación de Parkstory'],
 'Parking levels available': ['Verfügbare Parkebenen', 'Niveaux de stationnement disponibles', 'Niveles de aparcamiento disponibles'],
 '5 or more': ['5 oder mehr', '5 ou plus', '5 o más'],
 'Clear height available': ['Verfügbare lichte Höhe', 'Hauteur libre disponible', 'Altura libre disponible'],
 'Stackers': ['Stacker', 'Stackers', 'Stackers'],
 'Levels per stack': ['Ebenen pro Stacker', 'Niveaux par stacker', 'Niveles por stacker'],
 'Empty spaces per level': ['Freie Plätze pro Ebene', 'Places libres par niveau', 'Plazas libres por nivel'],
 'Transfer cabins': ['Übergabekabinen', 'Cabines de transfert', 'Cabinas de transferencia'],
 'EV chargers': ['Ladestationen', 'Bornes de recharge', 'Cargadores'],
 'None': ['Keine', 'Aucune', 'Ninguno'],
 'More': ['Mehr', 'Plus', 'Más'],
 'Max charge per car': ['Maximale Ladung pro Auto', 'Charge max. par voiture', 'Carga máxima por coche'],
 'Use of the area that parking frees up': ['Nutzung der Fläche, die frei wird', 'Usage de la surface libérée', 'Uso de la superficie que queda libre'],
 'Apartments': ['Wohnungen', 'Logements', 'Viviendas'],
 'Offices': ['Büros', 'Bureaux', 'Oficinas'],
 'Retail': ['Handel', 'Commerces', 'Comercio'],
 'What you would like to receive': ['Was Sie erhalten möchten', 'Ce que vous souhaitez recevoir', 'Qué le gustaría recibir'],
 '3D film of your building, before and after': ['3D-Film Ihres Gebäudes, vorher und nachher', 'Film 3D de votre bâtiment, avant et après', 'Película 3D de su edificio, antes y después'],
 'Interactive 3D view of the garage': ['Interaktive 3D-Ansicht der Garage', 'Vue 3D interactive du garage', 'Vista 3D interactiva del garaje'],
 'Layout plan with capacity and clear heights': ['Layoutplan mit Kapazität und lichten Höhen', 'Plan d’implantation avec capacité et hauteurs libres', 'Plano de distribución con capacidad y alturas libres'],
 'I agree that Parkstory may use my details and plans to prepare my 3D simulation and contact me about it.': ['Ich bin einverstanden, dass Parkstory meine Angaben und Pläne zur Erstellung meiner 3D-Simulation nutzt und mich dazu kontaktiert.', 'J’accepte que Parkstory utilise mes informations et mes plans pour préparer ma simulation 3D et me contacte à ce sujet.', 'Acepto que Parkstory use mis datos y planos para preparar mi simulación 3D y se ponga en contacto conmigo al respecto.'],
 'Request my 3D simulation': ['3D-Simulation anfordern', 'Demander ma simulation 3D', 'Solicitar mi simulación 3D'],
 'Your simulation': ['Ihre Simulation', 'Votre simulation', 'Su simulación'],
 'Example building. Your simulation is built for your own site and numbers.': ['Beispielgebäude. Ihre Simulation entsteht für Ihr eigenes Grundstück und Ihre Zahlen.', 'Bâtiment exemple. Votre simulation est réalisée pour votre propre site et vos chiffres.', 'Edificio de ejemplo. Su simulación se crea para su propia parcela y sus cifras.'],
}
RAIL_LI = '<li><a href="#plan-garage"><span class="t">Plan your garage</span></a></li>'

n = 0
for pg in PAGES:
    p = os.path.join(OUT, pg); h = open(p, encoding='utf-8').read()
    if 'id="plan-garage"' in h: print(pg, 'already patched'); continue
    a = '<li><a href="#feasibility"><span class="t">Free feasibility study</span></a></li>'
    assert h.count(a) == 1, (pg, 'rail'); h = h.replace(a, RAIL_LI + a)
    m = re.search(r'<header class="pl-hero" id="plan-top">[\s\S]*?</header>', h); assert m, pg
    h = h[:m.end()] + SECTION + h[m.end():]
    assert h.count('var D={') == 1, pg
    h = h.replace('var D={', 'var D=' + json.dumps(T, ensure_ascii=False)[:-1] + ', ', 1)
    h = h.replace('</head>', CSS + '</head>', 1)
    i = h.rindex('</body>'); h = h[:i] + JS + h[i:]
    open(p, 'w', encoding='utf-8').write(h); n += 1
print('patched', n, 'pages')
