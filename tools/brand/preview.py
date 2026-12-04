# Copyright (C) 2026 Ray Shi. All rights reserved. Part of the enfilade brand; see brand/LICENSE.
"""Write one self-contained page that shows the three finalist marks side by side, at every size and in
every setting they have to work in. Usage: python tools/brand/preview.py out.html"""
import sys, os, re, base64, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import *

CANDS = [("threshold", "A", "Doors", "Three door frames on one floor line, seen from the first room, and the lit square at the far end.", "In use · 7.1 / 10"),
         ("plan", "B", "Plan", "The rooms in plan, drawn as a letter E: three walls and one cut through their openings.", "4.95 / 10"),
         ("sightline", "C", "Sightline", "Three pierced walls in plan and the line of sight that passes through all of them.", "5.0 / 10")]
fit = lambda svg: re.sub(r' width="[\d.]+" height="[\d.]+"', "", svg, count=1)
small = lambda n, s: n + "-s" if (n + "-s" in MARKS and s < 48) else n


def raster16(name):
    p = os.path.join(tempfile.gettempdir(), "_m16.png"); png(mark_svg(small(name, 16), bg=BG, pad=0.0), p, 16)
    return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()


def column(name, letter, title, what, score):
    sizes = lambda ink: "".join(f'<span style="width:{s}px;height:{s}px">{fit(mark_svg(small(name, s), ink=ink))}</span>' for s in (128, 64, 32, 16))
    lock = lambda ink, h, by=False: f'<span style="height:{h}px">{fit(lockup_svg(small(name, h), ink=ink, mark_h=h, byline=by))}</span>'
    r16 = raster16(name)
    return f"""<section class="cand{' on' if name == 'threshold' else ''}">
  <header><b>{letter}</b><h2>{title}</h2><em>{score}</em></header>
  <p>{what}</p>
  <div class="tile dark big"><span style="width:176px;height:176px">{fit(mark_svg(name))}</span></div>
  <div class="tile dark row">{sizes(INK)}</div>
  <div class="tile light row">{sizes(DARKINK)}</div>
  <div class="pair"><div class="tile white"><span style="width:72px;height:72px">{fit(mark_svg(name, ink="#000", mono=True))}</span></div>
    <div class="tile black"><span style="width:72px;height:72px">{fit(mark_svg(name, ink="#fff", mono=True))}</span></div></div>
  <div class="tile dark lock">{lock(INK, 34)}</div>
  <div class="tile light lock">{lock(DARKINK, 34)}</div>
  <div class="tile dark lock">{lock(INK, 40, True)}</div>
  <div class="pair"><div class="tile desk"><span class="app" style="width:84px;height:84px">{fit(mark_svg(name, bg=BG, pad=0.19, radius=0.22))}</span></div>
    <div class="tile dark px"><img src="{r16}" width="128" height="128" alt=""><small>16 px, enlarged 8 times</small></div></div>
  <div class="tab"><img src="{r16}" width="16" height="16" alt=""><span>enfilade</span><i>×</i></div>
</section>"""


page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>enfilade logo: the three finalists</title>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{base64.b64encode(mark_svg('threshold-s', bg=BG, size=64).encode()).decode()}">
<style>
*{{box-sizing:border-box;margin:0}}
body{{background:#070709;color:#F4F4F0;font:15px/1.55 "Instrument Sans",system-ui,-apple-system,"Segoe UI",sans-serif;padding:56px 32px 96px}}
main{{max-width:1320px;margin:0 auto}}
h1{{font-weight:500;font-size:34px;letter-spacing:-.01em;line-height:1.15;max-width:22em}}
.lede{{color:#a9a9a3;max-width:46em;margin-top:14px}}
.lede a{{color:#F4F4F0}}
.grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin-top:44px;align-items:start}}
.cand{{border-top:1px solid #2a2b30;padding-top:18px;display:grid;gap:10px}}
.cand.on{{border-top-color:#E5A93C}}
.cand header{{display:flex;align-items:baseline;gap:12px}}
.cand header b{{font-weight:500;color:#77776f}}
.cand.on header b{{color:#E5A93C}}
.cand h2{{font-weight:500;font-size:20px}}
.cand em{{font-style:normal;margin-left:auto;color:#a9a9a3;font-size:13px}}
.cand>p{{color:#a9a9a3;min-height:4.7em;font-size:14px}}
.tile{{display:flex;align-items:center;justify-content:center;padding:26px 20px;min-height:104px}}
.tile span{{display:block;flex:none}} .tile svg{{display:block;width:100%;height:100%}}
.dark{{background:#0d0d10;border:1px solid #1c1d21}} .light{{background:#F4F4F0}} .white{{background:#fff}} .black{{background:#000;border:1px solid #1c1d21}}
.desk{{background:linear-gradient(160deg,#3b4a5c,#23262d)}} .app svg{{filter:drop-shadow(0 6px 14px rgba(0,0,0,.45))}}
.big{{min-height:260px}} .row{{gap:26px;align-items:flex-end}}
.lock span{{width:auto}} .lock svg{{width:auto}}
.pair{{display:grid;grid-template-columns:1fr 1fr;gap:10px}} .pair .tile{{min-height:170px}}
.px{{flex-direction:column;gap:8px}} .px img{{image-rendering:pixelated}} .px small{{color:#77776f;font-size:12px}}
.tab{{display:flex;align-items:center;gap:8px;background:#dee1e6;color:#202124;font:12px/1 system-ui,sans-serif;padding:9px 12px;border-radius:8px 8px 0 0;width:210px;margin-top:6px}}
.tab img{{image-rendering:pixelated}} .tab i{{margin-left:auto;font-style:normal;color:#5f6368}}
footer{{margin-top:48px;color:#77776f;font-size:13px;max-width:60em}}
@media (max-width:980px){{.grid{{grid-template-columns:1fr}}.cand>p{{min-height:0}}}}
</style></head><body><main>
<h1>enfilade logo: the three finalists, side by side</h1>
<p class="lede">Each column shows one mark where it has to work: large, at 128, 64, 32 and 16 pixels on dark and on light, in one colour, with the name, with “by Ray Shi”, as an app icon, and in a browser tab. A is the one in use. The scores are from a reviewer that saw the three drawings and none of the reasoning. To switch, run <code>python tools/brand/build.py plan</code> or <code>sightline</code> in the repository; every file and the mark inside the program are rewritten.</p>
<div class="grid">{''.join(column(*c) for c in CANDS)}</div>
<footer>The enfilade name and logo are trademarks of Ray Shi and are not covered by the AGPL licence of the code. This page is not linked from anywhere and is not indexed.</footer>
</main></body></html>
"""
open(sys.argv[1], "w", encoding="utf-8").write(page)
print(sys.argv[1], len(page))
