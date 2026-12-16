"""Bake small texture atlases, not frames. All the bending and lighting is live."""
import json
from math import cos, sin, pi
from random import gauss, random, uniform

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

from maple import FAR, LIMBS, NEAR
from paint import OUT, brush, image, pixels, start

DEST = OUT.parent / "world"


def save(im, name, quality=89):
    im.save(DEST / (name + ".webp"), quality=quality, method=5)


def blade_atlas():
    w, h = 256, 512
    ctx = brush((4*w, h), 2)
    for col in range(4):
        ctx.save()
        ctx.translate((col + .5)*w, h)
        for _ in range(87):
            base = uniform(-59, 59)
            sway = gauss(0, 26)
            tip = max(-124, min(124, base + sway * 1.14))
            length = uniform(104, 370)
            v = uniform(.08, .66)
            ctx.set_source_rgba(v*.97, v, v*.87, .98)
            ctx.move_to(base, 0)
            ctx.curve_to(base, -.4*length, tip-sway*.4, -length, tip, -length)
            ctx.curve_to(tip-sway*.4+5, -length+8, base+9, -.4*length, base+5, 0)
            ctx.fill()

        for _ in range([15, 10, 18, 5][col]):
            x = uniform(-91, 91)
            h1 = uniform(295, 476)
            vx = uniform(-17, 17)
            brightness = uniform(.82, 1.02)
            ctx.set_source_rgb(.55, .54, .42)
            ctx.set_line_width(uniform(1, 2))
            ctx.move_to(x*.76, 0)
            ctx.curve_to(x*.89, -h1*.36, x-vx, -h1*.67, x, -h1)
            ctx.stroke()
            length = uniform(70, 147)
            plume = uniform(6, 15)
            for _ in range(145):
                p = random()
                y = -h1 + length*(1-p)
                b = x - vx*(1-p)*.78
                l = uniform(11, 31)
                k = plume*uniform(-1, 1)*(.5+.6*sin(p*pi))
                v = brightness * uniform(.86, 1.24)
                ctx.set_source_rgba(v, v*.994, v*.946, uniform(.42, .97))
                ctx.set_line_width(uniform(.6, 1.6))
                ctx.move_to(b+k*.07, y)
                ctx.curve_to(b+k*.7, y-l*.43, b+k*.94, y-l*.76, b+k, y-l)
                ctx.stroke()
        ctx.restore()
    save(image(ctx).resize((4*w, h), Image.Resampling.LANCZOS), "susuki", 92)


def leaf(ctx, x, y, a, size, value, details=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(a)
    ctx.scale(size, size)
    ctx.set_line_width(.012)
    ctx.set_source_rgb(value*.74, .072, .025)
    ctx.move_to(0, -.12)
    ctx.curve_to(0, .22, -.06, .25, .096, .55)
    ctx.stroke()
    for i in range(-3, 4):
        ctx.save()
        ctx.rotate(i*.66 + .037 * cos(i*4))
        d = (1-.056*i*i)*uniform(.92, 1.02)
        ctx.scale(d, d)
        ctx.move_to(0, 0)
        for j in [-1, 1]:
            for t in range(12):
                q = t if j == -1 else 11-t
                w = .095*sin(pi * (q+.26)/11.6)**.84+.096*(1-q/11)
                ctx.line_to(w*j, -.25-q*.066)
                ctx.line_to((w+.027)*j, -.25-q*.066-.042)
            ctx.line_to(0, -.99 if j == -1 else 0)
        v = value * uniform(.86, 1.14)
        ctx.set_source_rgb(v, .016+.19*v**2, .034+.077*v)
        ctx.fill()
        if details:
            ctx.set_source_rgba(.3, .012, .008, .75)
            ctx.set_line_width(.011)
            ctx.move_to(0, 0)
            ctx.line_to(0, -.96)
            ctx.stroke()
            for k in range(11):
                y = -.12-.063*k
                for s in [-1, 1]:
                    ctx.set_line_width(.004)
                    ctx.move_to(0, y)
                    ctx.line_to(.135*s*(1-k*.04), y-.117)
                    ctx.stroke()
        ctx.restore()
    ctx.restore()


def autumn():
    w = 192
    ctx = brush((w*4, w), 2)
    for i in range(4):
        ctx.save()
        ctx.translate(w*(.5+i), w*.5)
        for _ in range(10):
            ctx.set_source_rgb(.14, .07, .025)
            ctx.set_line_width(.89)
            ctx.move_to(13, 20)
            ctx.line_to(uniform(-51, 49), uniform(-44, 53))
            ctx.stroke()
        for _ in range([86, 46, 71, 54][i]):
            a = uniform(0, 2 * pi)
            r = random()**.62
            x, y = cos(a)*r*76, sin(a)*r*68
            k = uniform(.45, .91) - .0027*y
            leaf(ctx, x, y, a+uniform(-1, 1), uniform(8, 20), k)
        ctx.restore()
    save(image(ctx).resize((w*4, w), Image.Resampling.LANCZOS), "momiji")
    ctx = brush((320, 320), 2)
    leaf(ctx, 160, 188, .041, 154, .86, True)
    save(image(ctx).resize((320, 320), Image.Resampling.LANCZOS), "leaf", 96)


def surfaces():
    w = 512
    y, x = np.mgrid[:w, :w].astype("f")/w

    def fbm(n, layers):
        result = np.zeros_like(y)
        for i in range(layers):
            tile = np.random.randn(n, n)
            result += map_coordinates(tile, [y*n, x*n], mode="grid-wrap")*.61**i
            n *= 2
        return result

    cloud = fbm(4, 7)
    grain = fbm(34, 4)
    fiber = np.sin(2*pi*(x*61 + .55*cloud + .12*grain))
    save(pixels(np.dstack([128+51*cloud, 128+51*grain, 122+44*fiber+27*grain])), "fibers", 93)


if __name__ == "__main__":
    start(116)
    blade_atlas()
    autumn()
    surfaces()
    # Keep the hand-drawn tree's silhouette while giving its branches depth.
    (OUT.parents[1]/"src/world/branches.json").write_text(json.dumps({
        "limbs": LIMBS, "front": NEAR, "back": FAR,
    }, indent=None) + "\n")
