"""Register a cut-out illustration on the same waterline as the lake shader."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

from prints import compact, compact_crop


SIZE = 1440
TIDE = round(SIZE * (1 - .351))  # src/world/ink.ts discards the painted water below this.


def smooth(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def silhouette(image, line=None):
    alpha = np.asarray(image.getchannel("A"))
    if not (alpha < 16).any() or not (alpha > 128).any():
        raise ValueError("Expected a cut-out with real transparency and opaque detail")
    # Ignore faint wisps, stray pixels and sparse strokes below the bank.
    solid = alpha > 80
    rows = np.flatnonzero(solid.mean(axis=1) > .02)
    if not len(rows):
        raise ValueError("No substantial silhouette in source")
    if line is None:
        bank = np.flatnonzero(solid.mean(axis=1) > .24)
        if not len(bank):
            raise ValueError("No horizontal shoreline found; supply --line Y")
        line = int(bank[-1]) + 1
    if not 0 < line <= image.height or solid[line-1].mean() < .08:
        raise ValueError("--line must end on the bank (number of source rows to keep)")
    if solid[:max(1, image.height // 50)].mean() > .25:
        raise ValueError("Sky must be transparent; leave space above the silhouette")
    cols = np.flatnonzero(solid[:line].sum(axis=0) > 2)
    if not len(cols) or cols[-1] - cols[0] < 480 or line - rows[0] < 200:
        raise ValueError("Illustration is too small; use a wide, high-resolution cut-out")
    return image.crop((max(0, cols[0]-8), max(0, rows[0]-16),
                       min(image.width, cols[-1]+9), line)), line


def paint(art, height):
    width = min(1400, round(art.width * height / art.height))
    height = min(height, round(width * art.height / art.width))
    if width < 860 or height < 300:
        raise ValueError("Expected a landscape silhouette roughly twice as wide as tall")
    resized = art.resize((width, height), Image.Resampling.LANCZOS)
    r, g, b, alpha = np.asarray(resized, dtype=np.float32).transpose(2, 0, 1)
    y, x = np.ogrid[0:1:1j*height, -1:1:1j*width]
    edge = smooth(.58, .99, abs(x))
    # Keep the vermilion accents clear of the grey wash and low mist.
    red = smooth(20, 68, r - np.maximum(g, b))
    wash = 249 * ((.27*r + .63*g + .10*b) / 255) ** 1.12
    color = np.dstack((wash-2, wash+1, wash))
    fog = gaussian_filter(np.random.default_rng(74).normal(size=alpha.shape), (6, 48))*35
    haze = (.03 + .14*edge) * smooth(.12, .7, y)
    haze += (.14 + .064*fog) * np.exp(-((y-.8-.03*np.sin(7*x))/.068)**2)
    mist = np.clip(haze + .09*smooth(.91, 1, y), 0, .38)
    color += mist[..., None] * (np.array([243, 243, 233]) - color)
    color += red[..., None] * (np.dstack((r*1.13, g*.79, b*.77)) - color)
    opacity = np.clip((alpha-3)*1.035, 0, 255) * (1-.27*edge) * (1-smooth(.925, 1, abs(x)))
    pixels = np.dstack((color, opacity))
    plate = Image.new("RGBA", (SIZE, SIZE))
    plate.paste(Image.fromarray(np.clip(pixels+.5, 0, 255).astype("uint8")),
                ((SIZE-width)//2, TIDE-height))
    return plate


def reflect(plate):
    # Sample premultiplied colour so ripples don't pull black fringes into the mist.
    rng = np.random.default_rng(431)
    source = np.asarray(plate.convert("RGBa"), dtype=np.float32)
    rows = SIZE - TIDE
    y, x = np.mgrid[:rows, :SIZE].astype(np.float32)
    depth = y / rows
    roll = gaussian_filter(rng.normal(size=y.shape), (.72, 32))*11
    warp = gaussian_filter(rng.normal(size=y.shape), (1.2, 75))*22
    u = x + (3 + depth*17)*roll
    v = TIDE - 1 - y*1.06 + (1.6 + depth*9)*warp
    opacity = .72*(1-smooth(.012, .89, depth))**2 * (.54 + .31*smooth(-1, 1, warp))
    mirror = np.empty((rows, SIZE, 4), dtype="uint8")
    for k in range(4):
        band = gaussian_filter(source[..., k], (.8, 2.1))
        echo = map_coordinates(band, (v, u), order=1, mode="constant")
        mirror[..., k] = np.clip(echo*opacity, 0, 255).astype("uint8")
    water = Image.frombytes("RGBa", (SIZE, rows), mirror.tobytes()).convert("RGBA")
    plate.paste(water, (0, TIDE))


def check(master, small):
    for path, size, line in [(master, (SIZE, SIZE), TIDE), (small, (1080, 720), round(TIDE*.75))]:
        with Image.open(path) as image:
            if image.format != "WEBP" or image.size != size or image.mode != "RGBA":
                raise ValueError(f"{path}: expected transparent WebP {size}")
            a = np.asarray(image.getchannel("A"))
            if a[:20].max() > 8 or a[:line, [0, -1]].max() > 8:
                raise ValueError(f"{path}: visible hard edge")
            # Older procedural prints begin their reflection at .646; the shader cuts at .649.
            bank = round(.646 * size[0])
            if (a[bank-3:line] > 60).mean() < .08:
                raise ValueError(f"{path}: illustration does not reach the waterline")
            if path == master:
                if a[line+16:].max() < 15 or a[-1].max() > 8:
                    raise ValueError(f"{path}: missing or clipped reflection")
                expected = np.asarray(compact_crop(image.getchannel("A")), dtype=np.float32)
            # Allow lossy WebP alpha, but catch a stale print with a different silhouette.
            elif np.abs(expected - a).mean() > 4:
                raise ValueError(f"{path}: compact print does not match the master")


def render(source, folder, line=None, height=718):
    with Image.open(source) as image:
        if image.width * image.height > 24000000 or getattr(image, "is_animated", False):
            raise ValueError("Supply a single still under 24 megapixels")
        art, line = silhouette(image.convert("RGBA"), line)
    plate = paint(art, height)
    reflect(plate)
    master, small = folder / "master.webp", folder / "compact.webp"
    plate.save(master, quality=90, alpha_quality=81, method=6, exact=True)
    with Image.open(master) as decoded:
        compact(decoded, small)
        proof = Image.new("RGB", decoded.size, "#f7f4e8")
        proof.paste(decoded, mask=decoded.getchannel("A"))
        proof.save(folder / "proof.jpg", quality=94)
    check(master, small)
    return line
