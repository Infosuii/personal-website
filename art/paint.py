"""Offline brushes for the landscape. Coordinates in a 2880 x 1800 master."""
from pathlib import Path
from random import seed

import cairo
import numpy as np
from PIL import Image


W, H = 2880, 1800
OUT = Path(__file__).resolve().parents[1] / "public" / "scene"


def start(n):
    seed(n)
    np.random.seed(n)


def clamp(x):
    return np.clip(x, 0, 1)


def mix(a, b, amount):
    a = np.asarray(a, dtype="f")
    return a + (np.asarray(b, dtype="f") - a) * np.asarray(amount, dtype="f")[..., None]


def noise(size, span, layers=1, decay=0.55, aspect=1.0):
    """Anisotropic fractal noise; span is measured horizontally in pixels."""
    w, h = size
    result = np.zeros((h, w), dtype="f")
    for i in range(layers):
        grid = (max(2, round(h * aspect / span)), max(2, round(w / span)))
        level = Image.fromarray(np.random.standard_normal(grid).astype("f"))
        result += np.asarray(level.resize(size, Image.Resampling.BICUBIC)) * decay**i
        span *= 0.5
    return result


def brush(size, scale=1):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, size[0] * scale, size[1] * scale)
    ctx = cairo.Context(surface)
    ctx.scale(scale, scale)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    return ctx


def image(ctx):
    surface = ctx.get_target()
    size = (surface.get_width(), surface.get_height())
    return Image.frombytes("RGBa", size, surface.get_data(), "raw", "BGRa").convert("RGBA")


def pixels(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))


def write(img, name, quality=92):
    img.save(OUT / (name + ".webp"), quality=quality, method=5)
    downsample(img, name)


def downsample(img, name):
    size = (img.width * 2 // 3, round(img.height * 2 / 3))
    small = img.resize(size, Image.Resampling.LANCZOS)
    small.save(OUT / (name + "-sm.webp"), quality=86, method=5)
