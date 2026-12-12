# Copyright (C) 2026 Ray Shi. All rights reserved. Part of the enfilade brand; see brand/LICENSE.
"""Write every brand file into brand/, the brand module into src/enfilade/brandmark.py, and the mark inside
the interface (src/enfilade/ui/app.html). Usage: python tools/brand/build.py"""
import sys, os, io, re, base64, shutil, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import *
R = os.path.join(ROOT, "brand") + os.sep
for sub in ("svg", "png", "icons", "social", "backup"):
    shutil.rmtree(R + sub, ignore_errors=True); os.makedirs(R + sub)
def W(rel, svg): write(R + rel, svg)
TONES = (("on-dark", {}), ("on-light", {"ink": DARKINK}), ("black", {"ink": "#000000", "mono": True}), ("white", {"ink": "#FFFFFF", "mono": True}))

# mark, wordmark, lockups (all text is outlines)
for tag, kw in TONES:
    W(f"svg/enfilade-mark-{tag}.svg", mark_svg(h=512, **kw))
    W(f"svg/enfilade-wordmark-{tag}.svg", wordmark_svg(kw.get("ink", INK), 120))
    W(f"svg/enfilade-lockup-{tag}.svg", lockup_svg(em=160, **kw))
    W(f"svg/enfilade-lockup-by-ray-shi-{tag}.svg", lockup_svg(em=160, byline=True, **kw))
    W(f"svg/enfilade-lockup-display-{tag}.svg", lockup_svg(em=110, display=True, **kw))
    W(f"svg/enfilade-lockup-display-by-ray-shi-{tag}.svg", lockup_svg(em=110, byline=True, display=True, **kw))
W("backup/enfilade-tittle-on-dark.svg", tittle_svg()); W("backup/enfilade-tittle-on-light.svg", tittle_svg(ink=DARKINK))

# icons: the mark on a rounded tile; at 48 px and under it is set larger so the slit keeps about a pixel
def icon_svg(px, maskable=False):
    if maskable: return tile_svg(px, pad=0.22, radius=0.0)
    return tile_svg(px)
W("icons/favicon.svg", tile_svg(32)); W("icons/app-icon.svg", icon_svg(1024))
sizes = (16, 24, 32, 48, 64, 128, 256, 512, 1024); imgs = {}
for px in sizes:
    png(icon_svg(px), R + f"png/enfilade-icon-{px}.png", px); imgs[px] = Image.open(R + f"png/enfilade-icon-{px}.png").convert("RGBA")
for px in (256, 512, 1024):
    for tag, kw in TONES[:2]:
        s = mark_svg(h=px, **kw); w = int(re.search(r'width="([\d.]+)"', s).group(1).split(".")[0])
        png(s, R + f"png/enfilade-mark-{tag}-{px}.png", w, px)
for tag, kw in TONES[:2]:
    for by in (False, True):
        w, h = lockup_size(320, by); png(lockup_svg(em=320, byline=by, **kw), R + f"png/enfilade-lockup-{'by-ray-shi-' if by else ''}{tag}.png", int(w), int(h))
        w, h = lockup_size(220, by, display=True); png(lockup_svg(em=220, byline=by, display=True, **kw), R + f"png/enfilade-lockup-display-{'by-ray-shi-' if by else ''}{tag}.png", int(w), int(h))
imgs[256].save(R + "icons/enfilade.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)], append_images=[imgs[s] for s in (16, 24, 32, 48, 64, 128)])
imgs[48].save(R + "icons/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=[imgs[16], imgs[32]])
imgs[1024].save(R + "icons/enfilade.icns", append_images=[imgs[s] for s in (16, 32, 64, 128, 256, 512)])
png(icon_svg(180, True), R + "icons/apple-touch-icon.png", 180); png(icon_svg(192), R + "icons/webapp-192.png", 192)
png(icon_svg(512), R + "icons/webapp-512.png", 512); png(icon_svg(512, True), R + "icons/webapp-maskable-512.png", 512)
write(R + "icons/site.webmanifest", '{"name":"enfilade","short_name":"enfilade","icons":[{"src":"webapp-192.png","sizes":"192x192","type":"image/png"},{"src":"webapp-512.png","sizes":"512x512","type":"image/png"},{"src":"webapp-maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}],"theme_color":"#0E0E0E","background_color":"#0E0E0E","display":"standalone"}')

# social cards
def card(Wd, Hd):
    em = 96; lw, lh = lockup_size(em, True, display=True); lock = lockup_svg(em=em, byline=True, display=True)
    inner = lock[lock.index(">") + 1:-6]
    td, tw, _, _ = outline("The program drafts. You approve.", 400, 34, 0.005)
    grid = "".join(f'<path d="M{x} 0V{Hd}" stroke="#F4F4F0" stroke-opacity=".045"/>' for x in range(80, Wd, 160)) + "".join(f'<path d="M0 {y}H{Wd}" stroke="#F4F4F0" stroke-opacity=".045"/>' for y in range(80, Hd, 160))
    x0 = (Wd - lw) / 2; y0 = (Hd - lh) / 2 - 56
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wd} {Hd}" width="{Wd}" height="{Hd}"><rect width="{Wd}" height="{Hd}" fill="{BG}"/>{grid}'
            f'<g transform="translate({x0:.1f} {y0:.1f})">{inner}</g><path d="{td}" transform="translate({(Wd - tw) / 2:.1f} {y0 + lh + 92:.1f})" fill="#B4B7BD"/></svg>')
W("social/github-social-preview.svg", card(1280, 640)); png(card(1280, 640), R + "social/github-social-preview-1280x640.png", 1280, 640)
W("social/open-graph.svg", card(1200, 630)); png(card(1200, 630), R + "social/open-graph-1200x630.png", 1200, 630)

# the module the program imports
EM = 34; w, h = lockup_size(EM)
tmp = os.path.join(R, "png", "_lockup.png"); png(lockup_svg(ink=DARKINK, em=EM), tmp, int(w * 2), int(h * 2))
b64 = base64.b64encode(open(tmp, "rb").read()).decode(); os.remove(tmp)
strip = lambda svg: re.sub(r' width="[\d.]+" height="[\d.]+"', "", svg, count=1)
mod = f'''# Copyright (C) 2026 Ray Shi. All rights reserved.
# The enfilade name and logo are not covered by the AGPL licence of this repository. See brand/LICENSE and
# TRADEMARKS.md. A modified version that is distributed must remove them and use another name.
# Written by tools/brand/build.py; do not edit by hand.
"""The enfilade mark and lockup as text, so the interface and the reports can show them without a file."""
import base64

# the mark in the colour of the text around it (MARK_SMALL is the same drawing, kept for callers)
MARK_SMALL = {strip(mark_svg(ink="currentColor"))!r}
MARK = {strip(mark_svg(ink="currentColor"))!r}
FAVICON = {tile_svg(32)!r}
# mark and wordmark for a light page; the text is outlines, so no font is needed
LOCKUP_ON_LIGHT = {strip(lockup_svg(ink=DARKINK, em=EM))!r}
LOCKUP_PNG_SIZE = ({int(w)}, {int(h)})          # shown size in pixels; the bitmap is twice that
LOCKUP_PNG = base64.b64decode(
{chr(10).join("    " + repr(b64[i:i + 100]) for i in range(0, len(b64), 100))})
'''
open(os.path.join(ROOT, "src", "enfilade", "brandmark.py"), "w", encoding="utf-8").write(mod)

# the interface carries the mark inline; swap it between its markers
page_path = os.path.join(ROOT, "src", "enfilade", "ui", "app.html"); page = open(page_path, encoding="utf-8").read()
inline = lambda svg: strip(svg).replace("<svg ", '<svg class="mk" aria-hidden="true" ', 1)
icon = "data:image/svg+xml," + urllib.parse.quote(tile_svg(32), safe="/:=,' ").replace('"', "'")
for tag, text in (("icon", f'<link rel="icon" type="image/svg+xml" href="{icon}">'), ("small", inline(mark_svg(ink="currentColor"))), ("full", inline(mark_svg(ink="currentColor")))):
    page, n = re.subn(f"<!--brand:{tag}-->.*?<!--/brand:{tag}-->", lambda _: f"<!--brand:{tag}-->{text}<!--/brand:{tag}-->", page, flags=re.S)
    assert n == 1, tag
open(page_path, "w", encoding="utf-8").write(page)
print("brand files:", sum(len(f) for _, _, f in os.walk(R)), " name starts at", round(word_offset(), 4), "of the lockup height")
