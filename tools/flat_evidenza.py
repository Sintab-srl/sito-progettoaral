"""Illustrazioni flat dei riquadri "In evidenza" (stile Logonumeri): SVG 1000x1000, fondo bianco,
colori della palette del sito, testi in Georgia convertiti in tracciati (nessun font esterno).

    python tools/flat_evidenza.py      ->  assets/img/evidenza/{testi-aral,mpr,carte-uguale}.svg
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

R = Path(__file__).resolve().parent.parent
OUT = R / "assets" / "img" / "evidenza"

ROSSO, ARANCIO, GIALLO, CELESTE, BLU, VERDE = "#E8261C", "#F5B23C", "#F0D24B", "#C3D8EB", "#2C6693", "#2BA322"
NOTTE, TINTA, LINEA, BIANCO = "#13174A", "#F2F0E8", "#E2DFD3", "#FFFFFF"
PALETTE = [ROSSO, ARANCIO, GIALLO, CELESTE, BLU, VERDE]

FONT = {k: TTFont(f"C:/Windows/Fonts/{f}") for k, f in
        {"r": "georgia.ttf", "b": "georgiab.ttf", "i": "georgiai.ttf", "z": "georgiaz.ttf"}.items()}


def _lnum(font):
    m = {}
    gsub = font["GSUB"].table
    idx = {i for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == "lnum" for i in fr.Feature.LookupListIndex}
    for i in idx:
        for st in gsub.LookupList.Lookup[i].SubTable:
            m.update(getattr(getattr(st, "ExtSubTable", st), "mapping", {}) or {})
    return m


LNUM = {k: _lnum(f) for k, f in FONT.items()}


def testo(s, x, y, size, colore, stile="b", ancora="middle"):
    """Testo come tracciato. (x, y) = linea di base; ancora start/middle/end. Cifre allineate (lnum)."""
    f = FONT[stile]
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    k = size / f["head"].unitsPerEm
    nomi = [LNUM[stile].get(cmap[ord(c)], cmap[ord(c)]) for c in s]
    larghezza = sum(hmtx[n][0] for n in nomi) * k
    x0 = x - {"start": 0, "middle": larghezza / 2, "end": larghezza}[ancora]
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}")
    cx = x0
    for n in nomi:
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, cx, y)))
        cx += hmtx[n][0] * k
    return f'<path fill="{colore}" d="{pen.getCommands()}"/>'


def rett(x, y, w, h, colore, r=0, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{colore}"{extra}/>'


def quadri(x, y, lato, gap):
    """I sei quadrati ArAl in fila."""
    return "".join(rett(x + i * (lato + gap), y, lato, lato, c) for i, c in enumerate(PALETTE))


def svg(titolo, corpo):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000">'
            f'<title>{titolo}</title>{rett(0, 0, 1000, 1000, BIANCO)}{corpo}</svg>\n')


# ---------------------------------------------------------------- I testi ArAl
def testi_aral():
    x, y, w, h = 250, 90, 500, 760
    p = [rett(x + 18, y + 18, w, h, TINTA, 10)]                       # spessore del libro, piatto
    p.append(rett(x, y, w, h, "#F6D9CF", 10))                          # copertina (il rosa dell'originale)
    p.append(rett(x, y, 34, h, BLU))                                    # costa
    p.append(testo("Giancarlo Navarra", x + 70, y + 70, 30, NOTTE, "b", "start"))
    # illustrazione: simboli come nel Logonumeri, attorno a una lampadina stilizzata
    cx, cy = x + 267, y + 255
    p.append(f'<circle cx="{cx}" cy="{cy}" r="92" fill="{GIALLO}"/>')
    p.append(rett(cx - 34, cy + 80, 68, 46, NOTTE, 8))
    for s, dx, dy, size, col, st in [("3", -170, -40, 96, NOTTE, "b"), ("7", -160, 140, 90, ROSSO, "b"),
                                    ("2", 0, 30, 110, BLU, "b"), ("5", 170, 130, 96, ROSSO, "b"),
                                    ("%", 165, -70, 80, BLU, "b"), ("=", -95, -120, 80, VERDE, "b")]:
        p.append(testo(s, cx + dx, cy + dy, size, col, st))
    # fascia del titolo
    p.append(rett(x + 34, y + 450, w - 34, h - 450, BIANCO))
    for i, riga in enumerate(["Aritmetica e Algebra.", "Un percorso intrecciato", "dai 5 ai 14 anni"]):
        p.append(testo(riga, x + 70, y + 520 + i * 50, 36, NOTTE, "r" if i else "b", "start"))
    p.append(testo("Ruoli dell'insegnante nella costruzione", x + 70, y + 690, 22, "#5E6275", "i", "start"))
    p.append(testo("di una classe pensante", x + 70, y + 720, 22, "#5E6275", "i", "start"))
    return svg("I testi ArAl", "".join(p))


# ---------------------------------------------------------------- MPR
def copertina_mpr(classe, colore, grande):
    """Una copertina MPR (300x420) disegnata attorno all'origine."""
    w, h = 300, 420
    p = [rett(-w / 2, -h / 2, w, h, BIANCO, 8, f' stroke="{LINEA}" stroke-width="3"'),
         rett(-w / 2, -h / 2, 16, h, colore)]                                   # costa colorata
    p.append(quadri(-w / 2 + 40, -h / 2 + 32, 22, 6))                            # marchio ArAl
    p.append(testo("Matematica e", -w / 2 + 40, -h / 2 + 106, 22, NOTTE, "b", "start"))
    p.append(testo("pensiero relazionale", -w / 2 + 40, -h / 2 + 134, 22, NOTTE, "b", "start"))
    p.append(rett(-w / 2 + 40, -h / 2 + 152, 90, 5, colore))
    p.append(testo(classe, -w / 2 + 40, -h / 2 + 190, 17, "#5E6275", "b", "start"))
    p.append(testo(grande, 8, h / 2 - 60, 150 if len(grande) < 3 else (112 if "·" in grande else 64), colore, "z" if len(grande) > 3 else "b"))
    return "".join(p)


def mpr():
    libri = [("SCUOLA DELL'INFANZIA", ROSSO, "3-5 anni"), ("CLASSE PRIMA", ARANCIO, "1"),
             ("SECONDA E TERZA", BLU, "2·3"), ("QUARTA E QUINTA", VERDE, "4·5")]
    # 2 x 2, leggermente ruotati: ogni copertina si legge intera
    pos = [(285, 280, -4), (715, 280, 3), (285, 710, 3), (715, 710, -4)]
    p = []
    for (classe, col, grande), (cx, cy, a) in zip(libri, pos):
        p.append(f'<g transform="translate({cx} {cy}) rotate({a}) scale(0.95)">{copertina_mpr(classe, col, grande)}</g>')
    return svg("Matematica e pensiero relazionale", "".join(p))


# ---------------------------------------------------------------- Carte UGUALE
def carta(colore, contenuto=""):
    """Carta 340x220 col bordo colorato del mazzo, attorno all'origine."""
    return (rett(-170, -110, 340, 220, colore, 18) + rett(-152, -92, 304, 184, BIANCO, 10) + contenuto)


def carte_uguale():
    p = []
    # ventaglio di carte (i 5 mazzi), a sinistra
    mazzi = [ROSSO, ARANCIO, CELESTE, BLU, VERDE]
    for i, col in enumerate(mazzi):
        a = -28 + i * 12
        cont = ""
        if i == len(mazzi) - 1:
            cont = testo("2×b+1=r", 0, 22, 62, NOTTE, "r")
        p.append(f'<g transform="translate(330 560) rotate({a}) translate(0 -150)">{carta(col, cont)}</g>')
    # la scatola, a destra
    x, y, w, h = 600, 300, 330, 470
    p.append(rett(x + 22, y + 22, w, h, TINTA, 14))
    p.append(rett(x, y, w, h, BIANCO, 14, f' stroke="{LINEA}" stroke-width="4"'))
    p.append(rett(x + w / 2 - 70, y + 70, 140, 22, BLU, 4))                       # il segno "=" della scatola
    p.append(rett(x + w / 2 - 70, y + 112, 140, 22, BLU, 4))
    lettere = list(zip("UGUALE", [ROSSO, ARANCIO, VERDE, BLU, GIALLO, ROSSO]))
    passo = 48
    for i, (c, col) in enumerate(lettere):
        p.append(testo(c, x + w / 2 + (i - 2.5) * passo, y + 250, 64, col, "b"))
    p.append(testo("Le carte di", x + w / 2, y + 320, 28, NOTTE, "i"))
    p.append(testo("Rino & Zezè", x + w / 2, y + 356, 28, NOTTE, "i"))
    for s, dx, dy, col in [("4", 40, 70, ROSSO), ("5", w - 40, 70, ARANCIO), ("8", 44, h - 34, GIALLO),
                           ("3", w - 44, h - 34, CELESTE), ("y", w / 2, h - 40, BLU)]:
        p.append(testo(s, x + dx, y + dy, 56, col, "z" if s == "y" else "b"))
    return svg("I materiali ArAl", "".join(p))


for nome, fn in [("testi-aral", testi_aral), ("mpr", mpr), ("carte-uguale", carte_uguale)]:
    f = OUT / f"{nome}.svg"
    f.write_text(fn(), encoding="utf-8")
    print(f.name, f.stat().st_size // 1024, "KB")
