"""Small WebGL textures for the lake. Keep the complete prints for static pages."""
from pathlib import Path

from PIL import Image


def compact_crop(image):
    # The live water reflects the camera, so it never samples the painted reflection.
    return image.crop((0, 0, 1440, 960)).resize((1080, 720), Image.Resampling.LANCZOS)


def compact(image, output):
    compact_crop(image).save(output, quality=84, alpha_quality=72, method=5)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    out = root / "src" / "world" / "prints"
    out.mkdir(exist_ok=True)
    for path in sorted((root / "public" / "ink").glob("*.webp")):
        with Image.open(path) as image:
            if path.stem == "hills":
                image.resize((2144, 800), Image.Resampling.LANCZOS).save(
                    out / path.name, quality=82, alpha_quality=69, method=5)
            elif image.size == (1440, 1440) and path.stem not in {"bamboo", "pine", "reeds"}:
                compact(image, out / path.name)
