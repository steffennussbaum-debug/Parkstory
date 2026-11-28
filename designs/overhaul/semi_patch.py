# semi_patch.py in.html out.html media_dir
# Adds the semi-automated systems (Parkline, Uniparker) to "TilePark products": a wide card "Also from Parkstory"
# below the three TilePark cards, which opens its own tab panel with key data, real footage, the operating
# sequence, the range, model guidance, installation photos and the technical datasheet (PDF).
# All facts come from the technical datasheet "Semi Automated Systems" (imperial edition).
import base64, json, os, sys
src, dst, M = sys.argv[1:4]
h = open(src, encoding='utf-8').read()

def uri(name, mime):
    return 'data:%s;base64,%s' % (mime, base64.b64encode(open(os.path.join(M, name), 'rb').read()).decode())
JPG = lambda n: uri(n, 'image/jpeg')

def rep(a, b):
    global h
    assert h.count(a) == 1, (a[:80], h.count(a)); h = h.replace(a, b)

U = '<span class="u" data-m="%s" data-i="%s">%s</span>'
LOAD = U % ('2,000–2,600 kg', '4,410–5,730 lb', '4,410–5,730 lb')

# ---------------------------------------------------------------- the card under the three TilePark cards
CARD = f'''<article class="pg-card pg-semi" id="card-semi" data-prod="semi"><figure class="pg-fig"><img src="{JPG('front.jpg')}" alt="Semi-automated parking system with sliding platforms on the entrance level and lifting platforms above" loading="lazy"></figure><div class="pg-body"><p class="pg-also">Also from Parkstory</p><h3>Semi-automated systems</h3><p class="pg-tag">Parkline and Uniparker: two or three levels, every car at the push of a button.</p><dl><div><dt>Parking levels</dt><dd>Two or three, with or without a pit.</dd></div><div><dt>Who parks</dt><dd>The driver parks on the platform; the system moves the platforms.</dd></div></dl><a class="pg-link" href="#semi-automated">Explore semi-automated systems →</a></div></article>'''

# ---------------------------------------------------------------- the panel
fig = lambda f, alt, cap: f'<figure class="sm-pic"><img src="{JPG(f)}" alt="{alt}" loading="lazy"><figcaption>{cap}</figcaption></figure>'
STEPS = [('Request', 'The user selects the parking space at the touch screen with key switch.'),
         ('Shift', 'Sliding platforms move sideways into the empty space and open a shaft.'),
         ('Lift or lower', 'The requested platform travels vertically to the entrance level.'),
         ('Access', 'The car stands at the entrance; optional electric gates open by remote control.'),
         ('Drive in or out', 'The user drives on or off. No other car has to be moved by hand.')]
RANGE = [('N5102', 'Parkline', '2', 'No', 'No', '3 / 19'), ('N5202', 'Uniparker', '2', 'Yes', 'No', '3 / 19'),
         ('N5303', 'Uniparker', '3', 'Yes', 'No', '5 / 29'), ('N5403', 'Uniparker', '3', 'Yes', 'Yes', '4 / 28'),
         ('N5502', 'Parkline', '2', 'No', 'Yes', '3 / 19'), ('N5803', 'Parkline', '3', 'No', 'Yes', '4 / 28')]
FIT = ['No excavation possible: Parkline N5102 or N5502 (2 levels), N5803 (3 levels).',
       'Wide, column-free entry: N5102, N5202 or N5303.',
       'Low building height with a pit: Uniparker N5202.',
       'Most cars per footprint with a pit: Uniparker N5303, up to 29 cars per power unit.',
       'Limited height, deep pit available: Uniparker N5403 with two levels below ground.']
PANEL = f'''<div class="pg-panel" data-prod="semi" role="tabpanel"><section class="pg pg-semi-sec" id="semi-automated"><div class="wrap">
<div class="pg-view" data-prod="semi"><figure class="pg-vfig"><img src="{JPG('front.jpg')}" alt="Semi-automated parking system: entrance level with the gates open" loading="lazy"></figure><div class="pg-vbody"><p class="hiw-eyebrow">Parkstory semi-automated systems</p><h2>Semi-automated systems</h2><p class="pg-tag">Two or three levels. Every car at the push of a button.</p><p class="pg-intro">Parkstory semi-automated systems stack cars on two or three levels and move them like a sliding puzzle: every car is retrieved independently at the push of a button. Modular segments scale from 3 to 29 cars per power unit, with or without a pit. More cars on the same footprint means more value per square foot for developers and for the banks and investors who fund them.</p>
<dl><div><dt>Cars per power unit</dt><dd>Up to 29, extendable segment by segment.</dd></div><div><dt>Load per parking space</dt><dd>{LOAD}<span>, ready for SUVs and EVs.</span></dd></div><div><dt>Drive</dt><dd>Lifting platforms welded directly to hydraulic lifting carriages: no chains or ropes to stretch or break.</dd></div><div><dt>Where it fits</dt><dd>Homes and apartment buildings, hotels, offices, condominiums, commercial use and car dealers, for permanent, trained groups of users.</dd></div><div><dt>Approvals</dt><dd>CE-certified under the EC Machinery Directive; electrical equipment per DIN EN 60204.</dd></div></dl></div></div>
<div class="tw-sec" data-a="prod-semi-video"><p class="hiw-eyebrow">Real footage · in operation</p><h3>The platforms make way.</h3><div class="sm-vids"><figure class="sm-vid"><video src="{uri('shift.mp4', 'video/mp4')}" poster="{JPG('shift_poster.jpg')}" muted loop playsinline autoplay preload="metadata" aria-label="Sliding platforms move into the empty space and open a shaft"></video><figcaption>Sliding platforms move into the empty space and open a shaft.</figcaption></figure><figure class="sm-vid"><video src="{uri('operation.mp4', 'video/mp4')}" poster="{JPG('operation_poster.jpg')}" muted playsinline controls preload="none" aria-label="A complete cycle behind the mesh gates"></video><figcaption>A complete cycle, behind the mesh gates.</figcaption></figure></div></div>
<div class="tw-sec tw-how" data-a="prod-semi-how"><figure class="tw-cabin"><img src="{JPG('hmi.jpg')}" alt="Touch screen with key switch and emergency stop" loading="lazy"><figcaption>Touch screen with key switch and emergency stop</figcaption></figure><div><p class="hiw-eyebrow">How it works</p><h3>Five steps from request to drive-off.</h3><ol class="tw-steps">{''.join(f'<li><b>{i + 1}</b><div><h4>{t}</h4><p>{d}</p></div></li>' for i, (t, d) in enumerate(STEPS))}</ol></div></div>
<div class="tw-sec" data-a="prod-semi-range"><p class="hiw-eyebrow">The range</p><h3>Two series, six systems.</h3><p class="sm-lead">Parkline systems need no pit; Uniparker systems use a pit to keep the building height low.</p><div class="sm-tablewrap"><table class="sm-table"><thead><tr><th>Model</th><th>Series</th><th>Levels</th><th>Pit</th><th>Columns at the entry</th><th>Cars: smallest unit / per power unit</th></tr></thead><tbody>{''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in RANGE)}</tbody></table></div><p class="sm-note">Planning data per model. Clear heights, pit depths and widths are in the technical datasheet; binding dimensions follow in the project-specific offer.</p>
<h3 class="sm-h">Which model fits?</h3><ul class="sm-fit">{''.join(f'<li>{x}</li>' for x in FIT)}</ul></div>
<div class="tw-sec" data-a="prod-semi-photos"><p class="hiw-eyebrow">Installed</p><h3>Photos from an installation.</h3><div class="sm-gal">{fig('gates.jpg', 'Metal mesh sliding gates in front of a semi-automated system', 'Metal mesh sliding gates in front of the system')}{fig('levels.jpg', 'Lifting platforms above, sliding platforms below', 'Lifting platforms above, sliding platforms below')}{fig('lifting.jpg', 'Upper level with lifting platforms', 'Upper level: lifting platforms')}{fig('shafts.jpg', 'Platforms of trapezoidal sheet', 'Platforms of trapezoidal sheet')}{fig('under.jpg', 'Sliding platforms on the entrance level', 'Sliding platforms on the entrance level')}{fig('front2.jpg', 'Entrance level with the gates open', 'Entrance level with the gates open')}</div></div>
<div class="sm-cta"><p>Everything from a single source: planning, development, production, installation and maintenance.</p><div><a class="sm-dl" href="{uri('datasheet.pdf', 'application/pdf')}" download="Parkstory-Semi-Automated-Systems-Datasheet.pdf">Download the technical datasheet (PDF, imperial units)</a><a class="sm-plan" href="#part-plan">Plan your project with us →</a></div></div>
</div></section></div>'''

# insert the card after the TilePark cards and the panel after the Tower panel
i = h.index('<section class="pg" id="products">'); j = h.index('</section>', i)
k = h.rindex('</div></div>', i, j)  # end of .pg-grid + .wrap
h = h[:k] + '</div>' + CARD + '</div>' + h[k + len('</div></div>'):]
p = h.index('<div class="pg-panel" data-prod="tower"')
d = 0; q = p
while True:  # find the end of the tower panel
    a = h.find('<div', q + 1); b = h.find('</div>', q + 1)
    if a != -1 and a < b: d += 1; q = a
    else:
        if d == 0: q = b; break
        d -= 1; q = b
h = h[:q + 6] + PANEL + h[q + 6:]

CSS = '''<style id="semi-css">
#products .pg-semi{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);margin-top:clamp(16px,2vw,28px)}
#products .pg-semi .pg-fig{margin:0;height:100%}#products .pg-semi .pg-fig img{height:100%;object-fit:cover}
.pg-also{margin:0 0 .3rem;font:600 .74rem/1.2 "Inter",sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--green)}
@media (max-width:760px){#products .pg-semi{grid-template-columns:1fr}}
.sm-vids{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(12px,2vw,24px)}
.sm-vid{margin:0}.sm-vid video{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:var(--r-lg,12px);background:#000}
.sm-vid figcaption,.sm-pic figcaption{margin-top:.5rem;font-size:.86rem;color:var(--muted)}
@media (max-width:760px){.sm-vids{grid-template-columns:1fr}}
.sm-lead{max-width:62ch;color:var(--text);margin:0 0 1rem}
.sm-tablewrap{overflow-x:auto;border:1px solid var(--line-soft);border-radius:var(--r-lg,12px)}
.sm-table{width:100%;border-collapse:collapse;font-size:.92rem;min-width:560px}
.sm-table th,.sm-table td{padding:.7rem .9rem;text-align:left;border-bottom:1px solid var(--line-soft)}
.sm-table th{font:600 .72rem/1.3 "Inter",sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.sm-table td:first-child{font-weight:700;color:var(--ink)}.sm-table tr:last-child td{border-bottom:0}
.sm-note{font-size:.84rem;color:var(--muted);margin:.7rem 0 0;max-width:72ch}
.sm-h{margin-top:2rem}
.sm-fit{list-style:none;padding:0;margin:.6rem 0 0;display:grid;gap:.55rem;max-width:72ch}
.sm-fit li{position:relative;padding-left:1.5rem}.sm-fit li:before{content:"✓";position:absolute;left:0;color:var(--green);font-weight:800}
.sm-gal{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(10px,1.6vw,20px)}
.sm-pic{margin:0}.sm-pic img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:var(--r-lg,12px)}
@media (max-width:900px){.sm-gal{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:520px){.sm-gal{grid-template-columns:1fr}}
.sm-cta{margin-top:clamp(28px,4vw,48px);padding:clamp(18px,2.6vw,28px);border:1px solid var(--line-soft);border-radius:var(--r-lg,12px);display:flex;flex-wrap:wrap;gap:1rem 2rem;align-items:center;justify-content:space-between}
.sm-cta p{margin:0;max-width:52ch;color:var(--text)}.sm-cta div{display:flex;flex-wrap:wrap;gap:.6rem}
.sm-cta a{display:inline-flex;align-items:center;padding:.7rem 1.1rem;border-radius:999px;font-weight:700;text-decoration:none}
.sm-dl{background:var(--green);color:#fff}.sm-plan{border:1px solid var(--green);color:var(--green)}
</style>'''
rep('</head>', CSS + '</head>')

# ---------------------------------------------------------------- translations (DE, FR, ES)
T = {
 'Also from Parkstory': ['Ebenfalls von Parkstory', 'Également chez Parkstory', 'También de Parkstory'],
 'Semi-automated systems': ['Halbautomatische Systeme', 'Systèmes semi-automatiques', 'Sistemas semiautomáticos'],
 'Parkline and Uniparker: two or three levels, every car at the push of a button.': ['Parkline und Uniparker: zwei oder drei Ebenen, jedes Auto auf Knopfdruck.', 'Parkline et Uniparker : deux ou trois niveaux, chaque voiture sur simple pression d’un bouton.', 'Parkline y Uniparker: dos o tres niveles, cada coche con solo pulsar un botón.'],
 'Two or three, with or without a pit.': ['Zwei oder drei, mit oder ohne Grube.', 'Deux ou trois, avec ou sans fosse.', 'Dos o tres, con o sin foso.'],
 'Who parks': ['Wer parkt', 'Qui gare la voiture', 'Quién aparca'],
 'The driver parks on the platform; the system moves the platforms.': ['Der Fahrer parkt auf der Plattform, das System bewegt die Plattformen.', 'Le conducteur gare sa voiture sur la plateforme ; le système déplace les plateformes.', 'El conductor aparca en la plataforma; el sistema mueve las plataformas.'],
 'Explore semi-automated systems →': ['Halbautomatische Systeme entdecken →', 'Découvrir les systèmes semi-automatiques →', 'Descubrir los sistemas semiautomáticos →'],
 'Parkstory semi-automated systems': ['Halbautomatische Systeme von Parkstory', 'Systèmes semi-automatiques Parkstory', 'Sistemas semiautomáticos de Parkstory'],
 'Two or three levels. Every car at the push of a button.': ['Zwei oder drei Ebenen. Jedes Auto auf Knopfdruck.', 'Deux ou trois niveaux. Chaque voiture sur simple pression d’un bouton.', 'Dos o tres niveles. Cada coche con solo pulsar un botón.'],
 'Parkstory semi-automated systems stack cars on two or three levels and move them like a sliding puzzle: every car is retrieved independently at the push of a button. Modular segments scale from 3 to 29 cars per power unit, with or without a pit. More cars on the same footprint means more value per square foot for developers and for the banks and investors who fund them.':
  ['Halbautomatische Systeme von Parkstory stapeln Autos auf zwei oder drei Ebenen und bewegen sie wie ein Schiebepuzzle: Jedes Auto wird unabhängig auf Knopfdruck bereitgestellt. Modulare Segmente reichen von 3 bis 29 Autos pro Hydraulikaggregat, mit oder ohne Grube. Mehr Autos auf derselben Fläche bedeuten mehr Wert pro Quadratmeter, für Bauträger ebenso wie für die Banken und Investoren, die sie finanzieren.',
   'Les systèmes semi-automatiques Parkstory superposent les voitures sur deux ou trois niveaux et les déplacent comme un taquin : chaque voiture est restituée indépendamment, sur simple pression d’un bouton. Des segments modulaires vont de 3 à 29 voitures par groupe hydraulique, avec ou sans fosse. Plus de voitures sur la même emprise, c’est plus de valeur au mètre carré pour les promoteurs comme pour les banques et les investisseurs qui les financent.',
   'Los sistemas semiautomáticos de Parkstory apilan los coches en dos o tres niveles y los mueven como un rompecabezas deslizante: cada coche se recupera de forma independiente con solo pulsar un botón. Los segmentos modulares van de 3 a 29 coches por grupo hidráulico, con o sin foso. Más coches en la misma superficie significan más valor por metro cuadrado para los promotores y para los bancos e inversores que los financian.'],
 'Cars per power unit': ['Autos pro Aggregat', 'Voitures par groupe hydraulique', 'Coches por grupo hidráulico'],
 'Up to 29, extendable segment by segment.': ['Bis zu 29, Segment für Segment erweiterbar.', 'Jusqu’à 29, extensible segment par segment.', 'Hasta 29, ampliable segmento a segmento.'],
 'Load per parking space': ['Last pro Stellplatz', 'Charge par place', 'Carga por plaza'],
 ', ready for SUVs and EVs.': [', geeignet für SUVs und E-Autos.', ', adaptée aux SUV et aux véhicules électriques.', ', preparada para SUV y coches eléctricos.'],
 'Drive': ['Antrieb', 'Entraînement', 'Accionamiento'],
 'Lifting platforms welded directly to hydraulic lifting carriages: no chains or ropes to stretch or break.': ['Hubplattformen direkt an die hydraulischen Hubschlitten geschweißt: keine Ketten oder Seile, die sich dehnen oder reißen können.', 'Plateformes de levage soudées directement aux chariots de levage hydrauliques : ni chaînes ni câbles susceptibles de s’allonger ou de rompre.', 'Plataformas elevadoras soldadas directamente a los carros de elevación hidráulicos: sin cadenas ni cables que puedan estirarse o romperse.'],
 'Where it fits': ['Einsatz', 'Usages', 'Usos'],
 'Homes and apartment buildings, hotels, offices, condominiums, commercial use and car dealers, for permanent, trained groups of users.': ['Ein- und Mehrfamilienhäuser, Hotels, Bürogebäude, Eigentumswohnanlagen, Gewerbe und Autohäuser, für feste, eingewiesene Nutzergruppen.', 'Maisons et immeubles d’habitation, hôtels, bureaux, copropriétés, locaux commerciaux et concessionnaires, pour des groupes d’utilisateurs fixes et formés.', 'Viviendas unifamiliares y plurifamiliares, hoteles, oficinas, comunidades de propietarios, uso comercial y concesionarios, para grupos de usuarios fijos e instruidos.'],
 'Approvals': ['Zulassung', 'Conformité', 'Homologación'],
 'CE-certified under the EC Machinery Directive; electrical equipment per DIN EN 60204.': ['CE-zertifiziert nach EG-Maschinenrichtlinie; elektrische Ausrüstung nach DIN EN 60204.', 'Certifié CE selon la directive Machines ; équipement électrique selon DIN EN 60204.', 'Certificado CE según la Directiva de Máquinas; equipo eléctrico según DIN EN 60204.'],
 'Real footage · in operation': ['Echte Aufnahmen · im Betrieb', 'Images réelles · en service', 'Imágenes reales · en funcionamiento'],
 'The platforms make way.': ['Die Plattformen machen Platz.', 'Les plateformes s’écartent.', 'Las plataformas dejan paso.'],
 'Sliding platforms move into the empty space and open a shaft.': ['Die Schiebeplattformen fahren in den Leerplatz und öffnen einen Schacht.', 'Les plateformes coulissantes glissent dans l’emplacement vide et ouvrent un puits.', 'Las plataformas deslizantes se desplazan al espacio vacío y abren un hueco.'],
 'A complete cycle, behind the mesh gates.': ['Ein kompletter Ablauf, hinter den Gittertoren.', 'Un cycle complet, derrière les portes grillagées.', 'Un ciclo completo, detrás de las puertas de malla.'],
 'Touch screen with key switch and emergency stop': ['Touchscreen mit Schlüsselschalter und Not-Halt', 'Écran tactile avec interrupteur à clé et arrêt d’urgence', 'Pantalla táctil con interruptor de llave y parada de emergencia'],
 'How it works': ['So funktioniert es', 'Comment ça marche', 'Cómo funciona'],
 'Five steps from request to drive-off.': ['Fünf Schritte von der Anforderung bis zur Ausfahrt.', 'Cinq étapes, de la demande au départ.', 'Cinco pasos, de la solicitud a la salida.'],
 'Request': ['Anfordern', 'Demander', 'Solicitar'],
 'The user selects the parking space at the touch screen with key switch.': ['Der Nutzer wählt den Stellplatz am Touchscreen mit Schlüsselschalter.', 'L’utilisateur sélectionne sa place sur l’écran tactile à clé.', 'El usuario selecciona su plaza en la pantalla táctil con interruptor de llave.'],
 'Shift': ['Verschieben', 'Décaler', 'Desplazar'],
 'Sliding platforms move sideways into the empty space and open a shaft.': ['Schiebeplattformen fahren seitlich in den Leerplatz und öffnen einen Schacht.', 'Les plateformes coulissantes se décalent latéralement dans l’emplacement vide et ouvrent un puits.', 'Las plataformas deslizantes se desplazan lateralmente al espacio vacío y abren un hueco.'],
 'Lift or lower': ['Heben oder senken', 'Monter ou descendre', 'Subir o bajar'],
 'The requested platform travels vertically to the entrance level.': ['Die angeforderte Plattform fährt senkrecht auf die Einfahrtsebene.', 'La plateforme demandée se déplace verticalement jusqu’au niveau d’entrée.', 'La plataforma solicitada se desplaza en vertical hasta el nivel de entrada.'],
 'Access': ['Zugang', 'Accès', 'Acceso'],
 'Drive in or out': ['Ein- oder ausfahren', 'Entrer ou sortir', 'Entrar o salir'],
 'The car stands at the entrance; optional electric gates open by remote control.': ['Das Auto steht an der Einfahrt; optionale elektrische Tore öffnen per Fernbedienung.', 'La voiture attend à l’entrée ; des portes électriques en option s’ouvrent par télécommande.', 'El coche espera en la entrada; las puertas eléctricas opcionales se abren con mando a distancia.'],
 'The user drives on or off. No other car has to be moved by hand.': ['Der Nutzer fährt auf oder ab. Kein anderes Auto muss von Hand umgeparkt werden.', 'L’utilisateur entre ou sort. Aucune autre voiture n’a besoin d’être déplacée à la main.', 'El usuario entra o sale. No hay que mover ningún otro coche a mano.'],
 'The range': ['Die Baureihen', 'La gamme', 'La gama'],
 'Two series, six systems.': ['Zwei Serien, sechs Systeme.', 'Deux séries, six systèmes.', 'Dos series, seis sistemas.'],
 'Parkline systems need no pit; Uniparker systems use a pit to keep the building height low.': ['Parkline-Systeme brauchen keine Grube; Uniparker-Systeme nutzen eine Grube und halten so die Gebäudehöhe niedrig.', 'Les systèmes Parkline n’ont pas besoin de fosse ; les systèmes Uniparker utilisent une fosse pour limiter la hauteur du bâtiment.', 'Los sistemas Parkline no necesitan foso; los Uniparker usan un foso para mantener baja la altura del edificio.'],
 'Model': ['Modell', 'Modèle', 'Modelo'], 'Series': ['Serie', 'Série', 'Serie'], 'Levels': ['Ebenen', 'Niveaux', 'Niveles'],
 'Pit': ['Grube', 'Fosse', 'Foso'], 'Columns at the entry': ['Stützen an der Einfahrt', 'Poteaux à l’entrée', 'Columnas en la entrada'],
 'Cars: smallest unit / per power unit': ['Autos: kleinste Einheit / pro Aggregat', 'Voitures : plus petite unité / par groupe', 'Coches: unidad mínima / por grupo'],
 'Yes': ['Ja', 'Oui', 'Sí'], 'No': ['Nein', 'Non', 'No'],
 'Planning data per model. Clear heights, pit depths and widths are in the technical datasheet; binding dimensions follow in the project-specific offer.': ['Planungsdaten je Modell. Lichte Höhen, Grubentiefen und Breiten stehen im technischen Datenblatt; verbindliche Maße folgen im projektbezogenen Angebot.', 'Données de planification par modèle. Hauteurs libres, profondeurs de fosse et largeurs figurent dans la fiche technique ; les dimensions contractuelles suivent dans l’offre du projet.', 'Datos de planificación por modelo. Las alturas libres, profundidades de foso y anchos figuran en la ficha técnica; las medidas vinculantes se indican en la oferta del proyecto.'],
 'Which model fits?': ['Welches Modell passt?', 'Quel modèle choisir ?', '¿Qué modelo encaja?'],
 FIT[0]: ['Kein Aushub möglich: Parkline N5102 oder N5502 (2 Ebenen), N5803 (3 Ebenen).', 'Pas d’excavation possible : Parkline N5102 ou N5502 (2 niveaux), N5803 (3 niveaux).', 'Sin posibilidad de excavar: Parkline N5102 o N5502 (2 niveles), N5803 (3 niveles).'],
 FIT[1]: ['Breite Einfahrt ohne Stützen: N5102, N5202 oder N5303.', 'Entrée large sans poteaux : N5102, N5202 ou N5303.', 'Entrada amplia sin columnas: N5102, N5202 o N5303.'],
 FIT[2]: ['Geringe Gebäudehöhe mit Grube: Uniparker N5202.', 'Faible hauteur de bâtiment avec fosse : Uniparker N5202.', 'Poca altura de edificio con foso: Uniparker N5202.'],
 FIT[3]: ['Die meisten Autos pro Fläche mit Grube: Uniparker N5303, bis zu 29 Autos pro Aggregat.', 'Le plus de voitures par emprise avec fosse : Uniparker N5303, jusqu’à 29 voitures par groupe.', 'El máximo de coches por superficie con foso: Uniparker N5303, hasta 29 coches por grupo.'],
 FIT[4]: ['Begrenzte Höhe, tiefe Grube möglich: Uniparker N5403 mit zwei Ebenen unter der Erde.', 'Hauteur limitée, fosse profonde possible : Uniparker N5403 avec deux niveaux en sous-sol.', 'Altura limitada y foso profundo posible: Uniparker N5403 con dos niveles bajo tierra.'],
 'Installed': ['Eingebaut', 'Installé', 'Instalado'],
 'Photos from an installation.': ['Fotos aus einer Anlage.', 'Photos d’une installation.', 'Fotos de una instalación.'],
 'Metal mesh sliding gates in front of the system': ['Schiebetore aus Metallgitter vor der Anlage', 'Portes coulissantes grillagées devant le système', 'Puertas correderas de malla metálica delante del sistema'],
 'Lifting platforms above, sliding platforms below': ['Oben Hubplattformen, unten Schiebeplattformen', 'Plateformes de levage en haut, plateformes coulissantes en bas', 'Plataformas elevadoras arriba, deslizantes abajo'],
 'Upper level: lifting platforms': ['Obere Ebene: Hubplattformen', 'Niveau supérieur : plateformes de levage', 'Nivel superior: plataformas elevadoras'],
 'Platforms of trapezoidal sheet': ['Plattformen aus Trapezblech', 'Plateformes en tôle trapézoïdale', 'Plataformas de chapa trapezoidal'],
 'Sliding platforms on the entrance level': ['Schiebeplattformen auf der Einfahrtsebene', 'Plateformes coulissantes au niveau d’entrée', 'Plataformas deslizantes en el nivel de entrada'],
 'Entrance level with the gates open': ['Einfahrtsebene mit geöffneten Toren', 'Niveau d’entrée, portes ouvertes', 'Nivel de entrada con las puertas abiertas'],
 'Everything from a single source: planning, development, production, installation and maintenance.': ['Alles aus einer Hand: Planung, Entwicklung, Produktion, Montage und Wartung.', 'Tout d’un seul interlocuteur : conception, développement, production, installation et maintenance.', 'Todo de un mismo proveedor: planificación, desarrollo, producción, instalación y mantenimiento.'],
 'Download the technical datasheet (PDF, imperial units)': ['Technisches Datenblatt herunterladen (PDF, US-Einheiten)', 'Télécharger la fiche technique (PDF, unités impériales)', 'Descargar la ficha técnica (PDF, unidades imperiales)'],
 'Plan your project with us →': ['Projekt mit uns planen →', 'Planifier votre projet avec nous →', 'Planifique su proyecto con nosotros →'],
}
rep('var D={', 'var D=' + json.dumps(T, ensure_ascii=False)[:-1] + ', ')
open(dst, 'w', encoding='utf-8').write(h)
print('ok', round(len(h) / 1e6, 1), 'MB')
