# Copyright (C) 2026 Ray Shi. All rights reserved. Part of the enfilade brand; see brand/LICENSE.
"""Geometry of the enfilade mark and the routines that set the wordmark as outlines.

Needs fonttools, brotli, uharfbuzz, cairosvg and Pillow (development only; the program itself needs none).

The mark is one idea: a lowercase e whose crossbar passes out through the opening and ends in a gold square.
FINAL holds the drawing in use, ORIGINAL the first drawing it was refined from (kept as the control for
comparisons), and PIXEL the hand-fitted drawings for 16, 24 and 32 pixel icons. The numbers were settled by
three rounds of blind comparison against ORIGINAL; see docs/BRAND.md before changing any of them."""

import io, math, os, sys, struct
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

# All in a grid 16 units high. The bowl is a ring 13 across with a stroke of 3; its lower end is cut on a
# radius 40 degrees below the bar. ext = how far the bar runs past the bowl; gold = side of the square.
ORIGINAL = dict(ext=0.0, gold=3.0)
FINAL = dict(ext=1.5, gold=3.6)
# pixel size: (drawing, left margin). Every edge is on a whole pixel. The 32 drawing halves exactly to the 16.
PIXEL = {16: (dict(d=10, stroke=2, bar=2, ext=2, H=16), 1),
         24: (dict(d=13, stroke=3, bar=3, ext=3, dy=-0.5, H=24), 3),
         32: (dict(d=20, stroke=4, bar=4, ext=4, H=32), 2)}

def geometry(ext=1.5, gold=None, bar=3.0, stroke=3.0, d=13.0, dy=0.0, H=16.0):
    """Returns (ink path, gold path, (x0, y0, x1, y1)). Both paths wind the same way, so they can share a fill."""
    ro = d / 2; cx = ro; cy = H / 2 + dy; ri = ro - stroke; gs = bar if gold is None else gold
    a = math.radians(40); n = lambda v: f"{v:.3f}".rstrip("0").rstrip(".")
    ox, oy = cx + ro * math.cos(a), cy + ro * math.sin(a); ix, iy = cx + ri * math.cos(a), cy + ri * math.sin(a)
    ring = f"M{n(cx + ro)} {n(cy)}A{n(ro)} {n(ro)} 0 1 0 {n(ox)} {n(oy)}L{n(ix)} {n(iy)}A{n(ri)} {n(ri)} 0 1 1 {n(cx + ri)} {n(cy)}Z"
    x0 = stroke - 0.5; x1 = d + ext
    barp = f"M{n(x0)} {n(cy - bar / 2)}V{n(cy + bar / 2)}H{n(x1)}V{n(cy - bar / 2)}Z"
    goldp = f"M{n(x1)} {n(cy - gs / 2)}V{n(cy + gs / 2)}H{n(x1 + gs)}V{n(cy - gs / 2)}Z"
    return ring + barp, goldp, (0.0, cy - ro, x1 + gs, cy + ro)

def _body(p, ink, gold, mono):
    i, g, box = geometry(**p)
    if mono: return f'<path d="{i}{g}" fill="{ink}"/>', box
    return f'<path d="{i}" fill="{ink}"/><path d="{g}" fill="{gold}"/>', box

def mark_svg(p=None, ink=INK, gold=GOLD, mono=False, h=None):
    """The mark alone, cropped to its own edges. h = height in pixels (omit for no fixed size)."""
    body, (x0, y0, x1, y1) = _body(FINAL if p is None else p, ink, gold, mono)
    n = lambda v: f"{v:.3f}".rstrip("0").rstrip(".")
    size = f' width="{h * (x1 - x0) / (y1 - y0):.2f}" height="{h}"' if h else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{n(x0)} {n(y0)} {n(x1 - x0)} {n(y1 - y0)}"{size}>{body}</svg>'

def tile_svg(px, p=None, ink=INK, gold=GOLD, bg=BG, pad=0.2, radius=0.0, pixel=True):
    """The mark on a square tile. At 16, 24 and 32 pixels the hand-fitted drawing is used unless pixel=False."""
    if pixel and p is None and px in PIXEL:
        q, left = PIXEL[px]; body, _ = _body(q, ink, gold, False)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-left} 0 {px} {px}" width="{px}" height="{px}">'
                f'<rect x="{-left}" width="{px}" height="{px}" fill="{bg}"/>{body}</svg>')
    body, (x0, y0, x1, y1) = _body(FINAL if p is None else p, ink, gold, False)
    side = (x1 - x0) / (1 - 2 * pad); ox = x0 - (side - (x1 - x0)) / 2; oy = y0 - (side - (y1 - y0)) / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{ox:.3f} {oy:.3f} {side:.3f} {side:.3f}" width="{px}" height="{px}">'
            f'<rect x="{ox:.3f}" y="{oy:.3f}" width="{side:.3f}" height="{side:.3f}" rx="{radius * side:.3f}" fill="{bg}"/>{body}</svg>')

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

# The lockup, in ems of the wordmark: the bowl stands from 0.010 below the baseline to 0.592 above it
# (1.14 x-heights), and the word starts 0.259 em after the gold square (half an x-height).
BOWL_TOP, BOWL_DROP, GAP, ASC = 0.592, 0.010, 0.259, 0.745

def lockup_svg(p=None, ink=INK, gold=GOLD, mono=False, byline=False, bg=None, em=160.0):
    """Mark, then the name. `em` is the wordmark's type size in pixels. With byline, "by Ray Shi" sits small
    under the name."""
    body, (x0, y0, x1, y1) = _body(FINAL if p is None else p, ink, gold, mono)
    k = (BOWL_TOP + BOWL_DROP) * em / (y1 - y0); mark_w = (x1 - x0) * k
    d, w, xh, cap = outline("enfilade", WORD_WEIGHT, em, WORD_TRACK)
    wx = mark_w + GAP * em - 0.033 * em; base = ASC * em
    width, height, by = wx + w, (ASC + 0.02) * em, ""
    if byline:
        bs = em * 0.19
        bd, bw, _, _ = outline("by Ray Shi", 400, bs, 0.02)
        by = f'<path d="{bd}" transform="translate({wx + 0.04 * em:.2f} {height + bs * 1.25:.2f})" fill="{ink}" fill-opacity=".62"/>'
        height += bs * 1.7
    pad = 0.4 * em if bg else 0
    inner = (f'<g transform="translate(0 {base - BOWL_TOP * em:.2f}) scale({k:.5f}) translate({-x0:g} {-y0:g})">{body}</g>'
             f'<path d="{d}" transform="translate({wx:.2f} {base:.2f})" fill="{ink}"/>{by}')
    W, H = width + 2 * pad, height + 2 * pad
    rect = f'<rect width="{W:.2f}" height="{H:.2f}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.2f} {H:.2f}" width="{W:.0f}" height="{H:.0f}">'
            f'{rect}<g transform="translate({pad:g} {pad:g})">{inner}</g></svg>')

def lockup_size(em, byline=False, p=None):
    import re
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', lockup_svg(p, em=em, byline=byline))
    return float(m.group(1)), float(m.group(2))

def word_offset(p=None):
    """Where the name starts, as a fraction of the lockup's height (for aligning text under the name)."""
    _, (x0, y0, x1, y1) = _body(FINAL if p is None else p, INK, GOLD, False)
    return ((x1 - x0) * (BOWL_TOP + BOWL_DROP) / (y1 - y0) + GAP) / (ASC + 0.02)

def tittle_svg(ink=INK, gold=GOLD, em=160.0):
    """The backup logo, kept exactly as first drawn: the name alone, with the dot of the i a gold square."""
    d, w, _, _ = outline("enfılade", WORD_WEIGHT, em, WORD_TRACK)
    pre, pw, _, _ = outline("enf", WORD_WEIGHT, em, WORD_TRACK)
    x = pw + WORD_TRACK * em + 0.073 * em; s = 0.104 * em; base = ASC * em
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {(ASC + 0.02) * em:.2f}" width="{w:.0f}" height="{(ASC + 0.02) * em:.0f}">'
            f'<path d="{d}" transform="translate(0 {base:.2f})" fill="{ink}"/><rect x="{x:.2f}" y="{base - 0.720 * em:.2f}" width="{s:.2f}" height="{s:.2f}" fill="{gold}"/></svg>')

def wordmark_svg(ink=INK, h=64):
    """The name alone, cropped like the lockup: h is the height from just under the baseline to the top of
    the tall letters, so a wordmark and a lockup of the same height have letters of the same size."""
    em = h / (ASC + 0.02)
    d, w, xh, cap = outline("enfilade", WORD_WEIGHT, em, WORD_TRACK)
    w -= 0.066 * em
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" width="{w:.0f}" height="{h:.0f}">'
            f'<path d="{d}" transform="translate({-0.033 * em:.2f} {ASC * em:.2f})" fill="{ink}"/></svg>')

def png(svg, path, w, h=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=path, output_width=w, output_height=h or w)

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text + "\n")
