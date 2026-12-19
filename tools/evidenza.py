"""Immagini dei riquadri "In evidenza" della home: quadrate 1000x1000 su fondo bianco (come il Logonumeri),
più il trenino del riquadro ArAl-DDI su fondo bianco.

    python tools/evidenza.py <cartella copertine MPR>

Copertine MPR: i .webp trasparenti di Sintab Edizioni (repo Sintab-srl/sito-sintabedizioni, assets/img/).
"""
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageOps

R = Path(__file__).resolve().parent.parent
OUT = R / "assets" / "img" / "evidenza"
OUT.mkdir(exist_ok=True)
LATO = 1000
BIANCO = (255, 255, 255)


def quadrato(im, margine=60):
    """Centra l'immagine in un quadrato bianco LATO x LATO, con un margine."""
    k = (LATO - 2 * margine) / max(im.size)   # anche verso l'alto: i riquadri hanno tutti la stessa scala
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    q = Image.new("RGB", (LATO, LATO), BIANCO)
    q.paste(im, ((LATO - im.width) // 2, (LATO - im.height) // 2), im if im.mode == "RGBA" else None)
    return q


def su_bianco(im):
    bg = Image.new("RGBA", im.size, BIANCO + (255,))
    bg.alpha_composite(im.convert("RGBA"))
    return bg.convert("RGB")


# --- I testi ArAl: copertina di Aritmetica e Algebra (via la cornice grigia dello screenshot)
im = Image.open(R / "wp-content/uploads/2023/12/Screenshot-2023-12-04-alle-17.56.55.png").convert("RGB")
grigio = ImageOps.invert(im.convert("L")).point(lambda v: 255 if v > 15 else 0)
x0, y0, x1, y1 = grigio.getbbox()
copertina = im.crop((x0 + 6, y0 + 6, x1 - 6, y1 - 6))
quadrato(copertina).save(OUT / "testi-aral.jpg", quality=86, optimize=True)

# --- MPR: le 4 copertine a ventaglio (Infanzia, Prima, Seconda-Terza, Quarta-Quinta)
cart = Path(sys.argv[1])
nomi = ["Progetto-ArAl-MPR-Infanzia-Sintab-Edizioni.webp", "prodotto-matematica-e-pensiero-relazionale-classe-prima.webp",
        "MPR-2-3.webp", "MPR-5-6.webp"]
libri = []
for n in nomi:
    b = Image.open(cart / n).convert("RGBA")
    corpo = b.getchannel("A").point(lambda v: 255 if v > 200 else 0).getbbox()  # il libro, senza l'ombra
    b = b.crop(corpo)
    b.thumbnail((10_000, 600), Image.LANCZOS)
    libri.append(b)
tela = Image.new("RGBA", (LATO, LATO), BIANCO + (255,))
angoli, n = [-9, -3, 3, 9], len(libri)
larghezza = libri[0].width
passo = (LATO - 70 * 2 - larghezza) / (n - 1)
for i, (b, a) in enumerate(zip(libri, angoli)):
    # ombra morbida sotto ogni libro, per staccarlo da quello dietro
    ombra = Image.new("RGBA", b.size, (19, 23, 74, 0))
    ombra.putalpha(b.getchannel("A").point(lambda v: 60 if v > 200 else 0))
    for strato, dx in ((ombra, 10), (b, 0)):
        r = strato.rotate(-a, resample=Image.BICUBIC, expand=True)
        cx = 70 + larghezza / 2 + i * passo + dx
        cy = LATO / 2 + abs(a) * 6 + dx
        tela.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))
tela.convert("RGB").save(OUT / "mpr.jpg", quality=86, optimize=True)

# --- I materiali ArAl: foto delle carte UGUALE, fondo grigio chiaro portato a bianco
im = Image.open(R / "wp-content/uploads/2024/12/Carte-UGUALE.jpeg").convert("RGB")
hsv = im.convert("HSV")
h, s, v = hsv.split()
# grigio chiaro poco saturo -> bianco, con una rampa per non fare scalini sulle ombre
chiaro = Image.merge("RGB", [c.point(lambda x: 255 if x >= 200 else (x if x < 170 else int(x + (255 - x) * (x - 170) / 30))) for c in im.split()])
neutro = s.point(lambda x: 255 if x < 28 else 0)
im = Image.composite(chiaro, im, neutro)
quadrato(im, margine=30).save(OUT / "carte-uguale.jpg", quality=86, optimize=True)

# --- Trenino (ArAl-DDI): via il fondo grigio. Si riempie da fuori fino al contorno scuro del disegno.
im = Image.open(R / "assets/img/TreninoGemini.png").convert("RGB")
scuro = im.convert("L").point(lambda v: 0 if v < 95 else 255).convert("RGB")
for p in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
    ImageDraw.floodfill(scuro, p, (255, 0, 0), thresh=0)
r, g, _ = scuro.split()
fondo = ImageChops.multiply(r.point(lambda v: 255 if v == 255 else 0), g.point(lambda v: 255 if v == 0 else 0))  # rosso puro = fondo
pulito = Image.composite(Image.new("RGB", im.size, BIANCO), im, fondo)
disegno = ImageOps.invert(fondo).getbbox()
pulito = pulito.crop(disegno)
pulito = ImageOps.expand(pulito, border=12, fill=BIANCO)
pulito.thumbnail((1400, 1400), Image.LANCZOS)
pulito.save(OUT / "trenino.png", optimize=True)

for f in sorted(OUT.iterdir()):
    print(f.name, Image.open(f).size, f.stat().st_size // 1024, "KB")
