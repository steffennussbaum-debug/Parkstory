# links_patch.py in.html out.html : every product card ends with the same kind of link, "Explore … →"
import json, sys
src, dst = sys.argv[1:3]
h = open(src, encoding='utf-8').read()
for a, b in (('<a class="pg-link" href="#how-it-works">How TilePark works →</a>', '<a class="pg-link" href="#how-it-works">Explore TilePark →</a>'),
             ('<a class="pg-link" href="#third-dimension">Try it: stack up to 4 levels →</a>', '<a class="pg-link" href="#third-dimension">Explore TilePark Automated Stackers →</a>')):
    assert h.count(a) == 1, a; h = h.replace(a, b)
T = {'Explore TilePark →': ['TilePark entdecken →', 'Découvrir TilePark →', 'Descubrir TilePark →'],
     'Explore TilePark Automated Stackers →': ['TilePark Automated Stackers entdecken →', 'Découvrir TilePark Automated Stackers →', 'Descubrir TilePark Automated Stackers →'],
     'Explore semi-automated systems →': ['Halbautomatische Systeme entdecken →', 'Découvrir les systèmes semi-automatiques →', 'Descubrir los sistemas semiautomáticos →']}
h = h.replace('var D={', 'var D=' + json.dumps(T, ensure_ascii=False)[:-1] + ', ', 1)
open(dst, 'w', encoding='utf-8').write(h); print('ok')
