"""Skywalk Futsal Classic 2026 — v2 "Skywalk Arena" badge system.
Circular emblem: towers in one-point perspective, the skywalk floor as a futsal
court, the Capitol dome at centre court. All type is outlined (Archivo), so the
files render the same everywhere.

usage: python3 build_v2.py <Archivo-ExpandedBlack.ttf> <Archivo-SemiExpandedExtraBold.ttf> <outdir>
"""
import math, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

NAVY, RED, SKY, WHITE = "#132968", "#E3262E", "#6CC4EE", "#FFFFFF"


# ---------------------------------------------------------------- type helpers
def _glyphs(font, text):
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    names = [cmap[ord(c)] for c in text]
    return names, [hmtx[n][0] for n in names]

def _pen(font):
    return SVGPathPen(font.getGlyphSet(), ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))

def text_line(font, text, cap_h, cx, baseline, tracking=0.0, max_w=None):
    """Straight line of outlined text centred on cx. tracking in em. Shrinks to max_w."""
    names, adv = _glyphs(font, text)
    upm, capH = font["head"].unitsPerEm, font["OS/2"].sCapHeight
    trk = tracking * upm
    w_units = sum(adv) + trk * (len(names) - 1)
    s = cap_h / capH
    if max_w and w_units * s > max_w:
        s = max_w / w_units
    pen, gs, x = _pen(font), font.getGlyphSet(), 0
    x0 = cx - w_units * s / 2
    for n, a in zip(names, adv):
        gs[n].draw(TransformPen(pen, (s, 0, 0, -s, x0 + x * s, baseline)))
        x += a + trk
    return pen.getCommands()

def text_arc(font, text, cap_h, cx, cy, r, top=True, tracking=0.0):
    """Text on a circle. top=True: reads clockwise over the top, baseline at r.
    top=False: reads left-to-right along the bottom, baseline at r, caps toward centre."""
    names, adv = _glyphs(font, text)
    upm, capH = font["head"].unitsPerEm, font["OS/2"].sCapHeight
    s, trk = cap_h / capH, tracking * upm
    total = (sum(adv) + trk * (len(names) - 1)) * s
    pen, gs, pos = _pen(font), font.getGlyphSet(), -total / 2
    for n, a in zip(names, adv):
        mid = pos + a * s / 2
        if top:
            th = -math.pi / 2 + mid / r
            phi = th + math.pi / 2
        else:
            th = math.pi / 2 - mid / r
            phi = th - math.pi / 2
        px, py = cx + r * math.cos(th), cy + r * math.sin(th)
        ox = -a * s / 2
        c, sn = math.cos(phi), math.sin(phi)
        gs[n].draw(TransformPen(pen, (c * s, sn * s, sn * s, -c * s, c * ox + px, sn * ox + py)))
        pos += (a + trk) * s
    return pen.getCommands()


# ---------------------------------------------------------------- the emblem
DOME = f"""
      <!-- spire + lantern -->
      <path fill="{NAVY}" d="M296,224 L300,168 L304,224 Z"/>
      <path fill="{WHITE}" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round" d="M282,232 Q300,210 318,232 Z"/>
      <rect x="286" y="230" width="28" height="28" fill="{WHITE}" stroke="{NAVY}" stroke-width="5"/>
      <rect x="296" y="237" width="8" height="15" fill="{NAVY}"/>
      <!-- dome + ribs -->
      <path fill="{WHITE}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round" d="M240,306 C240,236 360,236 360,306 Z"/>
      <path fill="none" stroke="{NAVY}" stroke-width="6" stroke-linecap="round" d="M300,256 V304 M272,304 C272,280 282,264 296,258 M328,304 C328,280 318,264 304,258"/>
      <!-- cornice + drum colonnade -->
      <rect x="228" y="302" width="144" height="16" rx="3" fill="{WHITE}" stroke="{NAVY}" stroke-width="5"/>
      <rect x="240" y="318" width="120" height="54" fill="{WHITE}" stroke="{NAVY}" stroke-width="5"/>
      <path fill="{NAVY}" d="M254,328 h9 v38 h-9 Z M274,328 h9 v38 h-9 Z M295.5,328 h9 v38 h-9 Z M317,328 h9 v38 h-9 Z M337,328 h9 v38 h-9 Z"/>"""


def emblem(uid, dome="circle", ring=True):
    """Emblem on a 600 x 600 grid, centre (300,300). Returns SVG markup.
    Side view of an enclosed skywalk spanning two towers; its floor is a futsal
    court seen from slightly above, with a small Capitol dome in the centre circle."""
    inner, outer, ell = f"cp-in-{uid}", f"cp-out-{uid}", f"cp-ell-{uid}"
    p = [f"""<defs>
    <clipPath id="{inner}"><circle cx="300" cy="300" r="244"/></clipPath>
    <clipPath id="{outer}"><circle cx="300" cy="300" r="262"/></clipPath>
    <clipPath id="{ell}"><ellipse cx="300" cy="306" rx="42" ry="27"/></clipPath>
  </defs>"""]
    if ring:
        p.append(f'<circle cx="300" cy="300" r="294" fill="{NAVY}"/>')
    p.append(f'<circle cx="300" cy="300" r="266" fill="{WHITE}"/>')
    p.append(f'<circle cx="300" cy="300" r="256" fill="none" stroke="{RED}" stroke-width="12"/>')
    p.append(f"""
    <g clip-path="url(#{inner})">
      <rect width="600" height="600" fill="{SKY}"/>
      <!-- street level -->
      <rect x="0" y="436" width="600" height="164" fill="{NAVY}"/>
      <rect x="0" y="436" width="600" height="8" fill="{WHITE}"/>
    </g>
    <g clip-path="url(#{inner})">
      <!-- towers (solid, chamfered tops facing the bridge) -->
      <path fill="{NAVY}" stroke="{WHITE}" stroke-width="8" stroke-linejoin="round" d="M80,600 V210 H128 L156,182 V600 Z"/>
      <path fill="{NAVY}" stroke="{WHITE}" stroke-width="8" stroke-linejoin="round" d="M444,600 V150 L472,122 H524 V600 Z"/>
      <path fill="{SKY}" d="M100,232 h12 v196 h-12 Z M488,170 h12 v258 h-12 Z"/>
    </g>
    <!-- THE SKYWALK -->
    <g stroke-linejoin="round">
      <!-- roof slab -->
      <path fill="{NAVY}" stroke="{WHITE}" stroke-width="8" d="M136,192 H464 V226 H136 Z"/>
      <!-- back glass wall with mullions -->
      <rect x="156" y="226" width="288" height="40" fill="{SKY}"/>
      <path fill="{NAVY}" d="M156,226 h288 v8 h-288 Z M200,226 h8 v40 h-8 Z M248,226 h8 v40 h-8 Z M296,226 h8 v40 h-8 Z M344,226 h8 v40 h-8 Z M392,226 h8 v40 h-8 Z"/>
      <!-- court floor (seen from slightly above) -->
      <path fill="{NAVY}" d="M156,262 H444 V352 H156 Z"/>
      <path fill="none" stroke="{WHITE}" stroke-width="6" d="M184,270 H416 L436,344 H164 Z M300,270 V344"/>
      <path fill="none" stroke="{WHITE}" stroke-width="6" d="M180,282 C216,282 222,330 170,332 M420,282 C384,282 378,330 430,332"/>
      <ellipse cx="300" cy="306" rx="46" ry="31" fill="{NAVY}" stroke="{WHITE}" stroke-width="6"/>
      <g clip-path="url(#{ell})">
        <g transform="translate(300 331) scale(0.27) translate(-300 -372)">{DOME}
        </g>
      </g>
      <!-- front frame posts + deck beam -->
      <path fill="{NAVY}" stroke="{WHITE}" stroke-width="8" d="M136,192 h20 v160 h-20 Z M444,192 h20 v160 h-20 Z"/>
      <path fill="{NAVY}" stroke="{WHITE}" stroke-width="8" d="M128,352 H472 V382 L452,398 H148 L128,382 Z"/>
    </g>""")
    return "\n  ".join(p)


# ---------------------------------------------------------------- files
def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-labelledby="t">\n  <title id="t">{title}</title>\n  {body}\n</svg>\n')

def plate(d, keyline=8, outer=6, fill=NAVY):
    """Chamfered plate: navy outer keyline, white keyline, filled body."""
    return (f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="{2*(keyline+outer)}" stroke-linejoin="round"/>\n  '
            f'<path d="{d}" fill="none" stroke="{WHITE}" stroke-width="{2*keyline}" stroke-linejoin="round"/>\n  '
            f'<path d="{d}" fill="{fill}"/>')

def icon(_fb, _fx):
    return svg(600, 600, "Skywalk Futsal Classic 2026 — Icon", emblem("icon"))

def crest_banner(fb, fx):
    """Primary crest: emblem + SKYWALK banner + red 2026 tab."""
    k = 0.86
    em = f'<g transform="translate({360-300*k:.1f} {258-300*k:.1f}) scale({k})">\n  {emblem("crest")}\n  </g>'
    banner = "M40,370 L66,344 H654 L680,370 V458 L654,484 H66 L40,458 Z"
    tab = "M262,492 H458 L472,506 V544 L458,558 H262 L248,544 V506 Z"
    body = "\n  ".join([
        em,
        plate(banner),
        f'<g fill="{WHITE}">',
        f'  <path d="{text_line(fb, "SKYWALK", 74, 360, 436, tracking=0.01, max_w=568)}"/>',
        f'  <path d="{text_line(fx, "FUTSAL CLASSIC", 24, 360, 472, tracking=0.16, max_w=500)}"/>',
        '</g>',
        plate(tab, keyline=6, outer=6, fill=RED),
        f'<path fill="{WHITE}" d="{text_line(fb, "2026", 34, 360, 542, tracking=0.06)}"/>',
    ])
    return svg(720, 592, "Skywalk Futsal Classic 2026 — Primary Crest", body)

def crest_roundel(fb, fx):
    """Roundel: SKYWALK over the top, FUTSAL CLASSIC under the bottom, red 2026 tab."""
    k = 0.70
    em = (f'<g transform="translate({320-300*k:.1f} {320-300*k:.1f}) scale({k})">\n  '
          f'{emblem("roundel", ring=False)}\n  </g>')
    tab = "M226,446 H414 L428,460 V494 L414,508 H226 L212,494 V460 Z"
    red_arcs = []
    for a0, a1 in ((160, 200), (-20, 20)):  # side accents between the two text arcs
        r = 284
        x0, y0 = 320 + r * math.cos(math.radians(a0)), 320 + r * math.sin(math.radians(a0))
        x1, y1 = 320 + r * math.cos(math.radians(a1)), 320 + r * math.sin(math.radians(a1))
        red_arcs.append(f"M{x0:.1f},{y0:.1f} A{r},{r} 0 0 1 {x1:.1f},{y1:.1f}")
    body = "\n  ".join([
        f'<circle cx="320" cy="320" r="316" fill="{NAVY}"/>',
        f'<circle cx="320" cy="320" r="306" fill="none" stroke="{WHITE}" stroke-width="5"/>',
        f'<path d="{" ".join(red_arcs)}" fill="none" stroke="{RED}" stroke-width="10" stroke-linecap="round"/>',
        f'<circle cx="320" cy="320" r="214" fill="{WHITE}"/>',
        em,
        f'<g fill="{WHITE}">',
        f'  <path d="{text_arc(fb, "SKYWALK", 50, 320, 320, 238, top=True, tracking=0.06)}"/>',
        f'  <path d="{text_arc(fx, "FUTSAL CLASSIC", 36, 320, 320, 280, top=False, tracking=0.10)}"/>',
        '</g>',
        plate(tab, keyline=6, outer=6, fill=RED),
        f'<path fill="{WHITE}" d="{text_line(fb, "2026", 32, 320, 493, tracking=0.06)}"/>',
    ])
    return svg(640, 640, "Skywalk Futsal Classic 2026 — Roundel", body)


if __name__ == "__main__":
    fb, fx, out = TTFont(sys.argv[1]), TTFont(sys.argv[2]), sys.argv[3]
    os.makedirs(out, exist_ok=True)
    for name, fn in [("SFC26_v3_crest_primary_fullcolor.svg", crest_banner),
                     ("SFC26_v3_roundel_fullcolor.svg", crest_roundel),
                     ("SFC26_v3_icon_fullcolor.svg", icon)]:
        open(os.path.join(out, name), "w").write(fn(fb, fx))
    print("ok")
