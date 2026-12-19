"""Trenino del riquadro ArAl-DDI della home, su fondo bianco (da assets/img/TreninoGemini.png, non nel repository).
Le altre immagini dei riquadri "In evidenza" sono illustrazioni flat: tools/flat_evidenza.py.

    python tools/evidenza.py
"""
from pathlib import Path
from PIL import Image, ImageOps

R = Path(__file__).resolve().parent.parent
OUT = R / "assets" / "img" / "evidenza"
OUT.mkdir(exist_ok=True)
BIANCO = (255, 255, 255)


def su_bianco(im):
    bg = Image.new("RGBA", im.size, BIANCO + (255,))
    bg.alpha_composite(im.convert("RGBA"))
    return bg.convert("RGB")


# --- Trenino (ArAl-DDI): il PNG di Gemini ha già il fondo trasparente (i pixel trasparenti sono grigi:
# vanno composti sul bianco, non ripuliti a mano). Si ritagliano solo i margini vuoti.
im = Image.open(R / "assets/img/TreninoGemini.png").convert("RGBA")
im = im.crop(im.getchannel("A").getbbox())
pulito = ImageOps.expand(su_bianco(im), border=12, fill=BIANCO)
pulito.thumbnail((1400, 1400), Image.LANCZOS)
pulito.save(OUT / "trenino.png", optimize=True)

print("trenino.png", pulito.size)
