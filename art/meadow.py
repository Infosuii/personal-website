"""Paint the ground, then two plates of backlit susuki at different depths."""
from math import cos, exp, pi, sin
from random import gauss, random, uniform

import numpy as np
from PIL import Image, ImageFilter

from paint import H, W, brush, clamp, image, mix, noise, pixels, start, write


TOP = 900
SIZE = (W, H - TOP)


def horizon(x):
    return 1251 + 57 * np.cos((x - 730) * .0021) - 46 * np.exp(-((x-2100) / 462)**2)


def boulder(pic, left, top, radius, height):
    x, y = left - radius, top - TOP
    w, h = radius * 2, height
    b = noise((w, h), w / 3, 8, .61)
    m = noise((w, h), 9, 5)
    n = noise((w, h), 60, 5, .52, 2)
    yy, xx = np.mgrid[:h, :w].astype("f")
    u, v = xx / w * 2 - 1, yy / h
    crest = np.abs(u)**3 * .47 + .15 + .066 * b + .018 * m + .046 * n
    side = clamp(6.6 * (v - crest - .21 - .1*b)) * .76
    rock = mix([121, 120, 102], [27, 31, 29], clamp(.35 + .33*u + side + .093*b - .12*n + .1*m))
    stripes = np.where((np.abs(n-.08) < .12) | (np.abs(b) < .06), .76, 1)
    rock *= stripes[..., None]
    a = clamp((v - crest)*75) * clamp(38 * (1 - u*u - (v-.72)**2 + n * .16))
    layer = pixels(rock)
    layer.putalpha(pixels(255 * a))
    pic.alpha_composite(layer, (x, y))


def earth():
    w, h = SIZE
    yy, xx = np.mgrid[:h, :w]
    n = noise(SIZE, 272, 8, .6, 3)
    scale = noise(SIZE, 21, 6, .65)
    height = horizon(xx) - TOP + n*7 + scale*2
    raw = clamp((yy - height + n * 62) / 506)
    tone = mix([91, 92, 72], [24, 31, 30], raw)
    ground = pixels(tone + (scale * 12 + n*5)[..., None])
    ground.putalpha(pixels(255 * clamp(yy - height)))
    for x, y, w, h in [
        (1786,1188,106,99), (1919,1143,98,99), (1989,1135,48,78),
        (2103,1163,146,108), (2293,1141,111,133), (2380,1116,115,138),
        (2526,1155,126,96), (2580,1185,53,80), (2347,1198,102,76),
        (1606,1229,74,69), (1472,1236,39,45), (1805,1207,153,69),
        (2221,1207,138,58), (2042,1204,102,63), (1946,1233,72,44)
    ]:
        boulder(ground, x, y, w, h)
    return ground


def ink(ctx, v, a, plume=False):
    if plume:
        ctx.set_source_rgba(v, v * .983, v * .921, a)
    else:
        ctx.set_source_rgba(.035 + .81*v, .064 + .78*v, .06 + .65*v, a)


def blade(ctx, x, y, height, lean, light):
    drop = random() ** 2
    lean += gauss(0, .46)
    tip_y = y - height * (1 - drop * .68)
    tip_x = x - height * lean
    width = max(.74, height * uniform(.009, .026))
    cx = x + (tip_x - x) * .26
    cy = y - height * uniform(.65, 1.02)
    ink(ctx, light, uniform(.62, 1))
    ctx.move_to(x, y)
    ctx.curve_to(cx, cy, cx - width * .4, cy, tip_x, tip_y)
    ctx.curve_to(cx + width, cy + width, cx + width, cy + width, x + width, y)
    ctx.fill()


def feather(ctx, x, y, h, lean, v):
    # Each stalk starts almost upright. The heavy flowering end bows into the wind.
    tilt = uniform(.62, .78)
    q = uniform(.14, .56)
    count = min(140, int(h*.38) + 5)

    def point(t):
        return (x - h * t * (lean - q + q*t), y - h * t * (1.36 - t * .48))

    ink(ctx, v * .59, .86)
    ctx.set_line_width(max(.66, h * .0068))
    ctx.move_to(x, y)
    ctx.curve_to(*point(.34), *point(.62), *point(tilt))
    ctx.stroke()
    ink(ctx, v * .95, .86, True)
    ctx.set_line_width(max(.65, h * .0084))
    ctx.move_to(*point(tilt))
    ctx.curve_to(*point(.82), *point(.945), *point(1))
    ctx.stroke()
    width = h * uniform(.014, .039)
    length = h * uniform(.068, .13)
    for _ in range(count):
        s = random()
        t = tilt + (1 - tilt) * s
        ox, oy = point(t)
        dx, dy = point(t + length / h * uniform(.23, 1.05))
        spread = width * uniform(-1.1, 1.12) * (.28 + .72 * sin(s*pi)**.6)
        ink(ctx, v * uniform(.82, 1.16), uniform(.34, .92), True)
        ctx.set_line_width(max(.64, width * uniform(.04, .16)))
        ctx.move_to(ox, oy)
        ctx.curve_to(ox - spread*.15, oy + spread*.35,
                     dx + spread*.2, dy + spread*.78, dx - spread*.4, dy + spread)
        ctx.stroke()


def grass(first, last, plane):
    ctx = brush(SIZE)
    ctx.translate(0, -TOP)
    # Paint in depth order. Perspective changes the spacing as well as the size.
    r = noise((W, H), 236, 7, .56, 4)
    swells = noise((W, H), 454, 6, .6, 3.4)
    z = first
    while z < last:
        length = 56 + z * .173 + .00017 * z * z
        x = -60
        while x < W + length * 1.3:
            ix = round(x) % W
            iz = int(z + 160)
            flow = float(swells[iz, ix])
            n = float(r[iz, ix])
            y = horizon(x) + z + flow * 14 + gauss(0, length * .041)
            shade = exp(-((x - 2300)/529)**2 - (z/112)**2)
            bend = .62 + .134 * flow + .103 * sin(z / 41) + .093 * n
            light = max(.034, .38 + flow * .078 + n * .13 - z * .00024 - .25 * shade)
            size = length * uniform(.69, 1.29) * max(.25, 1 + .13*n) * (1 - .65*shade)
            if plane == 2:
                light *= .59
            if z > 98 or shade < .3 or random() < .26:
                for j in range(14):
                    blade(ctx, x + gauss(0, .053*size), y, size * uniform(.34, .87),
                          bend * uniform(.44, 1.21), light * uniform(.13, 1.4))
                ratio = .59 + .36 * n + .14 * flow - shade * 1.82
                if plane == 2:
                    ratio *= .60
                if random() < ratio:
                    for j in range(1 + int(random() * min(4, max(1, 2.4+ratio)))):
                        h = size * uniform(.83, 1.34)
                        lean = gauss(bend, .155)
                        v = min(1.12, max(.24, .83 + .095*n + .061*flow - .00033*z + gauss(0, .11)))
                        feather(ctx, x + gauss(0, .048*size), y, h, lean, v)
            x += max(3, length * uniform(.044, .32))
        z += max(2, length * uniform(.038, .089))
    return image(ctx)


def fallen_leaves():
    ctx = brush(SIZE)
    ctx.translate(0, -TOP)
    for i in range(1905):
        x = gauss(1992, 296)
        y = horizon(x) + gauss(64, 25)
        angle = uniform(0, pi*2)
        ctx.set_source_rgba(uniform(.46, .97), .085, .043, random()*.8)
        ctx.move_to(x, y)
        for k in range(8):
            angle += pi/4
            radius = uniform(1.3, 5.5)
            ctx.line_to(x + radius*cos(angle), y + radius*.47*sin(angle))
        ctx.fill()
    return image(ctx)


def closest():
    ctx = brush(SIZE)
    ctx.translate(0, -TOP)
    for x in (265, 516, 638, 1210, 1615, 1660, 2134, 2469, 2648, 2758, 3031, 3122):
        for _ in range(5):
            height = uniform(311, 522)
            y = uniform(1900, 2090)
            blade(ctx, x, y, height, .72, random()*.19)
            feather(ctx, x + gauss(0, 27), y, height, uniform(.51, .91), uniform(.36, .87))
    return image(ctx).filter(ImageFilter.GaussianBlur(2.6))


def render():
    start(15)
    hillside = earth()
    hillside.alpha_composite(grass(0, 152, 0))
    hillside.alpha_composite(fallen_leaves())
    write(hillside.crop((0, 0, W, 590)), "bank", 81)
    middle = grass(150, 526, 1)
    write(middle, "field", 83)
    near = grass(518, 952, 2)
    near.alpha_composite(closest())
    write(near, "reeds", 78)


if __name__ == "__main__":
    render()
