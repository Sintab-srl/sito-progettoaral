"""Illustrazione flat della pagina "Visita guidata" (/per-cominciare/, /en/guided-tour/): frecce che partono da un punto
verso cinque direzioni, una persona su ogni freccia (i cinque profili di insegnante della pagina); quella centrale in evidenza.
Rivisitazione di omini-frecce-380x267.jpg nello stile del Logonumeri.

    python tools/flat_visita.py   ->  assets/img/visita-guidata.svg
"""
import math
from pathlib import Path

R = Path(__file__).resolve().parent.parent
ARANCIO, BLU, CELESTE, NOTTE = "#F5B23C", "#2C6693", "#C3D8EB", "#13174A"
W, H = 760, 534
ORIGINE = (380, 50)


def bezier(p0, p1, p2, t):
    return tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t ** 2 * c for a, b, c in zip(p0, p1, p2))


def freccia(punta, curva, colore, largo=46):
    """Banda curva dall'origine alla punta, che si allarga, con la testa a triangolo."""
    p0, p2 = ORIGINE, punta
    p1 = ((p0[0] + p2[0]) / 2 + curva, (p0[1] + p2[1]) / 2 - abs(curva) * 0.3)
    n, sx, dx = 40, [], []
    fine = 0.82                                   # la banda finisce dove comincia la testa
    for i in range(n + 1):
        t = fine * i / n
        x, y = bezier(p0, p1, p2, t)
        x2, y2 = bezier(p0, p1, p2, min(t + 0.01, 1))
        a = math.atan2(y2 - y, x2 - x)
        w = 4 + (largo / 2 - 4) * (t / fine) ** 0.8
        sx.append((x - math.sin(a) * w, y + math.cos(a) * w))
        dx.append((x + math.sin(a) * w, y - math.cos(a) * w))
    x, y = bezier(p0, p1, p2, fine)
    xa, ya = bezier(p0, p1, p2, fine - 0.01)
    a = math.atan2(y - ya, x - xa)
    testa = largo * 0.95
    t1 = (x - math.sin(a) * testa, y + math.cos(a) * testa)
    t2 = (x + math.sin(a) * testa, y - math.cos(a) * testa)
    punti = sx + [t1, p2, t2] + dx[::-1]
    d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in punti) + "Z"
    return f'<path fill="{colore}" d="{d}"/>', bezier(p0, p1, p2, 0.6)


def persona(x, y, colore, scala=1.0):
    """Pittogramma: testa e busto arrotondato, appoggiato in (x, y)."""
    s = scala
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s})">'
            f'<circle cx="0" cy="-92" r="19" fill="{colore}"/>'
            f'<path fill="{colore}" d="M-26,-2 L-26,-46 Q-26,-68 -4,-68 L4,-68 Q26,-68 26,-46 L26,-2 Q26,4 20,4 L-20,4 Q-26,4 -26,-2Z"/>'
            '</g>')


# punte delle frecce (da sinistra a destra) e curvatura; la centrale è quella "tua"
frecce = [((70, 250), -40, BLU), ((175, 420), -30, BLU), ((630, 420), 30, BLU), ((690, 250), 40, BLU),
          ((380, 495), 0, ARANCIO)]
corpo, persone = [], []
for punta, curva, col in frecce:
    path, dove = freccia(punta, curva, col, largo=58 if col == ARANCIO else 46)
    corpo.append(path)
    centrale = col == ARANCIO
    persone.append(persona(dove[0], dove[1] + 10, NOTTE if centrale else CELESTE, 1.15 if centrale else 0.9))
# le persone in secondo piano prima, quella centrale per ultima
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
       f'<title>Visita guidata</title><rect width="{W}" height="{H}" fill="#FFFFFF"/>'
       + "".join(corpo) + "".join(persone[:-1][::-1]) + persone[-1] + "</svg>\n")
f = R / "assets" / "img" / "visita-guidata.svg"
f.write_text(svg, encoding="utf-8")
print(f.name, len(svg), "byte")
