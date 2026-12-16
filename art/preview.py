"""A full-size framing check without WebGL."""
from PIL import Image

from paint import H, W, OUT


def load(name):
    return Image.open(OUT / (name + ".webp")).convert("RGBA")


land = Image.new("RGBA", (W, H), "#232821")
land.alpha_composite(load("valley"))
land.alpha_composite(load("maple").resize((1440, 900), Image.Resampling.LANCZOS), (1350, 286))
for layer in ("bank", "field", "reeds"):
    land.alpha_composite(load(layer), (0, 900))
preview = OUT.parents[1] / ".preview"
preview.mkdir(exist_ok=True)
land.resize((1440, 900), Image.Resampling.LANCZOS).save(preview / "land.png")
