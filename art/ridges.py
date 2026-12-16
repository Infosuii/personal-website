"""The valley, from high cirrus down to the pine line."""
from random import random, uniform

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.interpolate import PchipInterpolator

from paint import W, H, brush, clamp, image, mix, noise, pixels, start, write

DEPTH = 1270


def clouds(w, h, scale, stretch):
    y, x = np.mgrid[:h, :w].astype("f")
    field = noise((w, h), scale, 8, 0.58, stretch)
    turbulence = noise((w, h), scale * 0.7, 7, 0.65, stretch)
    return map_coordinates(field, [y + scale * 0.13 / stretch * turbulence,
                                   x + scale * 0.06 * turbulence], order=1, mode="reflect")


def sky(size):
    w, h = size
    y, x = np.ogrid[:h, :w]
    x, y = x.astype("f") / W, y.astype("f") / H
    light = np.exp(-((x - 0.35) / 0.38)**2 - ((y - 0.34) / 0.32)**2)
    f = clouds(w, h, 645, 2.2)
    g = clouds(w, h, 465, 4)
    clear = mix([157, 178, 189], [234, 234, 223], clamp(y * 1.8 + 0.18 * light))
    lit = clamp(0.36 + f * 0.34 + g * 0.14 + 0.46 * light)
    sky = mix(clear, [255, 252, 241], lit)
    sky = mix(sky, [251, 248, 238], clamp(0.12 + light * 0.54 + 0.79 * y))
    return sky


def pines(line, height, value):
    """Clusters of spires at the nearer peaks, not a continuous serrated line."""
    ctx = brush((W, DEPTH))
    ctx.set_source_rgb(*(v / 255 for v in value))
    density = noise((W, 1), 149, 6, 0.6)[0]
    for i in range(int(W * 4 / height)):
        x = int(random() * W)
        y = line[x] + random() * height * 0.4
        r = height * uniform(0.3, 1.1) * (0.78 + 0.52 * density[x])
        if r < 1.2:
            continue
        ctx.move_to(x, y - r)
        width = r * uniform(0.11, 0.25)
        for sign in (1, -1):
            for j in range(1, 12):
                t = j / 11 if sign == 1 else 1.0 - j / 11
                ctx.line_to(x + sign * width * t * uniform(0.3, 1.2), y - r * (1 - t))
        ctx.fill()
    p = np.asarray(image(ctx))
    return p[..., 3].astype("f") / 255


def ridge(canvas, points, strength, tone, tree_height=0):
    # Project a corrugated, lit height field, including occluded faces.
    h, w = canvas.shape[:2]
    x = np.arange(w)
    y = np.arange(DEPTH, dtype="f")[:, None]
    base = h - len(y)
    crest = PchipInterpolator(*zip(*points))(x / w) * H - base
    crest += noise((w, 1), 152, 8, 0.61)[0] * strength * 0.56
    r = noise((w, len(y)), 195, 8, 0.55, 0.55)
    ridgelets = noise((w, len(y)), 54, 6, 0.68, 0.65)
    z = strength * (r * 1.15 + ridgelets * 0.31 + np.abs(r) * 0.48)
    z = gaussian_filter(z, 0.45)
    slope, face = np.gradient(z)
    lit = (face - 0.26 * slope) / np.sqrt(1 + face**2 + slope**2)
    texture = (lit + 0.6 * r + 0.36 * ridgelets) * (2 + strength * 0.17)
    proj = np.rint(y - z + crest).astype(int)
    skyline = np.min(proj, axis=0)
    depth = np.zeros_like(proj)
    np.maximum.at(depth, (np.clip(proj, 0, len(y) - 1), x), y.astype(int))
    depth = np.maximum.accumulate(depth, axis=0)
    shade = texture[depth, x]
    edge = clamp(y - skyline + 1.0)
    if tree_height:
        edge = np.maximum(edge, pines(skyline, tree_height, tone))
    rock = np.array(tone, dtype="f") + shade[..., None]
    fog = clouds(w, len(y), 360, 5)
    veil = clamp(0.04 + (y - skyline) / 270 + fog * 0.145)
    rock = mix(rock, [235, 236, 229], veil * 0.76)
    canvas[base:] = mix(canvas[base:], rock, edge)


def valley():
    start(416)
    size = W, 1450
    canvas = sky(size)
    ridge(canvas, [(0, .31), (.12, .43), (.27, .48), (.4, .38), (.49, .33),
                   (.58, .47), (.75, .29), (.9, .36), (1, .235)], 26, [194, 204, 203])
    ridge(canvas, [(0, .42), (.15, .54), (.3, .55), (.38, .465), (.48, .405),
                   (.57, .435), (.72, .29), (.82, .4), (1, .33)], 30, [155, 170, 174], 5)
    ridge(canvas, [(0, .425), (.12, .49), (.21, .54), (.36, .608), (.55, .445),
                   (.65, .52), (.75, .52), (.91, .405), (1, .35)], 20, [122, 141, 147], 10)
    ridge(canvas, [(0, .48), (.12, .55), (.2, .59), (.31, .645), (.41, .575),
                   (.47, .563), (.54, .507), (.69, .627), (.85, .55), (1, .475)], 18, [85, 105, 109], 20)
    ridge(canvas, [(0, .55), (.055, .596), (.17, .65), (.3, .675), (.44, .64),
                   (.5, .62), (.59, .571), (.68, .55), (.82, .638), (1, .526)], 11, [54, 73, 73], 36)
    h, w = canvas.shape[:2]
    y, x = np.ogrid[:h, :w]
    y, x = y.astype("f") / H, x.astype("f") / W
    fog = clouds(w, h, 446, 5.2)
    air = 0.09 + clamp(0.76 - (y - 0.31) * 2.05 + 0.16 * fog) * 0.72
    bank = np.exp(-((x - 0.214) / 0.19)**2 - ((y - 0.455) / 0.17)**2)
    mist = np.exp(-((y - .65) / .093)**2) * clamp(0.61 + 0.38 * fog)
    canvas = mix(canvas, [246, 244, 234], clamp(air * 0.72 + 0.41 * bank + mist * 0.47))
    grain = noise(size, 1)
    return pixels(canvas + grain[..., None] * 2.05)


if __name__ == "__main__":
    write(valley(), "valley", 85)
