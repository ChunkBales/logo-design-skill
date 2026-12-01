"""Build Skywalk Futsal Classic 2026 — Concept A "The Link" SVGs.
Type is converted to outlines (Big Shoulders Display) so files render identically everywhere.
usage: python3 build.py <font-900.ttf> <font-800.ttf> <outdir>
"""
import sys, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

NAVY, RED, SKY, WHITE = "#132968", "#E3262E", "#6CC4EE", "#FFFFFF"

def text_path(font, text, cap_h, cx, baseline, tracking=0.0, width=None):
    """Outline `text` centred on cx. cap_h = cap height in px; tracking in em; width forces fit."""
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    capH = font["OS/2"].sCapHeight
    hmtx = font["hmtx"]
    upm = font["head"].unitsPerEm
    names = [cmap[ord(c)] for c in text]
    adv = [hmtx[n][0] for n in names]
    trk = tracking * upm
    raw_w = sum(adv) + trk * (len(names) - 1)
    s = cap_h / capH
    if width:  # scale tracking so the line hits the exact width
        trk += (width / s - raw_w) / max(len(names) - 1, 1)
        raw_w = width / s
    x0 = cx - raw_w * s / 2
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    x = 0
    for n, a in zip(names, adv):
        tp = TransformPen(pen, (s, 0, 0, -s, x0 + x * s, baseline))
        gs[n].draw(tp)
        x += a + trk
    return pen.getCommands()

def link_icon(ox=0, oy=0, k=1.0, glass=SKY):
    """The H-Link glyph on a 512 grid: 2 towers + skywalk span + centre-circle ball."""
    def T(x, y): return f"{ox + x * k:.1f},{oy + y * k:.1f}"
    navy = []
    # left tower (chamfer faces inward, top-right)
    navy.append(f"M{T(64,448)} V{oy+176*k:.1f} H{ox+132*k:.1f} L{T(176,132)} V{oy+448*k:.1f} Z")
    # right tower (taller, chamfer top-left)
    navy.append(f"M{T(336,448)} V{oy+108*k:.1f} L{T(380,64)} H{ox+448*k:.1f} V{oy+448*k:.1f} Z")
    # span frame (outer) with glass cut out
    navy.append(f"M{T(176,216)} H{ox+336*k:.1f} V{oy+328*k:.1f} H{ox+176*k:.1f} Z")
    g = [f'<path fill="{NAVY}" d="{" ".join(navy)}"/>',
         f'<rect x="{ox+192*k:.1f}" y="{oy+232*k:.1f}" width="{128*k:.1f}" height="{80*k:.1f}" fill="{glass}"/>',
         # halfway line + centre circle (the ball)
         f'<rect x="{ox+248*k:.1f}" y="{oy+232*k:.1f}" width="{16*k:.1f}" height="{80*k:.1f}" fill="{NAVY}"/>',
         f'<circle cx="{ox+256*k:.1f}" cy="{oy+272*k:.1f}" r="{32*k:.1f}" fill="{NAVY}"/>',
         f'<circle cx="{ox+256*k:.1f}" cy="{oy+272*k:.1f}" r="{17*k:.1f}" fill="{glass}"/>']
    return "\n    ".join(g)

def icon_svg():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-labelledby="t">
  <title id="t">Skywalk Futsal Classic 2026 — The Link icon</title>
  <g id="symbol">
    {link_icon()}
  </g>
</svg>
'''

def crest_svg(f900, f800):
    # shield body outline; rim + keyline are drawn as outward strokes of the same path
    P = ("M100,64 H500 A36,36 0 0 1 536,100 V488 "
         "C536,590 420,646 300,692 C180,646 64,590 64,488 V100 A36,36 0 0 1 100,64 Z")
    title = text_path(f900, "SKYWALK FUTSAL", 46, 300, 472, width=424)
    classic = text_path(f800, "CLASSIC", 22, 300, 546, tracking=0.32)
    year = text_path(f900, "2026", 58, 300, 628, tracking=0.04)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 740" width="600" height="740" role="img" aria-labelledby="t">
  <title id="t">Skywalk Futsal Classic 2026 — Primary Crest</title>
  <defs><path id="shield" d="{P}"/></defs>
  <!-- rim: crimson outer band + white keyline channel -->
  <use href="#shield" fill="none" stroke="{RED}" stroke-width="88" stroke-linejoin="round"/>
  <use href="#shield" fill="none" stroke="{WHITE}" stroke-width="28" stroke-linejoin="round"/>
  <use href="#shield" fill="{NAVY}"/>
  <!-- sky field (single accent zone) -->
  <rect x="92" y="92" width="416" height="296" rx="12" fill="{SKY}"/>
  <!-- icon rises from the navy base -->
  <g id="symbol">
    {link_icon(ox=300-256*0.62, oy=388-448*0.62, k=0.62, glass=WHITE)}
  </g>
  <!-- title bar: white keylines, crimson band merging into the rim -->
  <rect x="20" y="404" width="560" height="96" fill="{WHITE}"/>
  <rect x="20" y="414" width="560" height="76" fill="{RED}"/>
  <g id="wordmark" fill="{WHITE}">
    <path d="{title}"/>
    <path d="{classic}"/>
    <path d="{year}"/>
  </g>
</svg>
'''

if __name__ == "__main__":
    f900, f800, out = TTFont(sys.argv[1]), TTFont(sys.argv[2]), sys.argv[3]
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "SFC26_crest_primary_fullcolor.svg"), "w").write(crest_svg(f900, f800))
    open(os.path.join(out, "SFC26_monogram_icon_fullcolor.svg"), "w").write(icon_svg())
    print("ok")
