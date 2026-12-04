# clean_patch.py public/overhaul public/overhaul-cleaned
# "Overhaul Cleaned": the overhaul without redundant chapters, for a clean journey. Pages in the output folder use
# the photos, films and fonts of ../overhaul (no second copy in the repository).
#   removed: A decision for decades (repeats Comparing systems), Cost and scale (cost and area per car are in the tour,
#   calculator, case study and FAQ), Included with every TilePark (repeats app and EV), Tower experience (repeats
#   References), Follow installations (placeholder), Engineering ownership + Three traditions (repeat Made locally
#   and The founders), Request your study (second upload form; Plan your garage replaces it, after the examples).
import os, re, shutil, sys
SRC, OUT = sys.argv[1:3]
PAGES = ['index.html', 'as-sent.html'] + ['design-%s.html' % c for c in 'abcdefgh']
GUIDES = [f for f in os.listdir(SRC) if f.endswith('.html') and f not in PAGES]
REMOVE_IDS = ['future-proof', 'economics', 'included', 'follow-installations', 'engineering-ownership', 'two-legacies', 'request']
RAIL_DROP = ['future-proof', 'economics', 'included', 'follow-installations', 'engineering-ownership', 'request']
RETARGET = {'future-proof': 'compare', 'economics': 'opportunity', 'included': 'app', 'follow-installations': 'working-projects',
            'engineering-ownership': 'made-locally', 'two-legacies': 'different-approach', 'request': 'plan-garage'}
TAG = re.compile(r'<(/?)([a-zA-Z][a-zA-Z0-9]*)\b[^>]*?(/?)>')

def element_span(h, start):
    """start: index of '<' of an element; returns end index after its closing tag (same-name nesting counted)."""
    m = TAG.match(h, start); name = m.group(2).lower(); depth = 0; pos = start
    while True:
        m = TAG.search(h, pos)
        if m.group(2).lower() == name:
            if m.group(1): depth -= 1
            elif not m.group(3): depth += 1
            if depth == 0: return m.end()
        if m.group(2).lower() in ('script', 'style') and not m.group(1):
            pos = h.index('</' + m.group(2), m.end()); continue
        pos = m.end()

def cut(h, eid):
    k = h.find('id="%s"' % eid)
    if k < 0: return h, None
    s = h.rfind('<', 0, k); e = element_span(h, s)
    assert '<script' not in h[s:e], eid
    return h[:s] + h[e:], h[s:e]

def assets(h):  # point to the shared media of ../overhaul
    h = re.sub(r'(?<![\w/.-])(assets|fonts)/', r'../overhaul/\1/', h)
    h = re.sub(r'(?<![\w/.-])(guides\.css|guide-c\d\.jpg)', r'../overhaul/\1', h)
    return h

def retarget(h):
    for a, b in RETARGET.items():
        h = h.replace('href="#%s"' % a, 'href="#%s"' % b).replace('index.html#%s"' % a, 'index.html#%s"' % b)
    return h

os.makedirs(OUT, exist_ok=True)
for pg in PAGES:
    h = open(os.path.join(SRC, pg), encoding='utf-8').read()
    # Plan your garage moves to the place of the old request form (after the examples)
    h, garage = cut(h, 'plan-garage'); assert garage
    k = h.find('id="request"'); s = h.rfind('<', 0, k); h = h[:s] + garage + h[s:]
    for eid in REMOVE_IDS:
        h, _ = cut(h, eid); assert _ is not None, (pg, eid)
    # Tower experience block inside the Tower details
    k = h.find('<p class="hiw-eyebrow">Tower experience</p>'); s = h.rfind('<div class="tw-sec tr-sec"', 0, k)
    assert 0 < s < k, pg; h = h[:s] + h[element_span(h, s):]
    # menu: drop removed chapters, Plan your garage after Examples
    for eid in RAIL_DROP:
        h = re.sub(r'<li><a href="#%s"><span class="t">[^<]*</span>(?:<span class="hr-tag">[^<]*</span>)?</a></li>' % eid, '', h)
    li = '<li><a href="#plan-garage"><span class="t">Plan your garage</span></a></li>'
    assert h.count(li) == 1, pg; h = h.replace(li, '')
    ex = re.search(r'<li><a href="#feas-examples"><span class="t">[^<]*</span></a></li>', h); h = h[:ex.end()] + li + h[ex.end():]
    h = retarget(h)
    # the FAQ link that led to "A decision for decades" now leads to the comparison
    old = 'See why parking is an infrastructure decision →'
    assert h.count('>' + old + '<') == 1, pg
    h = h.replace('>' + old + '<', '>Compare the systems →<')
    h = h.replace('var D={', 'var D={"Compare the systems →": ["Systeme vergleichen →", "Comparer les systèmes →", "Comparar los sistemas →"], ', 1)
    def title(m):
        t = m.group(1); suf = t.split(' · ', 1)[1] if ' · ' in t else ''
        return '<title>Parkstory Overhaul Cleaned' + (' · ' + suf if suf else '') + '</title>'
    h = re.sub(r'<title>([^<]*)</title>', title, h, count=1)
    if re.search(r'<meta name="robots"[^>]*>', h): h = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex">', h, count=1)
    else: h = h.replace('</head>', '<meta name="robots" content="noindex"></head>', 1)
    open(os.path.join(OUT, pg), 'w', encoding='utf-8').write(assets(h))
for g in GUIDES:
    h = open(os.path.join(SRC, g), encoding='utf-8').read()
    open(os.path.join(OUT, g), 'w', encoding='utf-8').write(assets(retarget(h)))
print('pages', len(PAGES), 'guides', len(GUIDES))
