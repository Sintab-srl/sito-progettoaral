"""Genera Logonumeri: versione full flat dell'immagine della Collana ArAl.
Simboli in Georgia (come l'eroe della home) convertiti in tracciati, colori della palette del sito."""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

OUT = sys.argv[1]

ROSSO, ARANCIO, GIALLO, CELESTE, BLU, VERDE = "#E8261C", "#F5B23C", "#F0D24B", "#C3D8EB", "#2C6693", "#2BA322"


def lnum_map(font):
    """Glifi delle cifre allineate (feature lnum), se il font le ha."""
    m = {}
    gsub = font["GSUB"].table
    idx = {i for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == "lnum" for i in fr.Feature.LookupListIndex}
    for i in idx:
        for st in gsub.LookupList.Lookup[i].SubTable:
            st = getattr(st, "ExtSubTable", st)
            m.update(getattr(st, "mapping", {}) or {})
    return m


fonts = {k: TTFont(f"C:/Windows/Fonts/{f}") for k, f in {"b": "georgiab.ttf", "z": "georgiaz.ttf"}.items()}
lnum = {k: lnum_map(f) for k, f in fonts.items()}


def glifo(ch, stile, colore, cx, cy, altezza):
    """Disegna il carattere centrato in (cx, cy), alto `altezza` px (contorno reale del glifo)."""
    f = fonts[stile]
    nome = f.getBestCmap()[ord(ch)]
    nome = lnum[stile].get(nome, nome)
    gs = f.getGlyphSet()
    bp = BoundsPen(gs)
    gs[nome].draw(bp)
    x0, y0, x1, y1 = bp.bounds
    s = altezza / (y1 - y0)
    # y del font va verso l'alto: ribalto e centro
    tx = cx - (x0 + x1) / 2 * s
    ty = cy + (y0 + y1) / 2 * s
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}")
    gs[nome].draw(TransformPen(pen, (s, 0, 0, -s, tx, ty)))
    return f'<path fill="{colore}" d="{pen.getCommands()}"/>'


# posizioni ricalcate sull'originale 250x250 (x4 = 1000x1000)
simboli = [
    ("y", "z", BLU, 300, 165, 185),
    ("5", "b", ARANCIO, 830, 165, 220),
    ("4", "b", ROSSO, 150, 430, 125),
    ("3", "b", CELESTE, 500, 470, 270),
    ("8", "b", ARANCIO, 195, 680, 150),
    ("χ", "z", VERDE, 810, 620, 230),
]
parti = [glifo(*s) for s in simboli]

lato, gap, y = 128, 22, 830
x = (1000 - (6 * lato + 5 * gap)) / 2
for c in (ROSSO, ARANCIO, GIALLO, CELESTE, BLU, VERDE):
    parti.append(f'<rect x="{x:.0f}" y="{y}" width="{lato}" height="{lato}" fill="{c}"/>')
    x += lato + gap

svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000">'
       '<title>Logonumeri ArAl</title><rect width="1000" height="1000" fill="#FFFFFF"/>'
       + "".join(parti) + "</svg>\n")
open(OUT, "w", encoding="utf-8").write(svg)
print("scritto", OUT, len(svg), "byte")
