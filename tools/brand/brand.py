# Copyright (C) 2026 Ray Shi. All rights reserved. Part of the enfilade brand; see brand/LICENSE.
"""Geometry of the enfilade mark and the routines that set the wordmark as outlines.

Needs fonttools, brotli, uharfbuzz, cairosvg and Pillow (development only; the program itself needs none).

The mark (chosen 2026-12-11): a solid disc and a solid arch side by side, the e and the n that begin the
name. One slit runs straight through both, at one height: the line of sight through a row of openings. A
second slit splits the arch's legs. The slits are holes, not paint, so the mark works on any ground. The
shape is drawn on a 100-unit field and must not be redrawn; see docs/BRAND.md."""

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
INK, PAPER, BG = "#F1EDE4", "#F1EDE4", "#0E0E0E"      # warm white on near-black; the mark has no colour of its own
GOLD = INK                                              # kept for callers; the mark is one colour
DARKINK = "#0E0E0E"

# ---- the mark, on the 100-unit field: disc centre (28, 50) radius 24; arch x 56..96 with a half-circle top
# of radius 20 about (76, 50) and its foot at 74; one slit across everything, y 48.4..51.6; one slit down the
# arch, x 76..79.2. The vertical slit sits 1.6 units right of the arch's centre, as in the chosen drawing.
SL0, SL1, VX0, VX1, FOOT = 48.4, 51.6, 76.0, 79.2, 74.0
BOX = (4.0, 26.0, 96.0, 74.0)            # left, top, right, bottom of the drawn shape
U = SL1 - SL0                            # the slit, 3.2 units: the unit for spacing
ORIGINAL = FINAL = None                  # one drawing only
PIXEL = {}                               # no separate small drawings; small tiles set the mark larger instead

def mark_path():
    d = ""; dx = math.sqrt(24 ** 2 - (50 - SL0) ** 2); ax = math.sqrt(20 ** 2 - (50 - SL0) ** 2)
    d += f"M{28 - dx:.4f} {SL0}A24 24 0 0 1 {28 + dx:.4f} {SL0}Z"      # disc, above the slit
    d += f"M{28 - dx:.4f} {SL1}A24 24 0 0 0 {28 + dx:.4f} {SL1}Z"      # disc, below the slit
    d += f"M{76 - ax:.4f} {SL0}A20 20 0 0 1 {76 + ax:.4f} {SL0}Z"      # arch, above the slit
    d += f"M56 {SL1}H{VX0}V{FOOT}H56Z"                                  # left leg
    d += f"M{VX1} {SL1}H96V{FOOT}H{VX1}Z"                               # right leg
    return d

def _body(p, ink, gold, mono):
    return f'<path d="{mark_path()}" fill="{ink}"/>', BOX

def mark_svg(p=None, ink=INK, gold=GOLD, mono=False, h=None):
    """The mark alone, cropped to its own edges. h = height in pixels (omit for no fixed size)."""
    body, (x0, y0, x1, y1) = _body(p, ink, gold, mono)
    n = lambda v: f"{v:.3f}".rstrip("0").rstrip(".")
    size = f' width="{h * (x1 - x0) / (y1 - y0):.2f}" height="{h}"' if h else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{n(x0)} {n(y0)} {n(x1 - x0)} {n(y1 - y0)}"{size}>{body}</svg>'

def tile_svg(px, p=None, ink=INK, gold=GOLD, bg=BG, pad=None, radius=None, pixel=True):
    """The mark on a square tile; pad is the share of the width left on each side. At 48 px and under the
    mark is set larger (86% of the tile) so the slit keeps about a pixel."""
    small = px <= 48
    if pad is None: pad = 0.07 if small else 0.19
    if radius is None: radius = 0.14 if small else 0.225
    body, (x0, y0, x1, y1) = _body(p, ink, gold, False)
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

WORD_WEIGHT, WORD_TRACK = 600, -0.008
TITTLE_WEIGHT, TITTLE_TRACK = 500, 0.012          # the backup logo keeps its own setting

# The lockup: the word sits on the mark's foot line, its x-height is 52% of the mark's height, and five
# slit-widths separate them. `em` is the word's type size in pixels.
# The display lockup, for large uses (headings, the film's closing card, share images): the mark leads and the
# name is small. The tall letters of the name stop exactly at the lower edge of the slit, so the whole word sits
# under the line of sight; four slit-widths separate them. Its x-height is then 33% of the mark's height.
DISPLAY_XH = (FOOT - SL1) * 510 / 720 / (BOX[3] - BOX[1])

def _lockup_parts(em, display=False):
    d, w, xh, cap = outline("enfilade", WORD_WEIGHT, em, WORD_TRACK)
    x0, y0, x1, y1 = BOX; s = xh / ((DISPLAY_XH if display else 0.52) * (y1 - y0))          # pixels per mark unit
    mark_w, mark_h = (x1 - x0) * s, (y1 - y0) * s; gap = (4 if display else 5) * U * s
    return d, w, s, mark_w, mark_h, mark_w + gap

def lockup_svg(p=None, ink=INK, gold=GOLD, mono=False, byline=False, bg=None, em=160.0, display=False):
    """Mark, then the name. With byline, "by Ray Shi" sits small under the name. `em` is the name's type size."""
    d, w, s, mark_w, mark_h, wx = _lockup_parts(em, display)
    x0, y0, _, _ = BOX; width, height, by = wx + w, mark_h, ""
    if byline:
        bs = em * 0.19
        bd, bw, _, _ = outline("by Ray Shi", 400, bs, 0.02)
        by = f'<path d="{bd}" transform="translate({wx + 0.02 * em:.2f} {height + bs * 1.35:.2f})" fill="{ink}" fill-opacity=".62"/>'
        height += bs * 1.75
    pad = 0.4 * em if bg else 0
    inner = (f'<g transform="scale({s:.5f}) translate({-x0:g} {-y0:g})"><path d="{mark_path()}" fill="{ink}"/></g>'
             f'<path d="{d}" transform="translate({wx:.2f} {mark_h:.2f})" fill="{ink}"/>{by}')
    W, H = width + 2 * pad, height + 2 * pad
    rect = f'<rect width="{W:.2f}" height="{H:.2f}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.2f} {H:.2f}" width="{W:.0f}" height="{H:.0f}">'
            f'{rect}<g transform="translate({pad:g} {pad:g})">{inner}</g></svg>')

def lockup_size(em, byline=False, p=None, display=False):
    import re
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', lockup_svg(p, em=em, byline=byline, display=display))
    return float(m.group(1)), float(m.group(2))

def word_offset(p=None, display=False):
    """Where the name starts, as a fraction of the lockup's height (for aligning text under the name)."""
    _, _, _, _, mark_h, wx = _lockup_parts(160.0, display)
    return wx / mark_h

def tittle_svg(ink="#F4F4F0", gold="#E5A93C", em=160.0):
    """The backup logo, kept exactly as first drawn: the name alone, with the dot of the i a gold square."""
    d, w, _, _ = outline("enfılade", TITTLE_WEIGHT, em, TITTLE_TRACK)
    pre, pw, _, _ = outline("enf", TITTLE_WEIGHT, em, TITTLE_TRACK)
    x = pw + TITTLE_TRACK * em + 0.073 * em; s = 0.104 * em; base = ASC * em
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {(ASC + 0.02) * em:.2f}" width="{w:.0f}" height="{(ASC + 0.02) * em:.0f}">'
            f'<path d="{d}" transform="translate(0 {base:.2f})" fill="{ink}"/><rect x="{x:.2f}" y="{base - 0.720 * em:.2f}" width="{s:.2f}" height="{s:.2f}" fill="{gold}"/></svg>')

ASC = 0.745

def wordmark_svg(ink=INK, h=64):
    """The name alone, cropped like the lockup: h is the height from just under the baseline to the top of
    the tall letters, so a wordmark and a lockup of the same height have letters of the same size."""
    em = h / (ASC + 0.02)
    d, w, xh, cap = outline("enfilade", WORD_WEIGHT, em, WORD_TRACK)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" width="{w:.0f}" height="{h:.0f}">'
            f'<path d="{d}" transform="translate(0 {ASC * em:.2f})" fill="{ink}"/></svg>')

def png(svg, path, w, h=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=path, output_width=w, output_height=h or w)

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text + "\n")
