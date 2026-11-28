"""
Builds Parkstory's one-page site in every homepage design.

    python3 designs/build.py <source.html> <out-dir>

The source is Parkstory's own single-file page (for example Parkstory_13.html,
with images and videos embedded). Its content, structure and interactive
simulators stay exactly as they are. For each design this script

  1. moves embedded images and videos into <out-dir>/assets (shared by all),
  2. self-hosts the fonts and maps the page's font names ("Outfit", "Inter")
     onto the design's typefaces,
  3. recolours the page: CSS variables, plus the hard-coded colours in the
     page's CSS and scripts (inline SVG artwork such as the logo is untouched),
  4. adds the design's finishing rules (radii, weights, labels, cards),
  5. adds a small bar to switch between the designs.

Output: index.html (the page cleaned up), as-sent.html (untouched, for comparison)
and design-a.html ... design-g.html (each design, with the same clean-up).
"""

import base64
import hashlib
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, 'node_modules')

# ---------------------------------------------------------------- designs --
DESIGNS = [
    ('index', '0', 'Clean', 'The page as sent, cleaned up: one type family, calmer labels and panels'),
    ('as-sent', 'S', 'As sent', 'The page exactly as sent, for comparison'),
    ('design-a', 'A', 'Architectural Future', 'Minimal and bright, warm paper and oxide'),
    ('design-b', 'B', 'Technological Disruption', 'Cinematic dark, lime as signal'),
    ('design-c', 'C', 'Industrial Intelligence', 'Graphite, orange, engineering type'),
    ('design-d', 'D', 'Engineering Heritage', 'Light chronicle in the Parkstory CI'),
    ('design-e', 'E', 'Built by Parkstory', 'Shop-floor dark, bold type'),
    ('design-f', 'F', 'Proven Disruption', 'Dark CI with proven-mint accents'),
    ('design-g', 'G', 'TilePark Home', 'Night navy, lime and light Montserrat, after the TilePark home page'),
    ('design-h', 'H', 'TilePark Top Menu', 'Design G with a classic top menu bar and dropdowns'),
]

# Colours used by the source page, mapped per design (6-digit hex, lower case;
# an alpha suffix such as #07150fd9 is kept).
GREYS_WARM = {
    'c8dccf': 'd3cec5', 'a2beb0': '9b968e', 'c5d9cf': 'd3cec5', 'e6f0ea': 'ece8e1', 'a9c3b5': 'aaa49b',
    '8fb3a0': '8f8a82', '8fb8a2': '8f8a82', 'cfe0d6': 'd6d1c8', 'ddeae3': 'e2ddd5', '8fae9e': '8f8a82',
    'cbdbd3': 'd3cec5', '93b4a3': '938e86', 'aabeb4': 'aaa49b', '608774': '6f6a63', 'd9e1dd': 'dcd8d0',
    '7f9f8f': '838078', 'bbcdc4': 'c2bdb4',
}
GREYS_STEEL = {
    'c8dccf': 'cfd1d3', 'a2beb0': '8d9297', 'c5d9cf': 'c9cbcd', 'e6f0ea': 'e9e8e4', 'a9c3b5': '9da2a7',
    '8fb3a0': '8d9297', '8fb8a2': '8d9297', 'cfe0d6': 'd3d5d7', 'ddeae3': 'e1e2e3', '8fae9e': '8d9297',
    'cbdbd3': 'cfd1d3', '93b4a3': '8d9297', 'aabeb4': 'a3a8ad', '608774': '6b7075', 'd9e1dd': 'dcdddf',
    '7f9f8f': '7d8287', 'bbcdc4': 'bfc2c5',
}
GREYS_BLUE = {
    'c8dccf': 'c9d0d9', 'a2beb0': '8f99a7', 'c5d9cf': 'c9d0d9', 'e6f0ea': 'e6e9ee', 'a9c3b5': '9aa4b2',
    '8fb3a0': '8f99a7', '8fb8a2': '8f99a7', 'cfe0d6': 'c9d0d9', 'ddeae3': 'dde2e8', '8fae9e': '8f99a7',
    'cbdbd3': 'c9d0d9', '93b4a3': '8f99a7', 'aabeb4': 'a3acb8', '608774': '67717f', 'd9e1dd': 'd8dde3',
    '7f9f8f': '7d8796', 'bbcdc4': 'bcc4ce',
}
HEX = {
    'design-a': {
        '07150f': '161615', '040d09': '0e0e0d', '0f261b': '22211f', '0b1f16': '161615', '0d1e16': '1b1a18',
        '0d2219': '1d1c1a', '2e4f3f': '3a3835', '23784a': '2f6b3a', '1f6b3f': '24552d', '267d45': '3a7a45',
        '2f9452': '2f6b3a', 'b8f03c': 'a9d07c', 'a6e36b': 'c3dea4', '5ee3a1': 'a9d07c', 'f6f3ea': 'f3f1ec',
        'eef0e6': 'e9e5dc', 'e4ede8': 'ebe7df', '284637': '2d2b28', '4b6558': '6b6862', '5f7a6c': '77736c',
        '2c3e35': '2d2b28', '3a4c43': '45423d', **GREYS_WARM,
    },
    'design-c': {
        '07150f': '0e1012', '040d09': '0a0b0c', '0f261b': '22262a', '0b1f16': '0e1012', '0d1e16': '16191c',
        '0d2219': '181b1e', '2e4f3f': '3a3f44', '23784a': 'ff5b1f', '1f6b3f': 'd9461a', '267d45': 'ff7a45',
        '2f9452': 'ff5b1f', 'b8f03c': 'ff5b1f', 'a6e36b': 'ff8a5c', '5ee3a1': 'ff8a5c', **GREYS_STEEL,
    },
    'design-d': {'f6f3ea': 'f2f0e9', 'eef0e6': 'e8e5db', '23784a': '3f6b1a', '1f6b3f': '3f6b1a', '267d45': '4a7a20'},
    'design-e': {'07150f': '0c120e', '040d09': '090e0b', '0f261b': '16211a', '0b1f16': '0c120e'},
    'design-f': {},
    'design-b': {},
    'design-g': {
        '07150f': '141a24', '040d09': '0c1016', '0f261b': '1a212c', '0b1f16': '141a24', '0d1e16': '1a212c',
        '0d2219': '1c2738', '2e4f3f': '2b3c58', '23784a': '94ba3e', '1f6b3f': '7fa332', '267d45': 'b4d85a',
        '2f9452': '94ba3e', 'b8f03c': '94ba3e', 'a6e36b': 'b4d85a', '5ee3a1': 'b4d85a', '284637': '2b3c58',
        '2c3e35': 'c9d0d9', '3a4c43': 'c9d0d9', '4b6558': '8f99a7', '5f7a6c': '8f99a7', **GREYS_BLUE,
    },
}
HEX['design-h'] = HEX['design-g']
DARK = {'design-b', 'design-c', 'design-e', 'design-f', 'design-g', 'design-h'}

# --------------------------------------------------------------- tokens ----
TOKENS = {
    'design-a': """
  --navy:#161615; --navy-deep:#0e0e0d; --navy-lift:#22211f;
  --green:#2f6b3a; --green-bright:#a9d07c; --green-ink:#24552d; --green-hover:#3a7a45;
  --green-wash:#2f6b3a14; --green-edge:#2f6b3a40;
  --bg:#f3f1ec; --surface:#fbfaf7; --surface-2:#e9e5dc;
  --ink:#121212; --text:#2d2b28; --muted:#6b6862; --line:#1212121f; --line-soft:#12121212;
  --r:2px; --r-lg:2px; --r-sm:2px; --card-sh:none;""",
    'design-b': """
  --navy:#07150f; --navy-deep:#040d09; --navy-lift:#0f261b;
  --green:#b8f03c; --green-bright:#b8f03c; --green-ink:#b8f03c;
  --green-wash:#b8f03c14; --green-edge:#b8f03c4d;
  --bg:#040d09; --surface:#07150f; --surface-2:#0f261b;
  --ink:#ffffff; --text:#c5d9cf; --muted:#a2beb0; --line:#ffffff1a; --line-soft:#ffffff12;
  --r:4px; --r-lg:4px; --r-sm:3px; --card-sh:none;""",
    'design-c': """
  --navy:#0e1012; --navy-deep:#0a0b0c; --navy-lift:#22262a;
  --green:#ff5b1f; --green-bright:#ff5b1f; --green-ink:#ff5b1f; --green-hover:#ff7a45;
  --green-wash:#ff5b1f14; --green-edge:#ff5b1f55; --amber:#ffb020;
  --bg:#141618; --surface:#1b1e21; --surface-2:#202428;
  --ink:#e9e8e4; --text:#c9c8c3; --muted:#8d9297; --line:#ffffff1f; --line-soft:#ffffff12;
  --r:0px; --r-lg:0px; --r-sm:0px; --card-sh:none;""",
    'design-d': """
  --green:#3f6b1a; --green-ink:#3f6b1a; --green-hover:#4a7a20;
  --green-wash:#3f6b1a12; --green-edge:#3f6b1a3d;
  --bg:#f2f0e9; --surface:#ffffff; --surface-2:#e8e5db;
  --ink:#0b1a13; --text:#2a3b32; --muted:#4e5f57; --line:#0b1a1324; --line-soft:#0b1a1314;
  --r:4px; --r-lg:6px; --r-sm:3px; --card-sh:none;""",
    'design-e': """
  --navy:#0c120e; --navy-deep:#090e0b; --navy-lift:#16211a;
  --green:#b8f03c; --green-bright:#b8f03c; --green-ink:#b8f03c;
  --green-wash:#b8f03c12; --green-edge:#b8f03c55;
  --bg:#090e0b; --surface:#101813; --surface-2:#16211a;
  --ink:#ffffff; --text:#cddbd3; --muted:#a2b5aa; --line:#ffffff1a; --line-soft:#ffffff10;
  --r:2px; --r-lg:2px; --r-sm:2px; --card-sh:none;""",
    'design-f': """
  --navy:#07150f; --navy-deep:#040d09; --navy-lift:#0f261b;
  --green:#5ee3a1; --green-bright:#b8f03c; --green-ink:#5ee3a1;
  --green-wash:#5ee3a112; --green-edge:#5ee3a14d;
  --bg:#040d09; --surface:#040d09; --surface-2:#07150f;
  --ink:#ffffff; --text:#c5d9cf; --muted:#a2beb0; --line:#ffffff24; --line-soft:#ffffff14;
  --r:4px; --r-lg:4px; --r-sm:3px; --card-sh:none;""",
    'design-g': """
  --navy:#141a24; --navy-deep:#0c1016; --navy-lift:#1a212c;
  --green:#94ba3e; --green-bright:#94ba3e; --green-ink:#b4d85a; --green-hover:#b4d85a;
  --green-wash:#94ba3e14; --green-edge:#94ba3e59;
  --bg:#141a24; --surface:#1a212c; --surface-2:#1c2738;
  --ink:#f3f5f7; --text:#c9d0d9; --muted:#8f99a7; --line:#ffffff1f; --line-soft:#ffffff14;
  --r:14px; --r-lg:14px; --r-sm:6px; --card-sh:none;""",
}
TOKENS['design-h'] = TOKENS['design-g']
# the DNA part of the page (.gx) has its own colour variables
GX_DARK = """
.gx{--paper:var(--bg);--paper-2:var(--surface-2);--ink:var(--ink);--mid:var(--muted);--rule:var(--line);
  --green:var(--green);--text:var(--text)}"""
GX_A = """
.gx{--paper:#f3f1ec;--paper-2:#e9e5dc;--ink:#121212;--mid:#6b6862;--rule:#1212121f;--green:#2f6b3a}"""

# The page's headings and small labels, as its own typography layer lists them.
# Wrapped in :is() with html body so these rules win over that layer.
H = ('html body :is(main h1,main h2,main h3,.bs-claim,.opp-h,.loc-h,.opp-feas-h,.part-open h2,.cd-h2,.fab-h,.motto,'
     '.opp-qh,.fut-sub,.fut-qh,.cd-ledger-n,.cd-uptime-n,.nat-tag,.loc-c h3,.opp-q b,.nat-eng b,.fut-cards b,.fut-cmp h3,'
     '.pl-offer h3,.sg-steps b,.pb figcaption b,.cmp-h,.eng-h)')
E = ('html body :is(.hiw-eyebrow,.opp-eye,.opp-k,.loc-eye,.sg-eye,.pl-eye,.part-k,.tour-eye,.cd-label,.bs-eye,.nat-eye,'
     '.pf .pl-eye,.fut-st,.nw-evid-h,.cmp-eye,.eng-k,.nw-track-k)')

# Clean-up, applied to every version except "As sent": one type family (Outfit for headings, Inter for
# text and labels), one label style, flat cards, plain dark panels and a comfortable line length.
CLEAN = f"""
{H}{{font-family:"Outfit","Inter",Arial,sans-serif!important;font-stretch:100%!important;font-weight:600!important;letter-spacing:-.025em!important}}
{E}{{font-family:"Inter",Arial,sans-serif!important;text-transform:uppercase!important;letter-spacing:.12em!important;font-weight:600!important;font-size:.74rem!important}}
html body :is(.part-open,.sg,.nat,.pf,.loc-box,.fut-urg){{background-image:none!important}}
html body :is(.card,.pc,.opp-note,.gx .cd-rail,.gx .cd-plant){{box-shadow:none!important}}
main section p{{max-width:72ch}}
"""

# design finishing rules, applied after the page's own CSS
EXTRA_RAW = {
    'design-a': """
{H}{font-weight:600!important;letter-spacing:-.03em}
{HE}{font-family:"PS Serif",Georgia,serif!important;font-style:italic!important;font-weight:400!important;letter-spacing:-.01em}
{E}{color:var(--muted)!important;letter-spacing:.16em}
.card,.pc,.opp-q>div,.fut-cmp>div,.gx .cd-rail,.gx .cd-plant{box-shadow:none!important;border:1px solid var(--line)!important}
.btn,.btn-primary,.cta-b1,.opp-cta a{border-radius:0!important}""",
    'design-b': """
{H}{font-weight:500!important;letter-spacing:-.035em}
{E}{color:var(--muted)!important;letter-spacing:.14em}
.card,.pc,.opp-q>div,.fut-cmp>div,.opp-note,.gx .cd-rail,.gx .cd-plant{box-shadow:none!important;border:1px solid var(--line)!important}
section{border-color:var(--line)}""",
    'design-c': """
{H}{font-weight:600!important;letter-spacing:-.02em}
.hiw-eyebrow,.who,.lbl,.cd-label,.cd-kicker{font-family:"PS Mono",ui-monospace,monospace!important;color:var(--green)!important;letter-spacing:.08em}
.card,.pc,.opp-q>div,.fut-cmp>div,.opp-note,.gx .cd-rail,.gx .cd-plant{box-shadow:none!important;border:1px solid var(--line)!important}
.btn,.btn-primary,.cta-b1,.opp-cta a{border-radius:0!important}""",
    'design-d': """
{H}{font-weight:500!important;letter-spacing:-.03em}
{E}{display:flex;align-items:center;gap:.7rem;color:var(--muted)!important}
{EB}{content:"";flex:none;width:10px;height:10px;border-radius:50%;background:#b8f03c;box-shadow:0 0 0 1px #0b1a13}
.card,.pc,.opp-q>div,.fut-cmp>div,.gx .cd-rail,.gx .cd-plant{box-shadow:none!important;border:1px solid var(--line)!important}""",
    'design-e': """
{H}{font-weight:700!important;letter-spacing:-.04em}
{E}{display:inline-block;border:1px solid #b8f03c73;padding:.35rem .7rem;border-radius:2px;color:#b8f03c!important}
.card,.pc,.opp-q>div,.fut-cmp>div,.opp-note,.gx .cd-rail,.gx .cd-plant{box-shadow:none!important;border:1px solid var(--line)!important}
.btn,.btn-primary,.cta-b1,.opp-cta a{border-radius:2px!important}""",
    'design-f': """
{H}{font-weight:500!important;letter-spacing:-.035em}
{HE}{color:#b8f03c!important}
{E}{color:#5ee3a1!important;letter-spacing:.14em}
.card,.pc,.opp-q>div,.fut-cmp>div,.opp-note,.gx .cd-rail,.gx .cd-plant{box-shadow:none!important;background:transparent!important;border:1px solid var(--line)!important}""",
    'design-g': """
{H}{font-family:"PS Display","Outfit",sans-serif!important;font-weight:400!important;letter-spacing:-.01em!important}
html body :is(main h3,.g-x h3){font-family:"Outfit","Inter",sans-serif!important;font-weight:600!important;letter-spacing:-.015em!important}
{HE}{color:#94ba3e!important;font-style:normal!important}
{E}{font-family:"PS Mono",ui-monospace,monospace!important;text-transform:none!important;letter-spacing:0!important;font-weight:500!important;font-size:.8rem!important;color:#94ba3e!important}
html body main :is(p,li){font-family:"PS Display","Inter",sans-serif}
.card,.pc,.opp-q>div,.fut-cmp>div,.opp-note,.gx .cd-rail,.gx .cd-plant{box-shadow:none!important;background:#1a212c!important;border:1px solid var(--line)!important;border-radius:14px!important}
.btn,.btn-primary,.cta-b1,.opp-cta a,.tour-play,.rgc-play,.ov-ctas a{border-radius:999px!important}
html body .part-open{background:radial-gradient(55% 80% at 50% 35%,#36496b 0%,#25334c 45%,#1c2738 100%)!important}
html body :is(.sg,.pf,.nat){background:radial-gradient(60% 70% at 55% 45%,#0f2142 0%,#0b1220 55%,#0a0d12 100%)!important}
.snav{background:rgb(14 18 25 / 72%)!important;backdrop-filter:blur(14px) saturate(140%);-webkit-backdrop-filter:blur(14px) saturate(140%);border-bottom:1px solid #ffffff1f}
.g-progress{position:fixed;left:0;top:0;height:2px;width:100%;background:#94ba3e;transform-origin:left;transform:scaleX(0);z-index:2147482000;pointer-events:none}
::selection{background:#94ba3e;color:#10150a}
html body :is(.plx,.crx){--bg:#141a24;--surface:#1a212c;--surface-2:#1c2738;--ink:#f3f5f7;--text:#c9d0d9;--muted:#8f99a7;--line:#ffffff1f;--line-soft:#ffffff14;--green-ink:#b4d85a;--card-sh:none}
html body .plx .pl-sec.tint{background:radial-gradient(50% 55% at 30% 40%,#33476a 0%,#1f2b40 45%,#161d29 100%)}
html body .plx :is(input,select,textarea){background:rgb(12 17 26 / 35%)!important;color:#f3f5f7!important;border-color:#ffffff24!important}
html body .nw-ph{background:#1a212c80!important;border-color:#ffffff2e!important}
html body .nw-phbox{background:#ffffff08!important;color:#ffffff55!important}""",
}

EXTRA_RAW['design-h'] = EXTRA_RAW['design-g'] + """
.hx{position:fixed;left:0;right:0;top:0;z-index:49;height:64px;display:flex;align-items:center;gap:14px;padding:0 clamp(16px,2.6vw,40px);border-bottom:1px solid transparent;transition:background .4s,border-color .4s,transform .45s cubic-bezier(.22,1,.36,1)}
.hx.hx-solid,.hx.hx-menu{background:rgb(14 18 25 / 80%);-webkit-backdrop-filter:blur(14px) saturate(140%);backdrop-filter:blur(14px) saturate(140%);border-color:#ffffff1f}
.hx.hx-hide{transform:translateY(-100%)}
.hx-logo{flex:none;display:block}.hx-logo img{height:24px;width:auto;display:block}
.hx-nav{display:flex;align-items:center;gap:0;flex:1;min-width:0}
.hx-item{position:relative;flex:none}
.hx-top{position:relative;display:inline-flex;align-items:center;gap:5px;padding:8px 9px;white-space:nowrap;text-align:left;font:600 13px/1.15 "Outfit","Inter",sans-serif;color:#f3f5f7;text-decoration:none;transition:color .25s}
.hx-top:after{content:"";position:absolute;left:9px;right:20px;bottom:3px;height:1.5px;background:#94ba3e;transform:scaleX(0);transform-origin:right;transition:transform .4s cubic-bezier(.22,1,.36,1)}
.hx-item:hover>.hx-top:after,.hx-item.cur>.hx-top:after{transform:scaleX(1);transform-origin:left}
.hx-item.cur>.hx-top{color:#94ba3e}
.hx-wrap .hx-nav .hx-top .tx{display:block;white-space:normal;max-width:var(--txw,12em)}
.hx-top .cv{font-size:9px;opacity:.6;transition:transform .3s}
.hx-item:hover .cv,.hx-item.open .cv{transform:rotate(180deg)}
.hx-dd{position:absolute;left:-6px;top:100%;margin-top:10px;width:320px;padding:14px;border-radius:14px;background:#1a212c;border:1px solid #ffffff1f;box-shadow:0 30px 50px -25px #000c;opacity:0;visibility:hidden;transform:translateY(-6px);transition:opacity .25s,transform .35s,visibility 0s .35s;white-space:normal}
.hx-dd:before{content:"";position:absolute;left:0;right:0;top:-12px;height:12px}
.hx-dd{transition:opacity .2s,transform .3s,visibility 0s .3s}
.hx-item.open>.hx-dd,.hx-item:focus-within>.hx-dd{opacity:1;visibility:visible;transform:none;transition:opacity .25s,transform .35s}
.hx-item:nth-last-child(-n+3) .hx-dd{left:auto;right:-6px}
.hx-dd-d{font:400 12.5px/1.5 "PS Display","Inter",sans-serif;color:#8f99a7;margin:0 0 8px;padding:0 10px 10px;border-bottom:1px solid #ffffff14}
.hx-dd a{display:block;padding:8px 10px;border-radius:8px;color:#e6e9ee;text-decoration:none;font:500 13.5px/1.3 "Inter",sans-serif}
.hx-dd a:hover{background:#ffffff0d;color:#fff}
.hx-dd a.sim{display:inline-flex;align-items:center;gap:5px;margin:0 0 4px 10px;padding:3px 9px;border-radius:999px;font:600 11px/1.3 "Inter",sans-serif;color:#94ba3e;border:1px solid #94ba3e59}
.hx-dd a.sim:hover{background:#94ba3e;color:#11160a}
.hx-dd a .tag{display:block;font:500 10px/1.4 "PS Mono",monospace;color:#8f99a7;margin-top:2px}
.hx-item.hx-cta{margin-left:8px}
.hx-item.hx-cta>.hx-top{border:1px solid #94ba3e;border-radius:999px;padding:9px 16px}
.hx-wrap .hx-nav .hx-cta .hx-top .tx{white-space:nowrap;max-width:none}
.hx-item.hx-cta>.hx-top:after{display:none}
.hx-item.hx-cta>.hx-top:hover{background:#94ba3e;color:#11160a}
.hx-set{position:relative;flex:none}
.hx-set>button{display:inline-flex;align-items:center;gap:6px;height:34px;padding:0 12px;border:1px solid #ffffff38;border-radius:999px;background:#ffffff0a;color:#f3f5f7;font:600 11.5px/1 "Outfit","Inter",sans-serif;cursor:pointer}
.hx-set>button:hover{border-color:#94ba3e}
.hx-set .hx-dd{left:auto;right:0;width:auto;min-width:210px}
.hx-set .k{display:block;font:500 10px/1 "PS Mono",monospace;color:#8f99a7;margin:4px 4px 8px}
.hx-set .grp{display:flex;padding:3px;border:1px solid #ffffff24;border-radius:999px;margin-bottom:12px}
.hx-set .grp button{flex:1;border:0;background:none;cursor:pointer;color:#c9d0d9;font:600 11px/1 "Outfit","Inter",sans-serif;padding:7px 10px;border-radius:999px}
.hx-set .grp button[aria-pressed=true]{background:#94ba3e;color:#10150a}
.hx-units{display:contents}
.hx-units button{border:0;background:none;cursor:pointer;color:#c9d0d9;font:600 10.5px/1 "Outfit","Inter",sans-serif;padding:5px 9px;border-radius:999px;transition:background .3s,color .3s}
.hx-units button[aria-pressed=true]{background:#94ba3e;color:#10150a}
.hx-burger{display:none;flex:none;margin-left:auto;width:40px;height:40px;border:1px solid #ffffff38;border-radius:999px;background:none;position:relative;cursor:pointer}
.hx-burger span{position:absolute;left:12px;right:12px;height:1.5px;background:#f3f5f7;transition:transform .35s,opacity .2s}
.hx-burger span:nth-child(1){top:15px}.hx-burger span:nth-child(2){top:19px}.hx-burger span:nth-child(3){top:23px}
.hx-menu .hx-burger span:nth-child(1){transform:translateY(4px) rotate(45deg)}.hx-menu .hx-burger span:nth-child(2){opacity:0}.hx-menu .hx-burger span:nth-child(3){transform:translateY(-4px) rotate(-45deg)}
.hx.hx-compact .hx-nav{display:none}.hx.hx-compact .hx-burger{display:block}.hx.hx-compact .hx-set{margin-left:auto}.hx.hx-compact .hx-burger{margin-left:0}
.hx.hx-compact.hx-menu .hx-nav{display:grid;position:fixed;left:0;right:0;top:64px;max-height:calc(100dvh - 64px);overflow:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));align-items:start;gap:22px 18px;padding:22px clamp(16px,3vw,40px) 30px;background:rgb(14 18 25 / 97%);border-bottom:1px solid #ffffff1f;white-space:normal}
.hx-compact.hx-menu .hx-nav .hx-dd{position:static;width:auto;opacity:1;visibility:visible;transform:none;margin:4px 0 0;padding:0;background:none;border:0;box-shadow:none}
.hx-compact.hx-menu .hx-dd-d,.hx-compact .cv{display:none}
.hx-compact.hx-menu .hx-item.hx-cta{margin-left:0}
.lang-sw{transition:transform .45s cubic-bezier(.22,1,.36,1)}
@media (width>600px){html body .lang-sw{display:none!important}}
@media (min-width:1181px),(min-width:721px) and (not (any-pointer:coarse)){html body .dz{top:auto;bottom:14px;left:16px;transform:none}html body .dz.dz-away{transform:translateY(160%)}}
@media (width>600px){html body .hr-rail,html body .hr-tab{display:none!important}html body .hr-shell{grid-template-columns:minmax(0,1fr)!important}}
@media (width<=600px){.hx{display:none!important}}"""

HE = 'html body :is(main h1,main h2,main h3) em'
EXTRA = {k: v.replace('{H}', H).replace('{HE}', HE).replace('{EB}', E[:-1] + ')::before').replace('{E}', E)
         for k, v in EXTRA_RAW.items()}

# ---------------------------------------------------------------- fonts ----
FONT_FILES = {
    'outfit.woff2': '@fontsource-variable/outfit/files/outfit-latin-wght-normal.woff2',
    'outfit-ext.woff2': '@fontsource-variable/outfit/files/outfit-latin-ext-wght-normal.woff2',
    'inter.woff2': '@fontsource-variable/inter/files/inter-latin-wght-normal.woff2',
    'inter-ext.woff2': '@fontsource-variable/inter/files/inter-latin-ext-wght-normal.woff2',
    'inter-tight.woff2': '@fontsource-variable/inter-tight/files/inter-tight-latin-wght-normal.woff2',
    'montserrat.woff2': '@fontsource-variable/montserrat/files/montserrat-latin-wght-normal.woff2',
    'montserrat-ext.woff2': '@fontsource-variable/montserrat/files/montserrat-latin-ext-wght-normal.woff2',
    'jetbrains-mono.woff2': '@fontsource-variable/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2',
    'newsreader-italic.woff2': '@fontsource-variable/newsreader/files/newsreader-latin-wght-italic.woff2',
    **{
        f'plex-sans-{w}.woff2': f'@fontsource/ibm-plex-sans/files/ibm-plex-sans-latin-{w}-normal.woff2'
        for w in (400, 500, 600)
    },
    **{
        f'plex-mono-{w}.woff2': f'@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-{w}-normal.woff2'
        for w in (400, 500)
    },
}
LATIN_EXT = 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1EFF,U+20A0-20C0,U+2113,U+2C60-2C7F'


def face(names, file, weight='100 900', style='normal', ext=None):
    out = []
    for n in names:
        out.append(f'@font-face{{font-family:"{n}";src:url(fonts/{file}) format("woff2");font-weight:{weight};'
                   f'font-style:{style};font-display:swap}}')
        if ext:
            out.append(f'@font-face{{font-family:"{n}";src:url(fonts/{ext}) format("woff2");font-weight:{weight};'
                       f'font-style:{style};font-display:swap;unicode-range:{LATIN_EXT}}}')
    return '\n'.join(out)


DISPLAY = ['Outfit', 'Outfit Variable', 'Archivo']
TEXT = ['Inter', 'Inter Variable', 'IBM Plex Mono']


def fonts_for(slug):
    if slug == 'as-sent':
        return face(DISPLAY, 'outfit.woff2', ext='outfit-ext.woff2') + '\n' + face(TEXT, 'inter.woff2', ext='inter-ext.woff2')
    if slug == 'design-a':
        return face(DISPLAY + TEXT, 'inter-tight.woff2') + '\n' + face(['PS Serif'], 'newsreader-italic.woff2', style='italic')
    if slug == 'design-c':
        sans = DISPLAY + TEXT[:2]
        rows = [face(sans, f'plex-sans-{w}.woff2', weight=str(w)) for w in (400, 500, 600)]
        rows.append(face(sans, 'plex-sans-600.woff2', weight='700 900'))
        rows += [face(['PS Mono', 'IBM Plex Mono'], f'plex-mono-{w}.woff2', weight=str(w)) for w in (400, 500)]
        return '\n'.join(rows)
    if slug in ('design-g', 'design-h'):
        return '\n'.join([face(DISPLAY, 'outfit.woff2', ext='outfit-ext.woff2'), face(TEXT, 'inter.woff2', ext='inter-ext.woff2'),
                          face(['PS Display'], 'montserrat.woff2', ext='montserrat-ext.woff2'),
                          face(['PS Mono'], 'jetbrains-mono.woff2', weight='100 800')])
    return face(DISPLAY, 'outfit.woff2', ext='outfit-ext.woff2') + '\n' + face(TEXT, 'inter.woff2', ext='inter-ext.woff2')


# ------------------------------------------------------------ transforms ---
def map_hex(text, mapping):
    if not mapping:
        return text

    def sub(m):
        h = m.group(1).lower()
        return '#' + mapping.get(h, h) + (m.group(2) or '')

    return re.sub(r'#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?(?![0-9a-fA-F])', sub, text)


def light(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    # pale and unsaturated (cream, off-white, pale grey-green), not a bright accent such as lime
    return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.82 and max(r, g, b) - min(r, g, b) < 0.15


# corner radius per design: the page's rounded corners are capped at this value
RADIUS = {'design-a': 2, 'design-b': 6, 'design-c': 0, 'design-d': 8, 'design-e': 2, 'design-f': 6, 'design-g': 14, 'design-h': 14}


def cap_radius(css, cap):
    def one(v):
        n = float(v.group(1))
        return f'{min(n, cap):g}px' if n >= 6 else v.group(0)

    def decl(m):
        return m.group(1) + re.sub(r'(\d+(?:\.\d+)?)px', one, m.group(2))

    return re.sub(r'(border(?:-[a-z]+)*-radius:)([^;{}]*)', decl, css)


KNOBS = ('.zunits button.on', '.tg::after', '.vl-steps div::before')


def darken_light_sections(css):
    """In dark designs, hard-coded light surfaces and dark text become variables."""

    def rule(m):
        sel, body = m.group(1), m.group(2)
        if not any(k in sel for k in KNOBS):
            body = re.sub(r'background(-color)?:#fff(fff)?\b', r'background\1:var(--surface)', body)
            # any other plain light background (cream, pale green ...) becomes the page background
            body = re.sub(r'background(-color)?:#([0-9a-fA-F]{6})\b(?![0-9a-fA-F])',
                          lambda m: f'background{m.group(1) or ""}:var(--bg)' if light(m.group(2)) else m.group(0), body)
        body = re.sub(r'(?<![-\w])color:#(0b1f16|07150f)\b', 'color:var(--ink)', body) if not re.search(
            r'background:#b8f03c|background:var\(--green-bright\)|tour-play|cta-b1|bee-n|skip|tour-ch span|bs-nav a:hover', sel + body) else body
        body = re.sub(r'(?<![-\w])color:#(2c3e35|3a4c43|284637)\b', 'color:var(--text)', body)
        body = re.sub(r'(?<![-\w])color:#5f7a6c\b', 'color:var(--muted)', body)
        body = re.sub(r'(?<![-\w])color:#(23784a|1f6b3f)\b', 'color:var(--green)', body)
        body = re.sub(r'background(-color)?:#f6f3ea\b', r'background\1:var(--bg)', body)
        body = re.sub(r'background(-color)?:#(eef0e6|e4ede8)\b', r'background\1:var(--surface-2)', body)
        return sel + '{' + body + '}'

    return re.sub(r'([^{}]+)\{([^{}]*)\}', rule, css)


# Design H: a classic top menu bar built from the page's own contents menu. Every entry clicks the matching
# link in the (hidden) side menu, so the page's own navigation logic stays in charge.
TOPBAR_JS = r'''
addEventListener("DOMContentLoaded",function(){
 var rail=document.querySelector(".hr-rail");if(!rail)return;
 var bar=document.createElement("header");bar.className="hx";
 bar.innerHTML='<a class="hx-logo" href="#main" aria-label="Parkstory, back to top"></a><nav class="hx-nav" aria-label="Main"></nav><div class="hx-set hx-item"><button type="button" aria-haspopup="true"></button><div class="hx-dd"><span class="k">Language</span><div class="grp hx-langs"></div><span class="k">Units</span><div class="grp hx-units"></div></div></div><button class="hx-burger" type="button" aria-expanded="false" aria-label="Menu"><span></span><span></span><span></span></button>';
 document.body.insertBefore(bar,document.body.firstChild);
 var nav=bar.querySelector(".hx-nav"),units=bar.querySelector(".hx-units"),langs=bar.querySelector(".hx-langs"),burger=bar.querySelector(".hx-burger"),set=bar.querySelector(".hx-set"),setb=set.querySelector("button");
 var ol=document.querySelector(".lang-sw");
 function label(){var l=ol&&ol.querySelector('[aria-pressed="true"]'),u=units.querySelector('[aria-pressed="true"]');var K={en:["Language","Units"],de:["Sprache","Einheiten"],fr:["Langue","Unit\u00E9s"],es:["Idioma","Unidades"]}[l?l.dataset.l:"en"]||["Language","Units"];[].forEach.call(set.querySelectorAll(".k"),function(k,i){k.textContent=K[i]});setb.textContent=(l?l.textContent:"EN")+(u?" \u00B7 "+u.textContent:"")+" \u25BE";
  if(ol)[].forEach.call(langs.children,function(b,i){b.setAttribute("aria-pressed",ol.children[i].getAttribute("aria-pressed"))})}
 if(ol)[].forEach.call(ol.querySelectorAll("button"),function(ob){var b=document.createElement("button");b.type="button";b.textContent=ob.textContent;b.addEventListener("click",function(){ob.click();setTimeout(function(){label();build()},80)});langs.appendChild(b)});
 setb.addEventListener("click",function(e){e.stopPropagation();var o=!set.classList.contains("open");[].forEach.call(bar.querySelectorAll(".hx-item.open"),function(i){i.classList.remove("open")});set.classList.toggle("open",o)});
 var logo=rail.querySelector(".hr-logo img");if(logo)bar.querySelector(".hx-logo").appendChild(logo.cloneNode());
 bar.querySelector(".hx-logo").addEventListener("click",function(e){e.preventDefault();scrollTo({top:0,behavior:"instant"})});
 var lastTouch=false;addEventListener("pointerdown",function(e){lastTouch=e.pointerType!=="mouse"},true);
 var lock=0;function setMenu(o){bar.classList.toggle("hx-menu",o);burger.setAttribute("aria-expanded",o)}
 function closeAll(){[].forEach.call(nav.querySelectorAll(".hx-item.open"),function(i){i.classList.remove("open")});setMenu(false);if(document.activeElement&&bar.contains(document.activeElement))document.activeElement.blur()}
 function go(el){closeAll();el.click()}
 var ou=rail.querySelector(".un-tog");
 function syncUnits(){if(ou)[].forEach.call(units.children,function(b,i){b.setAttribute("aria-pressed",ou.children[i].getAttribute("aria-pressed"))});label()}
 if(ou){[].forEach.call(ou.querySelectorAll("button"),function(ob){var b=document.createElement("button");b.type="button";b.textContent=ob.textContent;b.addEventListener("click",function(){ob.click();setTimeout(syncUnits,30)});units.appendChild(b)});
  new MutationObserver(syncUnits).observe(ou,{subtree:true,attributes:true,attributeFilter:["aria-pressed"]})}syncUnits();
 var secs=[].slice.call(rail.querySelectorAll(".hr-sec"));
 function build(){
  nav.innerHTML="";
  secs.forEach(function(sec){
   var pa=sec.querySelector(".hr-pa");if(!pa)return;var pt=pa.querySelector(".pt"),pd=pa.querySelector(".pd");
   var it=document.createElement("div");it.className="hx-item"+(sec.dataset.part==="part-plan"?" hx-cta":"");it.dataset.part=sec.dataset.part;
   var top=document.createElement("a");top.className="hx-top";top.href="#!"+pa.getAttribute("href").slice(1);var tx=document.createElement("span");tx.className="tx";tx.textContent=(pt?pt.textContent:pa.textContent).trim();top.appendChild(tx);
   var dd=document.createElement("div");dd.className="hx-dd";
   if(pd&&pd.textContent.trim()){var d=document.createElement("p");d.className="hx-dd-d";d.textContent=pd.textContent.trim();dd.appendChild(d)}
   [].forEach.call(sec.querySelectorAll(".hr-ch>li>a"),function(a){
    var l=document.createElement("a");l.href="#!"+a.getAttribute("href").slice(1);
    if(a.classList.contains("hr-sim")){l.className="sim";l.textContent="▸ "+a.textContent.trim()}
    else{var t=a.querySelector(".t");l.textContent=(t?t.textContent:a.textContent).trim();var g=a.querySelector(".hr-tag");if(g){var s=document.createElement("span");s.className="tag";s.textContent=g.textContent.trim();l.appendChild(s)}}
    l.addEventListener("click",function(e){e.preventDefault();e.stopPropagation();go(a)});dd.appendChild(l)});
   if(dd.querySelector("a")){var cv=document.createElement("span");cv.className="cv";cv.setAttribute("aria-hidden","true");cv.textContent="▾";top.appendChild(cv);it.appendChild(top);it.appendChild(dd)}else it.appendChild(top);
   top.addEventListener("click",function(e){e.preventDefault();e.stopPropagation();
    var touch=!bar.classList.contains("hx-compact");
    if(touch&&dd.querySelector("a")&&!it.classList.contains("open")){[].forEach.call(nav.querySelectorAll(".hx-item.open"),function(i){i.classList.remove("open")});it.classList.add("open");return}
    go(pa)});
   nav.appendChild(it)});
  fit();active()}
 function over(){return nav.scrollWidth>nav.clientWidth+2}
 function tight(){[].forEach.call(nav.querySelectorAll(".tx"),function(t){var r=document.createRange();r.selectNodeContents(t);var w=0;[].forEach.call(r.getClientRects(),function(x){w=Math.max(w,x.width)});if(w)t.style.width=Math.ceil(w+1)+"px"})}
 function fit(){bar.classList.remove("hx-compact","hx-wrap");[].forEach.call(nav.querySelectorAll(".tx"),function(t){t.style.width=""});
  if(innerWidth<1000){bar.classList.add("hx-compact");return}
  if(over()){bar.classList.add("hx-wrap");var ok=false;["12em","10.5em","9em"].some(function(m){[].forEach.call(nav.querySelectorAll(".tx"),function(t){t.style.width=""});bar.style.setProperty("--txw",m);tight();ok=!over();return ok});if(!ok)bar.classList.add("hx-compact")}
  if(!bar.classList.contains("hx-compact"))setMenu(false)}
 burger.addEventListener("click",function(){setMenu(!bar.classList.contains("hx-menu"))});
 // mouse: open on hover, keep open for a moment after the pointer leaves
 var tm=null;function openOnly(it){[].forEach.call(bar.querySelectorAll(".hx-item.open"),function(i){if(i!==it)i.classList.remove("open")});it.classList.add("open")}
 bar.addEventListener("pointerover",function(e){if(e.pointerType!=="mouse"||bar.classList.contains("hx-compact"))return;var it=e.target.closest(".hx-item");if(!it||it.classList.contains("hx-set")||!it.querySelector(".hx-dd"))return;clearTimeout(tm);openOnly(it)});
 bar.addEventListener("pointerout",function(e){if(e.pointerType!=="mouse")return;var it=e.target.closest(".hx-item");if(!it||it.classList.contains("hx-set")||(e.relatedTarget&&it.contains(e.relatedTarget)))return;clearTimeout(tm);tm=setTimeout(function(){it.classList.remove("open")},550)});
 document.addEventListener("click",function(e){if(!set.contains(e.target))set.classList.remove("open");if(!bar.contains(e.target)){[].forEach.call(nav.querySelectorAll(".hx-item.open"),function(i){i.classList.remove("open")});setMenu(false)}});
 addEventListener("keydown",function(e){if(e.key==="Escape")closeAll()});
 function active(){var cur=null;secs.forEach(function(sec){var el=document.getElementById(sec.dataset.part);if(el&&el.offsetParent!==null&&el.getBoundingClientRect().top<innerHeight*.35)cur=sec.dataset.part});
  [].forEach.call(nav.children,function(i){i.classList.toggle("cur",i.dataset.part===cur)})}
 var ly=scrollY;addEventListener("scroll",function(){var y=scrollY;bar.classList.toggle("hx-solid",y>20);
  var open=bar.classList.contains("hx-menu")||nav.querySelector(".hx-item.open");
  ly=y;active()},{passive:true});
 addEventListener("resize",fit);
 build();if(document.fonts)document.fonts.ready.then(fit);
});
'''


def switcher(current):
    links = []
    for slug, letter, name, _ in DESIGNS:
        on = ' class="on" aria-current="page"' if slug == current else ''
        label = name if letter in '0S' else letter
        links.append(f'<a href="{slug}.html"{on} title="{name}"><b>{label}</b><span>{"" if letter in "0S" else name}</span></a>')
    cur = next(d for d in DESIGNS if d[0] == current)
    cur_label = cur[2] if cur[1] in '0S' else f'Design {cur[1]}'
    return f"""
<nav class="dz" aria-label="Designs"><button type="button" class="dz-btn" aria-expanded="false">{cur_label} ▴</button>{''.join(links)}</nav>
<script>
(function(){{var n=document.querySelector('.dz'),b=n&&n.querySelector('.dz-btn');if(!b)return;
b.addEventListener('click',function(){{var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)}});var ly=scrollY;addEventListener('scroll',function(){{var y=scrollY;n.classList.toggle('dz-away',y>ly&&y>120&&!n.classList.contains('open'));ly=y}},{{passive:true}});}})();
</script>
<style>
.dz{{position:fixed;left:50%;top:12px;transform:translateX(-50%);z-index:2147483000;display:flex;gap:2px;padding:4px;
  border-radius:999px;background:rgb(18 18 18 / 86%);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
  box-shadow:0 10px 30px -10px rgb(0 0 0 / 55%);font:500 12px/1 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
  max-width:calc(100vw - 20px)}}
.dz a{{display:inline-flex;align-items:center;gap:6px;padding:8px 11px;border-radius:999px;color:#e8e8e8;text-decoration:none;
  opacity:.75;white-space:nowrap}}
.dz a:hover{{opacity:1}}
.dz{{transition:transform .3s ease,opacity .3s}}
@media (min-width:1181px),(min-width:721px) and (not (any-pointer:coarse)){{.dz.dz-away{{transform:translate(-50%,-160%);opacity:0}}}}
.dz a.on{{background:#fff;color:#111;opacity:1}}
.dz a span{{display:none}}
.dz a.on span{{display:inline}}
.dz-btn{{display:none}}
@media (max-width:720px),(any-pointer:coarse) and (max-width:1180px){{
  .dz{{left:auto;top:auto;right:12px;bottom:12px;transform:none;flex-direction:column;align-items:stretch;border-radius:16px}}
  .dz-btn{{display:block;appearance:none;border:0;background:transparent;color:#fff;font:inherit;font-weight:600;padding:9px 12px;cursor:pointer}}
  .dz a{{display:none;border-radius:10px}}
  .dz.open a{{display:flex}}
  .dz.open a span{{display:inline}}
}}
@media print{{.dz{{display:none}}}}
</style>"""


def build(src, out):
    html = open(src, encoding='utf-8').read()
    os.makedirs(os.path.join(out, 'assets'), exist_ok=True)
    os.makedirs(os.path.join(out, 'fonts'), exist_ok=True)

    # 1. embedded media -> files
    seen = {}

    def media(m):
        mime, data = m.group(1), m.group(2)
        key = hashlib.sha1(data.encode()).hexdigest()[:12]
        if key not in seen:
            name = f'assets/{key}.{mime.split("/")[1]}'
            with open(os.path.join(out, name), 'wb') as f:
                f.write(base64.b64decode(data))
            seen[key] = name
        return seen[key]

    html = re.sub(r'data:(image/webp|image/png|image/jpeg|video/mp4|video/webm|application/pdf);base64,([A-Za-z0-9+/=]+)', media, html)

    # 2. fonts: self-hosted, no Google Fonts request
    for name, rel in FONT_FILES.items():
        shutil.copyfile(os.path.join(FONTS, rel), os.path.join(out, 'fonts', name))
    html = re.sub(r'<link[^>]+fonts\.(googleapis|gstatic)\.com[^>]*>\s*', '', html)

    for slug, letter, name, _ in DESIGNS:
        page = html

        def recolour(m, slug=slug):
            open_tag, body, close = m.group(1), m.group(2), m.group(3)
            is_css = open_tag.startswith('<style')
            if is_css and slug in DARK:
                body = darken_light_sections(body)
            if is_css and slug in RADIUS:
                body = cap_radius(body, RADIUS[slug])
            body = map_hex(body, HEX.get(slug, {}))
            return open_tag + body + close

        if slug not in ('index', 'as-sent'):
            page = re.sub(r'(<style[^>]*>)([\s\S]*?)(</style>)', recolour, page)
            page = re.sub(r'(<script(?![^>]*\bsrc=)[^>]*>)([\s\S]*?)(</script>)', recolour, page)

        theme = '<style id="design-fonts">\n' + fonts_for(slug) + '\n</style>\n'
        if slug != 'as-sent':
            theme += f'<style id="design-clean">{CLEAN}</style>\n'
        if slug not in ('index', 'as-sent'):
            gx = GX_A if slug == 'design-a' else (GX_DARK if slug in DARK else '')
            theme += f'<style id="design-theme">\nhtml:root{{{TOKENS[slug]}\n}}{gx}\n{EXTRA[slug]}\n</style>\n'
        if slug == 'design-h':
            theme += '<script>' + TOPBAR_JS + '</script>\n'
            HX = 'var hx=document.querySelector(".hx");if(hx&&getComputedStyle(hx).display!=="none")return hx.offsetHeight;'
            for a, b in (('const off=()=>phone()?tab.offsetHeight:0;', 'const off=()=>{' + HX + 'return phone()?tab.offsetHeight:0};'),):
                assert page.count(a) == 1, a
                page = page.replace(a, b)
            page = re.sub(r"(const tab=document\.querySelector\('\.hr-tab'\),off=)(matchMedia\('[^']*'\)\.matches&&tab\?tab\.offsetHeight:0)",
                          lambda m: m.group(1) + '(function(){' + HX + 'return ' + m.group(2) + '})()', page, count=1)
            page = re.sub(r"(const off=)(matchMedia\('[^']*'\)\.matches\?\(document\.querySelector\('\.hr-tab'\)\|\|\{\}\)\.offsetHeight\|\|0:0)",
                          lambda m: m.group(1) + '(function(){' + HX + 'return ' + m.group(2) + '})()', page, count=1)
        if slug in ('design-g', 'design-h'):
            theme += ('<script>addEventListener("DOMContentLoaded",function(){var p=document.createElement("div");p.className="g-progress";'
                      'document.body.appendChild(p);var f=function(){var m=document.documentElement.scrollHeight-innerHeight;'
                      'p.style.transform="scaleX("+(m>0?scrollY/m:0)+")"};addEventListener("scroll",f,{passive:true});f()})</script>\n')
        page = page.replace('</head>', theme + '</head>', 1)
        if letter != '0':
            suffix = 'As sent' if letter == 'S' else f'Design {letter}'
            page = re.sub(r'<title>(.*?)</title>', rf'<title>\1 · {suffix}</title>', page, count=1)
        page = page.replace('</body>', switcher(slug) + '\n</body>', 1)
        with open(os.path.join(out, f'{slug}.html'), 'w', encoding='utf-8') as f:
            f.write(page)
        print(f'{slug}.html', round(len(page) / 1e6, 2), 'MB')
    print(len(seen), 'media files')


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
