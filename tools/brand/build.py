# Copyright (C) 2026 Ray Shi. All rights reserved. Part of the enfilade brand; see brand/LICENSE.
"""Write every brand file into brand/ and the brand module into src/enfilade/brandmark.py.
Usage: python tools/brand/build.py [threshold|plan|sightline]"""
import sys, os, io, re, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import *
R = os.path.join(ROOT, "brand") + os.sep
os.makedirs(R,exist_ok=True)
M = sys.argv[1] if len(sys.argv) > 1 else "threshold"
S = M + "-s" if M + "-s" in MARKS else M
def W(rel,svg): write(R+rel,svg)
# marks
for tag,name in (("mark",M),("mark-small",S)):
    W(f"svg/enfilade-{tag}-on-dark.svg", mark_svg(name,size=512))
    W(f"svg/enfilade-{tag}-on-light.svg", mark_svg(name,ink=DARKINK,size=512))
    W(f"svg/enfilade-{tag}-black.svg", mark_svg(name,ink="#000000",mono=True,size=512))
    W(f"svg/enfilade-{tag}-white.svg", mark_svg(name,ink="#FFFFFF",mono=True,size=512))
# wordmark and lockups (text is outlines)
W("svg/enfilade-wordmark-on-dark.svg", wordmark_svg(INK,120)); W("svg/enfilade-wordmark-on-light.svg", wordmark_svg(DARKINK,120))
W("svg/enfilade-wordmark-black.svg", wordmark_svg("#000000",120)); W("svg/enfilade-wordmark-white.svg", wordmark_svg("#FFFFFF",120))
for tag,kw in (("on-dark",{}),("on-light",{"ink":DARKINK}),("black",{"ink":"#000000","mono":True}),("white",{"ink":"#FFFFFF","mono":True})):
    W(f"svg/enfilade-lockup-{tag}.svg", lockup_svg(M,mark_h=120,**kw))
    W(f"svg/enfilade-lockup-small-{tag}.svg", lockup_svg(S,mark_h=120,**kw))
    W(f"svg/enfilade-lockup-by-ray-shi-{tag}.svg", lockup_svg(M,mark_h=120,byline=True,**kw))
# icons: small drawing under 48 px on a square tile, full drawing on a rounded tile from 48 px
def icon_svg(px, maskable=False):
    if px < 48: return mark_svg(S,bg=BG,pad=0.0,radius=0.0,size=px)
    return mark_svg(M,bg=BG,pad=0.26 if maskable else 0.2,radius=0.0 if maskable else 0.225,size=px)
W("icons/favicon.svg", mark_svg(S,bg=BG,size=64)); W("icons/app-icon.svg", icon_svg(1024))
sizes=(16,32,48,64,128,256,512,1024); imgs={}
for px in sizes:
    png(icon_svg(px),R+f"png/enfilade-icon-{px}.png",px); imgs[px]=Image.open(R+f"png/enfilade-icon-{px}.png").convert("RGBA")
for px in (256,512,1024):
    png(mark_svg(M,size=px),R+f"png/enfilade-mark-on-dark-{px}.png",px); png(mark_svg(M,ink=DARKINK,size=px),R+f"png/enfilade-mark-on-light-{px}.png",px)
for tag,kw in (("on-dark",{}),("on-light",{"ink":DARKINK})):
    w,h=lockup_size(M,240); png(lockup_svg(M,mark_h=240,**kw),R+f"png/enfilade-lockup-{tag}.png",int(w),int(h))
    w,h=lockup_size(M,240,True); png(lockup_svg(M,mark_h=240,byline=True,**kw),R+f"png/enfilade-lockup-by-ray-shi-{tag}.png",int(w),int(h))
imgs[256].save(R+"icons/enfilade.ico",sizes=[(s,s) for s in (16,32,48,64,128,256)],append_images=[imgs[s] for s in (16,32,48,64,128)])
imgs[48].save(R+"icons/favicon.ico",sizes=[(16,16),(32,32),(48,48)],append_images=[imgs[16],imgs[32]])
imgs[1024].save(R+"icons/enfilade.icns",append_images=[imgs[s] for s in (16,32,64,128,256,512)])
png(icon_svg(180,True),R+"icons/apple-touch-icon.png",180); png(icon_svg(192),R+"icons/webapp-192.png",192); png(icon_svg(512),R+"icons/webapp-512.png",512); png(icon_svg(512,True),R+"icons/webapp-maskable-512.png",512)
write(R+"icons/site.webmanifest",'{"name":"enfilade","short_name":"enfilade","icons":[{"src":"webapp-192.png","sizes":"192x192","type":"image/png"},{"src":"webapp-512.png","sizes":"512x512","type":"image/png"},{"src":"webapp-maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}],"theme_color":"#070709","background_color":"#070709","display":"standalone"}')
# social cards
def card(Wd,Hd):
    lw,lh=lockup_size(M,104,True); lock=lockup_svg(M,mark_h=104,byline=True)
    inner=lock[lock.index(">")+1:-6]
    td,tw,_,_=outline("The whole life of a LEED energy model, in one tool.",400,34,0.005)
    grid="".join(f'<path d="M{x} 0V{Hd}" stroke="#F4F4F0" stroke-opacity=".045"/>' for x in range(80,Wd,160))+"".join(f'<path d="M0 {y}H{Wd}" stroke="#F4F4F0" stroke-opacity=".045"/>' for y in range(80,Hd,160))
    x0=(Wd-lw)/2; y0=(Hd-lh)/2-52
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wd} {Hd}" width="{Wd}" height="{Hd}"><rect width="{Wd}" height="{Hd}" fill="{BG}"/>{grid}'
            f'<g transform="translate({x0:.1f} {y0:.1f})">{inner}</g><path d="{td}" transform="translate({(Wd-tw)/2:.1f} {y0+lh+96:.1f})" fill="#B4B7BD"/></svg>')
W("social/github-social-preview.svg",card(1280,640)); png(card(1280,640),R+"social/github-social-preview-1280x640.png",1280,640)
W("social/open-graph.svg",card(1200,630)); png(card(1200,630),R+"social/open-graph-1200x630.png",1200,630)
# the module the program imports
w, h = lockup_size(S, 40)
tmp = os.path.join(R, "png", "_lockup.png"); png(lockup_svg(S, ink=DARKINK, mark_h=40), tmp, int(w * 2), int(h * 2))
b64 = base64.b64encode(open(tmp, "rb").read()).decode(); os.remove(tmp)
strip = lambda svg: re.sub(r' width="\d+" height="\d+"', "", svg, count=1)
mod = f'''# Copyright (C) 2026 Ray Shi. All rights reserved.
# The enfilade name and logo are not covered by the AGPL licence of this repository. See brand/LICENSE and
# TRADEMARKS.md. A modified version that is distributed must remove them and use another name.
# Written by tools/brand/build.py; do not edit by hand.
"""The enfilade mark and lockup as text, so the interface and the reports can show them without a file."""
import base64

# the small drawing (two frames and the square) for 24 px and under; the full drawing above that
MARK_SMALL = {strip(mark_svg(S, ink="currentColor"))!r}
MARK = {strip(mark_svg(M, ink="currentColor"))!r}
FAVICON = {mark_svg(S, bg=BG, size=64)!r}
# mark and wordmark for a light page; the text is outlines, so no font is needed
LOCKUP_ON_LIGHT = {strip(lockup_svg(S, ink=DARKINK, mark_h=40))!r}
LOCKUP_PNG_SIZE = ({int(w)}, {int(h)})          # shown size in pixels; the bitmap is twice that
LOCKUP_PNG = base64.b64decode(
{chr(10).join("    " + repr(b64[i:i + 100]) for i in range(0, len(b64), 100))})
'''
open(os.path.join(ROOT, "src", "enfilade", "brandmark.py"), "w", encoding="utf-8").write(mod)
# the interface carries the mark inline; swap it between its markers
import urllib.parse
page_path = os.path.join(ROOT, "src", "enfilade", "ui", "app.html"); page = open(page_path, encoding="utf-8").read()
inline = lambda name: strip(mark_svg(name, ink="currentColor")).replace("<svg ", '<svg class="mk" aria-hidden="true" ', 1).replace('viewBox="-0 -0', 'viewBox="0 0')
icon = "data:image/svg+xml," + urllib.parse.quote(mark_svg(S, bg=BG, size=64), safe="/:=,' ").replace('"', "'")
for tag, text in (("icon", f'<link rel="icon" type="image/svg+xml" href="{icon}">'), ("small", inline(S)), ("full", inline(M))):
    page, n = re.subn(f"<!--brand:{tag}-->.*?<!--/brand:{tag}-->", lambda _: f"<!--brand:{tag}-->{text}<!--/brand:{tag}-->", page, flags=re.S)
    assert n == 1, tag
open(page_path, "w", encoding="utf-8").write(page)
print("brand files:", sum(len(f) for _, _, f in os.walk(R)))
