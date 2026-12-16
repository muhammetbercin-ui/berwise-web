"""Berwise logosunu vektör (SVG) olarak üretir.

Çıktılar (site/assets/img):
  logo.svg        yatay logo, turuncu
  logo-white.svg  yatay logo, beyaz (koyu zemin için)
  mark.svg        yalnız "B" işareti (favicon vb.)
Yazılar Lexend'ten çizgiye çevrilir; sistemde yazı tipi gerekmez.
Koordinatlar referans görüntünün 4x büyütmesinden ölçüldü (birim: M).
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent
FONTS = next((ROOT / "_work").glob("fontsource-lexend-*")) / "package" / "files"
OUT = ROOT / "site" / "assets" / "img"

GRAD_FROM, GRAD_TO = "#FF8F00", "#FF5500"
TEXT_MAIN, TEXT_SUB = "#FD5C00", "#FC6418"

# --- "B" işareti -----------------------------------------------------------
SILHOUETTE = (
    "M155,75 H555 C680,75 775,170 775,295 C775,385 750,440 722,470 "
    "C790,515 828,600 828,705 C828,860 720,960 590,960 H155 "
    "Q120,960 120,925 V110 Q120,75 155,75 Z"
)
CUTS = [  # (yol, kalınlık) siyah = boşluk
    ("M215,352 V298 L310,192 H555 C615,192 660,240 660,300 "
     "C660,380 630,440 605,480 L640,540", 68),          # üst sayaç kanalı
    ("M640,540 C675,580 687,630 687,692 C687,770 660,820 620,842", 100),  # alt sayaç
    ("M640,862 H380", 44),                                 # alt kör uç
    ("M-60,480 H285 L410,342 H500", 68),                   # üst iz
    ("M-60,610 H350 L455,505 Q480,482 520,480 L605,480", 60),  # orta-alt kanal
    ("M217,762 H432 L515,673", 52),                        # alt iz
]
CUT_DOTS = [(500, 340, 47), (217, 762, 42), (515, 673, 48)]
CUT_CORNERS = [
    "M120,446 L120,411 A35,35 0 0 0 155,446 Z",
    "M120,640 L155,640 A35,35 0 0 0 120,675 Z",
]
ADD_DOT = (95, 547, 53)
ADD_RECT = (95, 516, 60, 62)


def mark_svg(uid: str, fill_white: bool) -> tuple[str, str]:
    """(defs, gövde) döner; M koordinatlarında."""
    cuts = "".join(
        f'<path d="{d}" stroke-width="{w}"/>' for d, w in CUTS)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in CUT_DOTS)
    corners = "".join(f'<path d="{d}"/>' for d in CUT_CORNERS)
    x, y, r = ADD_DOT
    rx, ry, rw, rh = ADD_RECT
    paint = "#FFFFFF" if fill_white else f"url(#{uid}g)"
    defs = (
        f'<linearGradient id="{uid}g" x1="40" y1="0" x2="830" y2="0" '
        f'gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{GRAD_FROM}"/>'
        f'<stop offset="1" stop-color="{GRAD_TO}"/></linearGradient>'
        f'<mask id="{uid}m" maskUnits="userSpaceOnUse" x="0" y="0" width="900" height="1040">'
        f'<path d="{SILHOUETTE}" fill="#fff"/>'
        f'<g fill="none" stroke="#000" stroke-linecap="round" stroke-linejoin="round">{cuts}</g>'
        f'<g fill="#000">{dots}{corners}</g>'
        f'<g fill="#fff"><circle cx="{x}" cy="{y}" r="{r}"/>'
        f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}"/></g>'
        f'</mask>'
    )
    body = f'<rect x="0" y="0" width="900" height="1040" fill="{paint}" mask="url(#{uid}m)"/>'
    return defs, body


# --- Yazı -> yol -----------------------------------------------------------
def text_path(font_file: Path, text: str, x0: float, baseline: float,
              cap: float, target_width: float | None = None,
              tracking_em: float = 0.0) -> tuple[str, float]:
    """Metni yola çevirir; (yol, mürekkep genişliği) döner.
    target_width verilirse harf aralığı o genişliği dolduracak şekilde hesaplanır."""
    font = TTFont(font_file)
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    s = cap / font["OS/2"].sCapHeight
    hmtx = font["hmtx"]
    names = [cmap[ord(c)] for c in text]

    def bounds(name):
        g = font["glyf"][name] if "glyf" in font else None
        g.recalcBounds(font["glyf"])
        return (g.xMin, g.xMax) if g.numberOfContours else (0, 0)

    natural = sum(hmtx[n][0] for n in names[:-1]) + bounds(names[-1])[1] - bounds(names[0])[0]
    gaps = len(text) - 1
    upm = font["head"].unitsPerEm
    if target_width is not None:
        tracking = (target_width - natural * s) / gaps if gaps else 0
    else:
        tracking = tracking_em * upm * s
    width = natural * s + tracking * gaps
    pen_x = x0 - bounds(names[0])[0] * s
    parts = []
    for n in names:
        pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        gs[n].draw(TransformPen(pen, (s, 0, 0, -s, pen_x, baseline)))
        if pen.getCommands():
            parts.append(pen.getCommands())
        pen_x += hmtx[n][0] * s + tracking
    return "".join(parts), width


def build():
    semi = FONTS / "lexend-latin-600-normal.woff"
    medium = FONTS / "lexend-latin-500-normal.woff"
    main, w = text_path(semi, "BERWISE", 1010, 585, 365, tracking_em=0.0)
    sub, _ = text_path(medium, "PAPERWORK PARTNER", 1014, 818, 138, target_width=w - 4)

    right = 1010 + w + 50
    view = f"0 40 {right:.0f} 960"
    for name, white in (("logo.svg", False), ("logo-white.svg", True)):
        defs, body = mark_svg("bw", white)
        c1 = "#FFFFFF" if white else TEXT_MAIN
        c2 = "#FFFFFF" if white else TEXT_SUB
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" role="img" '
            f'aria-label="Berwise - Paperwork Partner"><title>Berwise - Paperwork Partner</title>'
            f'<defs>{defs}</defs>{body}'
            f'<path fill="{c1}" d="{main}"/><path fill="{c2}" d="{sub}"/></svg>\n'
        )
        (OUT / name).write_text(svg, encoding="utf-8")

    defs, body = mark_svg("bm", False)
    (OUT / "mark.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="20 50 830 930" role="img" '
        f'aria-label="Berwise"><title>Berwise</title><defs>{defs}</defs>{body}</svg>\n',
        encoding="utf-8")
    defs, body = mark_svg("bmw", True)
    (OUT / "mark-white.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="20 50 830 930" role="img" '
        f'aria-label="Berwise"><title>Berwise</title><defs>{defs}</defs>{body}</svg>\n',
        encoding="utf-8")
    print("ok", [p.name for p in OUT.glob("*.svg")])


if __name__ == "__main__":
    build()
