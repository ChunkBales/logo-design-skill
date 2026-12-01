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


def emblem(uid, dome="big", ring=True):
    """Emblem on a 600 x 600 grid, centre (300,300). Returns SVG markup.
    dome='big'   -> large Capitol dome standing on centre court (badges)
    dome='circle'-> dome inside the centre circle (standalone icon)"""
    inner = f"cp-in-{uid}"
    outer = f"cp-out-{uid}"
    parts = [f"""<defs>
    <clipPath id="{inner}"><circle cx="300" cy="300" r="244"/></clipPath>
    <clipPath id="{outer}"><circle cx="300" cy="300" r="262"/></clipPath>
  </defs>"""]
    if ring:
        parts.append(f'<circle cx="300" cy="300" r="294" fill="{NAVY}"/>')
    parts.append(f'<circle cx="300" cy="300" r="266" fill="{WHITE}"/>')
    # red ring: shows above the sky and below the deck, broken by the towers
    parts.append(f'<circle cx="300" cy="300" r="256" fill="none" stroke="{RED}" stroke-width="12"/>')

    # -- inside the disk: sky, back wall, court, lower navy
    court = f"""
    <g clip-path="url(#{inner})">
      <rect x="0" y="0" width="600" height="600" fill="{SKY}"/>
      <rect x="150" y="204" width="300" height="200" fill="{NAVY}"/>
      <rect x="150" y="220" width="300" height="8" fill="{WHITE}"/>
      <path fill="{NAVY}" stroke="{WHITE}" stroke-width="6" stroke-linejoin="round" d="M196,250 H404 L472,366 H128 Z"/>
      <path fill="none" stroke="{WHITE}" stroke-width="6" stroke-linejoin="round" d="M184,276 H236 L204,336 H150 M416,276 H364 L396,336 H450"/>
      <rect x="0" y="400" width="600" height="200" fill="{NAVY}"/>
    </g>"""
    parts.append(court)

    # -- towers + deck: allowed to break through the red ring
    towers = f"""
    <g clip-path="url(#{outer})">
      <path fill="{NAVY}" stroke="{WHITE}" stroke-width="8" stroke-linejoin="round" d="M20,118 L180,200 V412 L20,488 Z"/>
      <path fill="{NAVY}" stroke="{WHITE}" stroke-width="8" stroke-linejoin="round" d="M580,118 L420,200 V412 L580,488 Z"/>
      <path fill="{SKY}" d="M66,176 L154,222 V394 L66,436 Z M534,176 L446,222 V394 L534,436 Z"/>
      <!-- deck: white rail, navy beam, white rail, flaring out to the ring -->
      <path fill="{WHITE}" d="M96,362 H504 L600,404 V418 H0 V404 Z"/>
      <path fill="{NAVY}" d="M110,372 H490 L560,402 H40 Z"/>
    </g>"""
    parts.append(towers)

    if dome == "big":
        parts.append(f'<g id="dome-{uid}" transform="translate(300 372) scale(1.32) translate(-300 -372)">{DOME}\n    </g>')
    else:
        parts.append(f"""<ellipse cx="300" cy="294" rx="104" ry="78" fill="{NAVY}" stroke="{WHITE}" stroke-width="9"/>
    <g clip-path="url(#cp-ell-{uid})">
      <clipPath id="cp-ell-{uid}"><ellipse cx="300" cy="294" rx="99" ry="73"/></clipPath>
      <g transform="translate(300 366) scale(0.80) translate(-300 -372)">{DOME}
      </g>
    </g>""")
    return "\n  ".join(parts)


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
    return svg(600, 600, "Skywalk Futsal Classic 2026 — Icon", emblem("icon", dome="circle"))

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
    for name, fn in [("SFC26_v2_crest_primary_fullcolor.svg", crest_banner),
                     ("SFC26_v2_roundel_fullcolor.svg", crest_roundel),
                     ("SFC26_v2_icon_fullcolor.svg", icon)]:
        open(os.path.join(out, name), "w").write(fn(fb, fx))
    print("ok")
