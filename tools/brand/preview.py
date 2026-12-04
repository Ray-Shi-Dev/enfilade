# Copyright (C) 2026 Ray Shi. All rights reserved. Part of the enfilade brand; see brand/LICENSE.
"""Write one self-contained page: the first drawing of the mark beside the final one, at 512, 64, 32 and 16
pixels, on dark, on light and in one colour, as small icons, and beside the name.
Usage: python tools/brand/preview.py out.html"""
import sys, os, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import *
import cairosvg
uri = lambda s: "data:image/svg+xml;base64," + base64.b64encode(s.encode()).decode()
def pix(s, n): return "data:image/png;base64," + base64.b64encode(cairosvg.svg2png(bytestring=s.encode(), output_width=n, output_height=n)).decode()
def col(title, p, final):
    m = lambda h, **kw: f'<img src="{uri(mark_svg(p, h=h, **kw))}" height="{h}">'
    ic = lambda n, **kw: tile_svg(n, None if final else p, pixel=final, pad=0.11, **kw)
    out = f'<section><h2>{title}</h2>'
    for cl, kw in (("d", {}), ("l", {"ink": DARKINK}), ("w", {"ink": "#000000", "mono": True}), ("k", {"ink": "#FFFFFF", "mono": True})):
        out += f'<div class="t {cl}"><div class="big">{m(512, **kw)}</div><div class="row">{m(64, **kw)}{m(32, **kw)}{m(16, **kw)}</div></div>'
    for cl, bg, ink in (("d", BG, INK), ("l", "#F4F4F0", DARKINK)):
        out += f'<div class="t {cl} px">' + "".join(f'<figure><img class="pxl" src="{pix(ic(n, bg=bg, ink=ink), n)}" width="{n * (8 if n == 16 else 6 if n == 24 else 5)}"><figcaption>{n} px icon, enlarged</figcaption></figure>' for n in (16, 24, 32)) + \
               '<figure class="act">' + "".join(f'<img src="{pix(ic(n, bg=bg, ink=ink), n)}" width="{n}" height="{n}">' for n in (16, 24, 32)) + '<figcaption>actual size</figcaption></figure></div>'
    for cl, kw in (("d", {}), ("l", {"ink": DARKINK})):
        out += f'<div class="t {cl} lock"><img src="{uri(lockup_svg(p, em=150, **kw))}" height="115"><img src="{uri(lockup_svg(p, em=40, **kw))}" height="31"><img src="{uri(lockup_svg(p, em=22, **kw))}" height="17"></div>'
    return out + "</section>"
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>enfilade logo: first drawing and final drawing</title>
<link rel="icon" type="image/svg+xml" href="{uri(tile_svg(32))}">
<style>*{{box-sizing:border-box;margin:0}}body{{background:#131417;color:#F4F4F0;font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;padding:40px 32px 80px}}
main{{max-width:1760px;margin:0 auto}}h1{{font-weight:500;font-size:28px}}.lede{{color:#a9a9a3;max-width:60em;margin:10px 0 28px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:22px}}h2{{font-weight:500;font-size:20px;margin-bottom:10px}}
.t{{display:flex;align-items:flex-end;gap:36px;padding:28px 32px;margin-bottom:10px;border-radius:8px;overflow:hidden}}.d{{background:#070709;border:1px solid #1c1d21}}.l{{background:#F4F4F0}}.w{{background:#fff}}.k{{background:#000;border:1px solid #1c1d21}}
.big img{{display:block}}.row{{display:flex;align-items:flex-end;gap:26px}}.row img{{display:block}}
.px{{align-items:flex-start;gap:26px}}figure{{text-align:center}}figcaption{{font-size:11px;color:#8a8a84;margin-top:6px}}.pxl{{image-rendering:pixelated;display:block}}.act{{display:flex;align-items:flex-end;gap:12px;flex-wrap:wrap;width:110px;align-self:flex-end}}.act figcaption{{width:100%}}
.lock{{flex-direction:column;align-items:flex-start;gap:22px}}.lock img{{display:block}}
footer{{margin-top:28px;color:#77776f;font-size:13px}}</style></head><body><main>
<h1>enfilade logo: the first drawing and the final drawing</h1>
<p class="lede">One idea, unchanged: a lowercase e whose crossbar passes out through the opening and ends in a gold square. Each row shows the mark at 512, 64, 32 and 16 pixels, on dark, on light, in black and in white; then the 16, 24 and 32 pixel icons; then the mark beside the name.</p>
<div class="grid">{col("First drawing", ORIGINAL, False)}{col("Final drawing", FINAL, True)}</div>
<footer>The enfilade name and logo are trademarks of Ray Shi and are not covered by the AGPL licence of the code. This page is not linked from anywhere and is not indexed.</footer>
</main></body></html>"""
open(sys.argv[1], "w", encoding="utf-8").write(page)
print(sys.argv[1], len(page))
