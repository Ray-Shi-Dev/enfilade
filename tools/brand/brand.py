# Copyright (C) 2026 Ray Shi. All rights reserved. Part of the enfilade brand; see brand/LICENSE.
"""Geometry of the enfilade mark and the routines that draw the wordmark as outlines.

Needs fonttools, brotli, uharfbuzz, cairosvg and Pillow (development only; the program itself needs none).
Three marks are kept: "threshold" (in use), "plan" and "sightline" (the other two finalists). To switch,
run  python tools/brand/build.py plan  (or sightline) and commit what it writes."""
import io, os, sys, struct
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import uharfbuzz as hb
import cairosvg
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(ROOT, "src", "enfilade", "ui", "InstrumentSans.woff2")      # SIL Open Font License
INK, PAPER, GOLD, BG = "#F4F4F0", "#F4F4F0", "#E5A93C", "#070709"
DARKINK = "#0B0B0D"

# ---- marks. Each: grid size, frame path, gold path, (left, top, right, bottom) of the drawn shape ----
# "threshold" is the chosen mark: three door frames that thin and close up with distance (bands 4:3:2, gaps
# 3:2:2 on a 40 grid) and a gold square on the floor of the last room. "threshold-s" is its small-size
# drawing for 24 px and under: two frames (2:1) and the square, every edge on a whole pixel at 16 px.
MARKS = {
 "threshold":   (40, "M2 38V2H38V38H34V6H6V38ZM9 38V9H31V38H28V12H12V38ZM14 38V14H26V38H24V16H16V38Z", "M18 34H22V38H18Z", (2, 2, 38, 38)),
 "threshold-s": (16, "M1 15V1H15V15H13V3H3V15ZM5 15V5H11V15H10V6H6V15Z", "M7 13H9V15H7Z", (1, 1, 15, 15)),
 "plan":        (16, "M1 1H11V3H3V7H11V9H3V13H11V15H1ZM13 1H15V3H13ZM13 7H15V9H13ZM13 13H15V15H13Z", "M11 1H13V15H11Z", (1, 1, 15, 15)),
 "sightline":   (16, "M2 1H4V6H2ZM2 10H4V15H2ZM7 1H9V6H7ZM7 10H9V15H7ZM12 1H14V6H12ZM12 10H14V15H12Z", "M1 7H15V9H1Z", (1, 1, 15, 15)),
}

def _paths(name, ink, gold, mono):
    grid, frame, g, box = MARKS[name]
    gp = "" if (mono and name == "plan") else f'<path d="{g}" fill="{ink if mono else gold}"/>'
    return grid, f'<path d="{frame}" fill="{ink}"/>{gp}', box

def mark_svg(name, ink=INK, gold=GOLD, size=16, mono=False, bg=None, pad=0.0, radius=0.0):
    grid, body, _ = _paths(name, ink, gold, mono)
    s = grid / (1 - 2 * pad) if pad else grid
    off = (s - grid) / 2
    tile = f'<rect x="{-off:g}" y="{-off:g}" width="{s:g}" height="{s:g}" rx="{radius * s:g}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-off:g} {-off:g} {s:g} {s:g}" width="{size}" height="{size}">'
            f'{tile}{body}</svg>')

# ---- text to outlines ----
_cache = {}
def outline(text, weight, size, tracking=0.0):
    """Return (path d, width, ascent-based height) for text set at `size` px, origin at the baseline left."""
    if weight not in _cache:
        f = TTFont(FONT); inst = instancer.instantiateVariableFont(f, {"wght": weight})
        buf = io.BytesIO(); inst.flavor = None; inst.save(buf)
        _cache[weight] = (TTFont(io.BytesIO(buf.getvalue())), hb.Font(hb.Face(buf.getvalue())))
    tt, hbf = _cache[weight]
    upm = tt["head"].unitsPerEm; k = size / upm
    b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(hbf, b, {"kern": True, "liga": True})
    gs = tt.getGlyphSet(); order = tt.getGlyphOrder(); x = 0.0; parts = []
    for info, pos in zip(b.glyph_infos, b.glyph_positions):
        pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        tp = TransformPen(pen, (k, 0, 0, -k, (x + pos.x_offset) * k, -pos.y_offset * k))
        gs[order[info.codepoint]].draw(tp)
        parts.append(pen.getCommands())
        x += pos.x_advance + tracking * upm
    x -= tracking * upm
    os2 = tt["OS/2"]
    return " ".join(p for p in parts if p), x * k, getattr(os2, "sxHeight", 0) * k, os2.sCapHeight * k

WORD_WEIGHT, WORD_TRACK = 500, 0.012

def _ascender(weight, size):
    tt, _ = (_cache.get(weight) or (outline("l", weight, size) and _cache[weight]))
    gs = tt.getGlyphSet(); from fontTools.pens.boundsPen import BoundsPen
    bp = BoundsPen(gs); gs["l"].draw(bp)
    return bp.bounds[3] * size / tt["head"].unitsPerEm

def lockup_svg(name, ink=INK, gold=GOLD, mono=False, byline=False, bg=None, mark_h=64):
    """The mark stands exactly as tall as the wordmark's ascenders and on its baseline; the space between
    them is a third of the mark's width. `mark_h` is the height of the drawn mark."""
    grid, body, (x0, y0, x1, y1) = _paths(name, ink, gold, mono)
    k = mark_h / (y1 - y0)
    probe = 100.0
    word_size = probe * mark_h / _ascender(WORD_WEIGHT, probe)
    d, w, xh, cap = outline("enfilade", WORD_WEIGHT, word_size, WORD_TRACK)
    mark_w = (x1 - x0) * k
    gap = mark_w / 3
    width, height, by = mark_w + gap + w, mark_h, ""
    if byline:
        bs = word_size * 0.27
        bd, bw, _, _ = outline("by Ray Shi", 500, bs, 0.02)
        height = mark_h + bs * 1.75
        by = f'<path d="{bd}" transform="translate({mark_w + gap:.2f} {mark_h + bs * 1.55:.2f})" fill="{ink}" fill-opacity=".82"/>'
    pad = mark_h * 0.5 if bg else 0
    inner = (f'<g transform="scale({k:g}) translate({-x0} {-y0})">{body}</g>'
             f'<path d="{d}" transform="translate({mark_w + gap:.2f} {mark_h:.2f})" fill="{ink}"/>{by}')
    W, H = width + 2 * pad, height + 2 * pad
    rect = f'<rect width="{W:.2f}" height="{H:.2f}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.2f} {H:.2f}" width="{W:.0f}" height="{H:.0f}">'
            f'{rect}<g transform="translate({pad:g} {pad:g})">{inner}</g></svg>')

def lockup_size(name, mark_h, byline=False):
    import re
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', lockup_svg(name, mark_h=mark_h, byline=byline))
    return float(m.group(1)), float(m.group(2))

def wordmark_svg(ink=INK, h=64):
    d, w, xh, cap = outline("enfilade", WORD_WEIGHT, h, WORD_TRACK)
    asc = h * 0.78
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" width="{w:.0f}" height="{h:.0f}">'
            f'<path d="{d}" transform="translate(0 {asc:.2f})" fill="{ink}"/></svg>')

def png(svg, path, w, h=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=path, output_width=w, output_height=h or w)

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text + "\n")
