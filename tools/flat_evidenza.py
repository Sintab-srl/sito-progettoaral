"""Illustrazioni flat dei riquadri "In evidenza" (stile Logonumeri): SVG 1000x1000, fondo bianco,
colori della palette del sito, testi in Georgia convertiti in tracciati (nessun font esterno).

    python tools/flat_evidenza.py      ->  assets/img/evidenza/{testi-aral,mpr}.svg  (4:3, 1200x900)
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
        {"r": "georgia.ttf", "b": "georgiab.ttf", "i": "georgiai.ttf", "z": "georgiaz.ttf",
         "s": "segoeui.ttf", "sb": "segoeuib.ttf", "sl": "segoeuil.ttf", "ss": "seguisb.ttf"}.items()}


def _lnum(font):
    m = {}
    if "GSUB" not in font:
        return m
    gsub = font["GSUB"].table
    idx = {i for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == "lnum" for i in fr.Feature.LookupListIndex}
    for i in idx:
        for st in gsub.LookupList.Lookup[i].SubTable:
            m.update(getattr(getattr(st, "ExtSubTable", st), "mapping", {}) or {})
    return m


LNUM = {k: _lnum(f) for k, f in FONT.items()}


def larghezza(s, size, stile="b", spazio=0):
    f = FONT[stile]
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    k = size / f["head"].unitsPerEm
    return sum(hmtx[LNUM[stile].get(cmap[ord(c)], cmap[ord(c)])][0] for c in s) * k + spazio * (len(s) - 1)


def testo(s, x, y, size, colore, stile="b", ancora="middle", spazio=0):
    """Testo come tracciato. (x, y) = linea di base; ancora start/middle/end. Cifre allineate (lnum).
    spazio = spaziatura aggiuntiva fra le lettere, in unità SVG."""
    f = FONT[stile]
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    k = size / f["head"].unitsPerEm
    nomi = [LNUM[stile].get(cmap[ord(c)], cmap[ord(c)]) for c in s]
    lw = larghezza(s, size, stile, spazio)
    x0 = x - {"start": 0, "middle": lw / 2, "end": lw}[ancora]
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}")
    cx = x0
    for n in nomi:
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, cx, y)))
        cx += hmtx[n][0] * k + spazio
    return f'<path fill="{colore}" d="{pen.getCommands()}"/>'


def rett(x, y, w, h, colore, r=0, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{colore}"{extra}/>'


def quadri(x, y, lato, gap):
    """I sei quadrati ArAl in fila."""
    return "".join(rett(x + i * (lato + gap), y, lato, lato, c) for i, c in enumerate(PALETTE))


def svg(titolo, corpo, w=1000, h=1000):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<title>{titolo}</title>{rett(0, 0, w, h, BIANCO)}{corpo}</svg>\n')


# ---------------------------------------------------------------- I testi ArAl
# Ripresa flat della copertina UTET: parte alta rosa con la testa di profilo, la lampadina, la mano
# e i numeri; parte bassa bianca col titolo su fasce grigie; costa blu.
ROSA, BLU_UTET, GRIGIO_FASCIA = "#F3C8B9", "#2F4E9F", "#D9D9D9"


def stella(cx, cy, r1, r2, punte, colore, rot=0):
    import math
    pts = []
    for i in range(punte * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.radians(rot + i * 180 / punte - 90)
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{colore}"/>'


def testi_aral():
    x, y, w, h = 220, 55, 560, 890
    alto = 470                                                            # altezza della parte rosa
    p = [rett(x + 16, y + 16, w, h, TINTA, 6),                            # spessore del libro
         rett(x, y, w, h, BIANCO, 6, f' stroke="{LINEA}" stroke-width="3"'),
         rett(x, y, w, alto, ROSA),
         rett(x, y, 38, h, BLU_UTET)]                                     # costa
    # bollino UMI-CIIM in alto a destra
    p.append(rett(x + w - 100, y + 30, 72, 82, BIANCO, 3, f' stroke="{NOTTE}" stroke-width="2"'))
    p.append(f'<ellipse cx="{x + w - 64}" cy="{y + 62}" rx="22" ry="20" fill="{NOTTE}"/>')
    p.append(rett(x + w - 90, y + 90, 52, 6, NOTTE, 2))
    p.append(rett(x + w - 86, y + 100, 44, 4, "#8A8FA8", 2))
    # stella bianca dietro la testa
    p.append(stella(x + 330, y + 250, 190, 110, 11, BIANCO, 8))
    p.append(testo("Giancarlo Navarra", x + 70, y + 62, 27, "#2B2B2B", "ss", "start"))
    # orbite
    for rx, ry, ang in [(240, 70, -22), (205, 60, 28)]:
        p.append(f'<ellipse cx="{x + 310}" cy="{y + 285}" rx="{rx}" ry="{ry}" transform="rotate({ang} {x + 310} {y + 285})"'
                 f' fill="none" stroke="#1E1E1E" stroke-width="2.5"/>')
    # cupola nera a sinistra
    p.append(f'<path fill="#1C1C1C" d="M{x + 80} {y + alto} V{y + 345} A62 62 0 0 1 {x + 204} {y + 345} V{y + alto} Z"/>')
    # testa di profilo, rivolta a destra
    hx, b = x + 320, y + alto
    p.append(f'<path fill="{BLU_UTET}" d="M{hx - 160} {b} L{hx - 158} {b - 110} C{hx - 185} {b - 230} {hx - 125} {b - 330} {hx - 10} {b - 342}'
             f' C{hx + 95} {b - 348} {hx + 158} {b - 285} {hx + 152} {b - 212} L{hx + 182} {b - 168} L{hx + 152} {b - 156}'
             f' L{hx + 160} {b - 130} L{hx + 148} {b - 122} C{hx + 156} {b - 98} {hx + 128} {b - 88} {hx + 98} {b - 96} L{hx + 92} {b} Z"/>')
    # mano rossa sotto la lampadina
    p.append(f'<path fill="#E0533B" d="M{x + 38} {y + 318} C{x + 140} {y + 285} {x + 230} {y + 312} {x + 300} {y + 300}'
             f' L{x + 405} {y + 262} C{x + 428} {y + 255} {x + 436} {y + 276} {x + 416} {y + 284} L{x + 372} {y + 302}'
             f' L{x + 432} {y + 296} C{x + 452} {y + 296} {x + 452} {y + 316} {x + 432} {y + 320} L{x + 336} {y + 346}'
             f' C{x + 250} {y + 372} {x + 150} {y + 380} {x + 38} {y + 410} Z"/>')
    # lampadina
    lx, ly = x + 318, y + 190
    p.append(f'<circle cx="{lx}" cy="{ly}" r="64" fill="#F2BE3A"/>')
    p.append(rett(lx - 26, ly + 50, 52, 26, "#F2BE3A"))
    p.append(rett(lx - 24, ly + 74, 48, 12, "#1E1E1E", 3))
    p.append(rett(lx - 20, ly + 88, 40, 10, "#1E1E1E", 3))
    p.append(f'<path d="M{lx - 13} {ly + 50} V{ly + 14} a13 13 0 0 1 26 0 V{ly + 50}"'
             f' fill="none" stroke="#1E1E1E" stroke-width="3.5" stroke-linecap="round"/>')
    # numeri e simboli
    for s_, dx, dy, size, col in [("3", 170, 230, 70, "#1C1C1C"), ("7", 200, 370, 66, BIANCO), ("2", 300, 405, 60, "#F2BE3A"),
                                  ("5", 455, 410, 56, "#E0533B"), ("%", 445, 135, 54, BLU_UTET), ("+", 280, 98, 46, BIANCO),
                                  ("=", 128, 262, 44, "#8DB4E2")]:
        p.append(testo(s_, x + dx, y + dy, size, col, "sb"))
    p.append(f'<circle cx="{x + 512}" cy="{y + 296}" r="6" fill="#1C1C1C"/><circle cx="{x + 512}" cy="{y + 318}" r="6" fill="#1C1C1C"/>')
    p.append(stella(x + 505, y + 352, 40, 17, 8, BLU_UTET, 0))
    p.append(stella(x + 430, y + 210, 34, 8, 4, "#8DB4E2"))
    p.append(stella(x + 360, y + 112, 18, 5, 4, "#8DB4E2"))
    p.append(stella(x + 172, y + 135, 18, 5, 4, "#E0533B", 45))
    p.append(f'<circle cx="{x + 505}" cy="{y + 225}" r="11" fill="#E0533B"/>'
             f'<path d="M{x + 480} {y + 255} L{x + 535} {y + 195}" stroke="#1E1E1E" stroke-width="2.5"/>')
    # titolo su fasce grigie
    for i, riga in enumerate(["Aritmetica e Algebra.", "Un percorso intrecciato", "dai 5 ai 14 anni"]):
        by = y + alto + 72 + i * 56
        lw = larghezza(riga, 44, "sl")
        p.append(rett(x + 64, by - 40, lw + 14, 52, GRIGIO_FASCIA))
        p.append(testo(riga, x + 70, by, 44, "#262626", "sl", "start"))
    for i, riga in enumerate(["Ruoli dell'insegnante nella costruzione", "di una classe pensante"]):
        p.append(testo(riga, x + 70, y + alto + 268 + i * 32, 24, "#3A3A3A", "s", "start"))
    # marchio dell'editore
    ux, uy = x + w - 85, y + h - 55
    p.append(rett(ux - 22, uy - 50, 44, 6, "#1C1C1C") + rett(ux - 18, uy - 44, 36, 16, "#1C1C1C") + rett(ux - 26, uy - 28, 52, 4, "#1C1C1C"))
    p.append(testo("UTET", ux, uy + 4, 30, "#1C1C1C", "b"))
    k = 860 / (h + 16)                                                   # libro intero, dritto, su fondo bianco 4:3
    return svg("I testi ArAl", f'<g transform="translate({600 - (x + w / 2) * k:.1f} {20 - y * k:.1f}) scale({k:.4f})">'
               + "".join(p) + "</g>", 1200, 900)


# ---------------------------------------------------------------- MPR
# Ripresa flat delle quattro copertine Sintab Edizioni: fondo grigio chiarissimo, costa arancio e blu,
# bollino "progetto ArAl", titolo, classe spaziata e un'isola di case con i numeri attorno.
ARANCIO_MPR, BLU_MPR, FONDO_MPR = "#E8622C", "#2C4C9C", "#F3F3F1"


def casa(x, base, w, h, col, tetto=None):
    """Casa flat: corpo, tetto a punta (se dato) e due finestre."""
    p = rett(x, base - h, w, h, col)
    if tetto:
        p += f'<polygon points="{x - 2:.1f},{base - h:.1f} {x + w / 2:.1f},{base - h - w * 0.55:.1f} {x + w + 2:.1f},{base - h:.1f}" fill="{tetto}"/>'
    fw = max(w * 0.18, 3)
    for fx in (0.25, 0.6):
        p += rett(x + w * fx, base - h * 0.7, fw, fw * 1.4, BIANCO)
    return p


def isola(cx, cy, larg, base, roccia, case):
    """Isola sospesa: piano (ellisse), roccia sotto (cono) e case sopra."""
    p = [f'<path d="M{cx - larg} {cy} Q{cx - larg * 0.5} {cy + larg * 0.5} {cx} {cy + larg * 0.6} Q{cx + larg * 0.5} {cy + larg * 0.5} {cx + larg} {cy} Z" fill="{roccia}"/>',
         f'<ellipse cx="{cx}" cy="{cy}" rx="{larg}" ry="{larg * 0.2}" fill="{base}"/>']
    for dx, w, h, col, tetto in case:
        p.append(casa(cx + dx, cy + 4, w, h, col, tetto))
    return "".join(p)


def segno(s, x, y, size, col):
    return testo(s, x, y, size, col, "sb")


def copertina_mpr(n):
    """Copertina n (0 infanzia, 1 prima, 2 seconda-terza, 3 quarta-quinta), 380x470 attorno all'origine."""
    w, h = 380, 470
    L, T = -w / 2, -h / 2
    infanzia = n == 0
    col_tit = ARANCIO_MPR if infanzia else BLU_MPR
    col_cl = BLU_MPR if infanzia else ARANCIO_MPR
    p = [rett(L, T, w, h, FONDO_MPR, 4, f' stroke="{LINEA}" stroke-width="2"'),
         rett(L, T, 16, h * 0.3, ARANCIO_MPR), rett(L, T + h * 0.3, 16, h * 0.7, BLU_MPR)]
    # bollino progetto ArAl
    p.append(rett(18, T, 58, 20, ARANCIO_MPR) + testo("progetto", 47, T + 14, 11, BIANCO, "s"))
    p.append(rett(18, T + 20, 58, 36, BIANCO, 0, f' stroke="{ARANCIO_MPR}" stroke-width="2"') + testo("ArAl", 47, T + 47, 21, ARANCIO_MPR, "s"))
    p.append(testo("Giancarlo Navarra · Maria Grazia Della Picca · Anna Traverso", 8, T + 84, 11.5,
                   BLU_MPR if infanzia else ARANCIO_MPR, "s"))
    p.append(testo("Matematica e pensiero relazionale:", 8, T + 118, 21, col_tit, "sb"))
    p.append(testo("un percorso educativo per la scuola " + ("dell'infanzia" if infanzia else "primaria"), 8, T + 138, 14,
                   col_tit, "sb"))
    classe = ["CON ESPANSIONI VERSO LA PRIMARIA", "CLASSE PRIMA", "CLASSE SECONDA E CLASSE TERZA",
              "CLASSE QUARTA E CLASSE QUINTA"][n]
    lw = larghezza(classe, 13, "sb", 2.2)
    p.append(rett(8 - lw / 2 - 4, T + 160, lw + 8, 5, "#DCDCDC"))
    p.append(testo(classe, 8, T + 162, 13, col_cl, "sb", spazio=2.2))
    # illustrazione
    cy = 48
    if n == 0:     # isola con il castello, 1 e 0
        p.append(isola(8, cy + 40, 120, "#E9D9B0", "#9C7A5B",
                       [(-95, 26, 46, ROSSO, ARANCIO), (-66, 30, 70, ARANCIO, ROSSO), (-34, 40, 92, "#3FA7A0", ROSSO),
                        (8, 34, 78, GIALLO, "#3FA7A0"), (44, 28, 58, "#E76F8A", ARANCIO), (74, 24, 40, CELESTE, BLU)]))
        p.append(segno("1", -40, cy - 66, 70, VERDE) + segno("0", -120, cy + 125, 58, "#F2BE3A"))
        p.append(f'<ellipse cx="{-140}" cy="{cy - 40}" rx="22" ry="12" transform="rotate(-30 -140 {cy - 40})" fill="{VERDE}"/>')
        p.append(f'<ellipse cx="{150}" cy="{cy + 10}" rx="20" ry="11" transform="rotate(40 150 {cy + 10})" fill="#E58B3A"/>')
        p.append(rett(120, cy - 70, 22, 22, ROSSO, 3) + rett(144, cy - 58, 18, 18, BLU, 3))
    elif n == 1:   # mondo pieno di case
        p.append(f'<circle cx="8" cy="{cy + 10}" r="108" fill="#3B7C8C"/>')
        for dx, dy, ww, hh, col in [(-70, -40, 46, 60, ARANCIO_MPR), (-20, -70, 40, 52, "#F2BE3A"), (26, -50, 52, 70, ROSSO),
                                    (-88, 20, 50, 48, "#E58B3A"), (-30, 0, 58, 64, CELESTE), (36, 22, 50, 54, ARANCIO_MPR),
                                    (-40, 64, 44, 34, ROSSO), (10, 70, 46, 30, "#F2BE3A")]:
            p.append(rett(8 + dx, cy + dy, ww, hh, col) + rett(8 + dx + ww * 0.3, cy + dy + hh * 0.3, ww * 0.18, ww * 0.25, BIANCO))
        p.append(segno("5", -140, cy - 70, 46, ARANCIO_MPR) + segno("a", -150, cy + 30, 44, BLU_MPR)
                 + segno("+", 150, cy + 30, 44, ARANCIO_MPR) + segno("9", 150, cy + 120, 36, NOTTE))
        p.append(f'<circle cx="148" cy="{cy - 50}" r="16" fill="#F2BE3A"/>')
    elif n == 2:   # blocchi arrotondati arancio e blu
        for dx, dy, ww, hh, col in [(-110, -30, 70, 120, ARANCIO_MPR), (-50, -70, 60, 160, "#F2BE3A"), (6, -50, 70, 150, BLU_MPR),
                                    (66, -80, 50, 130, CELESTE), (-80, 50, 90, 60, "#5AA0D6"), (20, 60, 90, 50, ARANCIO_MPR)]:
            p.append(rett(8 + dx, cy + dy, ww, hh, col, 18))
            p.append(rett(8 + dx + ww * 0.35, cy + dy + 20, ww * 0.22, ww * 0.3, BIANCO, 3))
        p.append(segno("2", -140, cy - 70, 66, "#F2BE3A") + segno("3", 160, cy + 70, 60, "#7E9CB5")
                 + segno("≠", -150, cy + 60, 40, ARANCIO_MPR) + segno("=", 160, cy - 20, 40, "#5AA0D6")
                 + segno("+", 8, cy + 150, 40, "#3FA7A0"))
    else:          # isola turchese con le case colorate, 4 e 5
        p.append(isola(8, cy + 42, 125, "#3FA7A0", "#2C7F86",
                       [(-110, 26, 50, ARANCIO_MPR, ROSSO), (-82, 28, 76, "#F2BE3A", ARANCIO_MPR), (-52, 30, 104, ROSSO, BLU_MPR),
                        (-20, 34, 128, BLU_MPR, ARANCIO_MPR), (16, 30, 100, ARANCIO_MPR, "#3FA7A0"), (48, 28, 78, "#3FA7A0", ROSSO),
                        (78, 26, 52, "#F2BE3A", BLU_MPR)]))
        p.append(segno("4", -130, cy - 40, 74, "#3B8DBF") + segno("5", 150, cy - 20, 74, "#3FA7A0")
                 + segno("≠", -150, cy + 70, 36, "#3B8DBF") + segno("=", 160, cy + 80, 36, "#3FA7A0")
                 + segno("+", 130, cy + 150, 32, "#3FA7A0"))
    # marchio Sintab Edizioni
    for i in range(3):
        p.append(rett(-4, h / 2 - 62 + i * 9, 24, 6, BLU_MPR, 3))
    p.append(testo("Sintab Edizioni", 8, h / 2 - 18, 12, BLU_MPR, "sb"))
    return "".join(p)


def mpr():
    # ventaglio come nella foto dell'editore: dall'infanzia (dietro, a sinistra) a quarta e quinta (davanti)
    pos = [(318, 478, -9), (470, 458, -5), (628, 446, -2), (846, 450, 3)]
    p = []
    for n, (cx, cy, a) in enumerate(pos):
        ombra = rett(-190, -235, 380, 470, "#D9D8D2", 4)
        p.append(f'<g transform="translate({cx + 9} {cy + 12}) rotate({a}) scale(1.38)">{ombra}</g>')
        p.append(f'<g transform="translate({cx} {cy}) rotate({a}) scale(1.38)">{copertina_mpr(n)}</g>')
    return svg("Matematica e pensiero relazionale", "".join(p), 1200, 900)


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


# carte-uguale.svg ora è disegnato a mano (Rino e Zezè): carte_uguale() resta solo come riferimento.
for nome, fn in [("testi-aral", testi_aral), ("mpr", mpr)]:
    f = OUT / f"{nome}.svg"
    f.write_text(fn(), encoding="utf-8")
    print(f.name, f.stat().st_size // 1024, "KB")
