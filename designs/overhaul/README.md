# Overhaul

Restructured version of the Parkstory page for two readers: first-time buyers and buyers who know other systems.

- `content.py`: all new texts with German, French and Spanish translations.
- `build_ovh.py`: turns the current master page into the overhaul master.

```bash
python3 designs/overhaul/build_ovh.py Parkstory.html Parkstory-overhaul.html designs/overhaul
python3 designs/build.py Parkstory-overhaul.html public/overhaul
```

What changes: new landing text with proof points and two entry buttons (5-minute tour, comparison), new part
"New to automated parking" (primer and FAQ), new part "Comparing systems" (comparison, performance agreed in
the contract, questions to ask every supplier), "News" renamed "References" and moved before "Our DNA", and
merged chapters in Technology and Our DNA. Performance values are not published: they are defined with each
customer and written into the contract.

## 3D film: "The building that could exist"

`sim3d/` holds the Blender scene that renders the film (Cycles, 960×540, 24 fps), and `sim_patch.py` puts it into the page.

```bash
pip install bpy==5.2.3                      # Blender as a Python module
python designs/overhaul/sim3d/scene.py scene.blend
designs/overhaul/sim3d/runall.sh            # renders all frames (about 1.5 hours on 4 CPU cores)
designs/overhaul/sim3d/encode.sh            # frames -> mp4 + webm clips in sim3d/media
python3 designs/overhaul/sim_patch.py Parkstory-overhaul.html Parkstory-overhaul-sim.html designs/overhaul/sim3d/media
python3 designs/build.py Parkstory-overhaul-sim.html public/overhaul
```

## Case study "From red to green"

`case_patch.py` adds the story page (`designs/story`) as a chapter of "Your opportunity", after "What you gain":

```bash
python3 designs/overhaul/case_patch.py Parkstory-overhaul-sim.html Parkstory-overhaul-case.html public/story/from-red-to-green.html <story img dir> designs/overhaul/sim3d/media
python3 designs/build.py Parkstory-overhaul-case.html public/overhaul
```

## FAQ

`faq_patch.py` moves the buyer questions into their own menu part "FAQ" (before "Plan your TilePark"), grouped into
five topics with 20 questions:

```bash
python3 designs/overhaul/faq_patch.py Parkstory-overhaul-case.html Parkstory-overhaul-faq.html
python3 designs/build.py Parkstory-overhaul-faq.html public/overhaul
```

## Review round: precision, guides and SEO

```bash
python3 designs/overhaul/review_patch.py Parkstory-overhaul-faq.html Parkstory-overhaul-rev.html   # wording, evidence, economics, guide links
python3 designs/overhaul/fix_patch.py Parkstory-overhaul-rev.html Parkstory-overhaul-rev.html     # primer label, part-1 banner text
python3 designs/overhaul/case_compact.py Parkstory-overhaul-rev.html Parkstory-overhaul-cc.html    # compact animated case study (build from -cc.html)
python3 designs/build.py Parkstory-overhaul-rev.html public/overhaul
python3 designs/overhaul/topics.py public/overhaul <story img dir>                                 # five guide pages + guides.css
python3 designs/overhaul/seo_post.py public/overhaul                                               # one H1, metadata, JSON-LD, sitemap, robots
```

The canonical domain is assumed to be https://www.parkstory.com/ (change `BASE` in topics.py and seo_post.py).
The guide pages use flat files (`automated-parking-cost.html`); with "clean URLs" on the host they are served as `/automated-parking-cost`.

## Case study: building size follows the customer's numbers

The case study film exists in four building sizes: 34, 68, 136 and 272 spaces. `sim3d/scene_size.py` builds them
(`NCOL=12 LP=2` → 34, `12 4` → 68, `24 4` → 136, `24 8` → 272); `runsize.sh S|L|XL` renders, `encsize.sh` encodes to
`sim3d/media_S|L|XL`. The page plays the size closest to the number of spaces entered.

```bash
python3 designs/overhaul/case_compact.py Parkstory-overhaul-rev.html Parkstory-overhaul-cc.html \
  '{"34":"designs/overhaul/sim3d/media_S","68":"designs/overhaul/sim3d/media","136":"designs/overhaul/sim3d/media_L","272":"designs/overhaul/sim3d/media_XL"}'
```

## Podium design and nine building sizes

The building is a typical multifamily building on a podium garage: shops at street level, the garage in the podium,
a planted terrace on the podium roof, and residential floors above with punched windows, brick and panel bays and
steel balconies. `sim3d/scene_size.py` builds it for any number of spaces (`NCARS`, `LP` levels, `NCOL` columns).

The case study now has nine sizes: 20, 40, 60, 80, 100, 150, 200, 250 and 300 spaces. The page plays the next size
up from the number entered; above 300 it plays the 300 building.

```bash
for cfg in "20 2 10" "40 2 14" "60 2 21" "80 4 14" "100 4 18" "150 4 26" "200 6 23" "250 8 22" "300 8 26"; do set -- $cfg
  NCARS=$1 LP=$2 NCOL=$3 python designs/overhaul/sim3d/scene_size.py sz9/scene_$1.blend; done
designs/overhaul/sim3d/runsz9.sh 20 40 60          # render + encode to sim3d/media9/<n> (run in batches)
NCARS=68 LP=4 NCOL=13 python designs/overhaul/sim3d/scene_size.py film9/scene_film.blend
designs/overhaul/sim3d/runfilm9.sh                 # landing-page film (apartments, offices, retail) -> film9/media
python3 designs/overhaul/case_compact.py Parkstory-overhaul-rev.html cc9.html '{"20":".../media9/20", ..., "300":".../media9/300"}'
python3 designs/overhaul/swap_film.py cc9.html cc9f.html designs/overhaul/sim3d/media designs/overhaul/sim3d/film9/media
```

Then build from `cc9f.html` with `designs/build.py`, `topics.py` and `seo_post.py` as above.

## One HTML file with every design

```bash
python3 designs/overhaul/onefile.py public/overhaul Parkstory-all-designs.html
```

Photos, films and fonts are stored once; each design is stored compressed. The design switcher opens the same file
with `?d=design-g` (or `index`, `as-sent`, `design-a` …).

## TilePark products as one chapter

```bash
python3 designs/overhaul/prodtabs_patch.py Parkstory-overhaul-cc9f.html Parkstory-overhaul-pt.html   # build from -pt.html
```

The three product cards work as tabs; TilePark (with the simulator, the Munich video and the conveyor photo),
Automated Stackers and Tower open below them. The menu lists "TilePark products" once. Links to content in a
closed tab (for example `#video` or `#tower`) open that tab first.

## Tablets and foldables

```bash
python3 designs/overhaul/tablet_patch.py Parkstory-overhaul-pt.html Parkstory-overhaul-tb.html   # build from -tb.html
```

Touch screens up to 1180 px wide (tablets, unfolded foldables) get the phone menu: a top bar with a menu button
that opens the contents as a slide-in panel. Only the menu rules change; content keeps its own breakpoints.

## Stacker and EV simulators: open right away, photorealistic 3D

```bash
npx esbuild designs/overhaul/sim3d-web/sims3d.js --bundle --minify --format=iife --target=es2019 --outfile=designs/overhaul/sim3d-web/sims3d.min.js
python3 designs/overhaul/sims_patch.py Parkstory-overhaul-tb.html Parkstory-overhaul-sm.html designs/overhaul/sim3d-web/sims3d.min.js   # build from -sm.html
```

Both simulators are open without an "Open the simulation" button. `sim3d-web/sims3d.js` (three.js) renders each one
in 3D on top of its 2D logic: physically based materials, image-based lighting, soft shadows and filmic tone
mapping. Cars can be picked in the 3D stacker view; a 3D/2D switch shows the original drawing.

## Semi-automated systems (Parkline, Uniparker)

```bash
python3 designs/overhaul/semi_patch.py Parkstory-overhaul-sm.html Parkstory-overhaul-se.html designs/overhaul/semi_media   # build from -se.html
```

A wide card "Also from Parkstory" under the three TilePark product cards opens its own tab: key data, real footage,
the operating sequence, the six models, model guidance, installation photos and the technical datasheet (PDF).
All facts come from the datasheet; clear heights and pit depths are left to the datasheet (imperial edition only).

## Product details on request

```bash
python3 designs/overhaul/prodtabs2_patch.py Parkstory-overhaul-se.html Parkstory-overhaul-pt2.html   # build from -pt2.html
```

All product details start closed. A product card or its link opens only that product's details (a second click
closes them); links into a closed product, such as the menu's simulator shortcuts, open it first. The tabs listen
on `window` in the capture phase, so they run before the chapter-view link handling.

```bash
python3 designs/overhaul/links_patch.py Parkstory-overhaul-pt2.html Parkstory-overhaul-lk.html   # same "Explore … →" link on every product card; build from -lk.html
```

## Post-build patches (from "Plan your garage" on)

The single-file master page used by `designs/build.py` lived outside the repository and is no longer available.
From here on, changes are applied directly to the built pages in `public/overhaul` (all designs at once):

```bash
python3 designs/overhaul/plan_garage_patch.py public/overhaul     # chapter "Plan your garage" in "Plan your TilePark"
python3 designs/overhaul/onefile.py public/overhaul Parkstory-all-designs.html
```

"Plan your garage": customers upload their plans, must describe curb cuts and entry/exit ways (required step with a
confirmation), choose the same settings as in the simulators (system, spaces, levels, clear height, stackers and
levels per stack, empty spaces, transfer cabins, EV chargers and charge per car, use of the freed area, sold or
rented) and what they want to receive. A live summary with the nearest example building sits beside the form.
Like the feasibility form, it posts to `data-endpoint` when set; until then it prepares an email to
info@parkstory.com and asks the customer to attach the plans.

## Overhaul Cleaned

```bash
python3 designs/overhaul/clean_patch.py public/overhaul public/overhaul-cleaned
```

The overhaul without redundant chapters (35 → 29 chapters): A decision for decades, Cost and scale, Included with every
TilePark, Tower experience, Follow installations, Engineering ownership with Three traditions, and the second upload
form (Request your study) are removed; Plan your garage follows the feasibility examples. Links to removed chapters
lead to the chapter that now covers them. The pages use the media of ../overhaul and are marked noindex.
