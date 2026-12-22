"""Models leaves and flowers, then renders them to transparent card atlases.

uv run --no-project --python 3.11 --with 'bpy==4.5.*' --with pillow python art/island/foliage.py
"""
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / ".preview/foliage"
OUT = ROOT / "src/island/files"
WORK.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)


class Sheet:
    """Collects coloured triangles for one card."""

    def __init__(self):
        self.v, self.f, self.c = [], [], []

    def poly(self, points, color, center=None):
        """A fan around `center`, so outlines may be concave."""
        n = len(self.v)
        points = [np.asarray(p, float) for p in points]
        mid = np.asarray(center if center is not None else sum(points) / len(points), float)
        self.v += [mid, *points]
        inner = [c * .8 for c in color]
        self.c += [inner] + [color] * len(points)
        self.f += [(n, n + 1 + i, n + 1 + (i + 1) % len(points)) for i in range(len(points))]

    def ribbon(self, path, widths, color, side=(1, 0, 0), tip=None):
        n = len(self.v)
        side = np.asarray(side, float)
        m = len(path)
        for i, (p, w) in enumerate(zip(path, widths)):
            p = np.asarray(p, float)
            k = i / (m - 1)
            tone = np.asarray(color) * (1 - k) + np.asarray(tip if tip is not None else color) * k
            self.v += [p - side * w / 2, p + side * w / 2]
            self.c += [list(tone)] * 2
            if i:
                a = n + 2 * i
                self.f.append((a - 2, a - 1, a + 1, a))

    def strand(self, path, widths, color, tip=None):
        """A ribbon that always shows its full width to the camera (looking along +y)."""
        n, m = len(self.v), len(path)
        for i, (p, w) in enumerate(zip(path, widths)):
            a, b = np.asarray(path[max(0, i - 1)], float), np.asarray(path[min(m - 1, i + 1)], float)
            d = b - a
            s = np.array([d[2], 0, -d[0]])
            s /= np.linalg.norm(s) + 1e-9
            k = i / (m - 1)
            tone = np.asarray(color) * (1 - k) + np.asarray(tip if tip is not None else color) * k
            self.v += [np.asarray(p, float) - s * w / 2, np.asarray(p, float) + s * w / 2]
            self.c += [list(tone)] * 2
            if i:
                q = n + 2 * i
                self.f.append((q - 2, q - 1, q + 1, q))


def rot(axis, a):
    axis = np.asarray(axis, float)
    axis /= np.linalg.norm(axis)
    x, y, z = axis
    c, s = math.cos(a), math.sin(a)
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def tint(rng, color, spread=.12):
    k = 1 + rng.uniform(-spread, spread)
    return [min(1, max(0, c * k * (1 + rng.uniform(-spread, spread) * .4))) for c in color]


def leaf(outline, rng, at, size, tilt, color, sheet, bend=.22):
    m = rot((0, 1, 0), rng.uniform(0, math.tau)) if tilt is None else rot((0, 1, 0), tilt)
    m = rot((rng.uniform(-1, 1), 0, rng.uniform(-1, 1) + .01), rng.uniform(-.75, .75)) @ m
    pts = [m @ np.array([x, -bend * (x * x + y * y), y]) * size + at for x, y in outline]
    sheet.poly(pts, color, center=m @ np.zeros(3) * size + at)


def maple_outline():
    pts = []
    lobes = [(-118, .46), (-78, .78), (-38, .96), (0, 1.08), (38, .96), (78, .78), (118, .46)]
    for i, (deg, length) in enumerate(lobes):
        a = math.radians(deg)
        d, s = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
        for t, w in ((.44, .085), (.6, .1), (.63, .078), (.78, .062)):
            pts.append(d * length * t - s * w)
        pts.append(d * length)
        for t, w in ((.78, .062), (.63, .078), (.6, .1), (.44, .085)):
            pts.append(d * length * t + s * w)
        if i < len(lobes) - 1:
            b = math.radians((deg + lobes[i + 1][0]) / 2)
            pts.append(np.array([math.sin(b), math.cos(b)]) * .27)
    pts.append(np.array([0, -.1]))
    return pts


def ginkgo_outline(rng):
    pts = [np.array([0, 0])]
    for i in range(23):
        k = i / 22
        a = math.radians(-66 + 132 * k)
        r = 1 - .30 * math.exp(-((k - .5) * 17) ** 2) - .05 * abs(math.sin(k * 21 + rng.random())) - .16 * abs(k - .5) ** 3 * 8
        pts.append(np.array([math.sin(a) * r, math.cos(a) * r]))
    return pts


def lance(width=.11):
    left = [np.array([-width * math.sin(math.pi * t ** .62), t]) for t in np.linspace(0, 1, 9)]
    right = [np.array([width * math.sin(math.pi * t ** .62), t]) for t in np.linspace(1, 0, 9)]
    return left + right[1:-1]


def twigs(sheet, rng, reach, count=5, color=(.05, .035, .03)):
    ends = []
    for _ in range(count):
        a = rng.uniform(0, math.tau)
        end = np.array([math.cos(a), 0, math.sin(a)]) * reach * rng.uniform(.55, 1)
        mid = end * .5 + np.array([rng.uniform(-.1, .1), 0, rng.uniform(-.1, .1)])
        path = [np.zeros(3) + [0, .3, 0], mid + [0, .3, 0], end + [0, .3, 0]]
        sheet.strand(path, (.022, .014, .006), color)
        ends.append((mid, end))
    return ends


def cluster(kind, rng):
    s = Sheet()
    if kind == "maple":
        outline = maple_outline()
        twigs(s, rng, .7)
        for i in range(86):
            r, a = .84 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
            at = np.array([math.cos(a) * r, rng.uniform(-.28, .28), math.sin(a) * r])
            leaf(outline, rng, at, rng.uniform(.11, .185), a + rng.uniform(-.9, .9) + math.pi / 2 * 0, tint(rng, (.83, .83, .83), .22), s)
    elif kind == "ginkgo":
        twigs(s, rng, .7, color=(.16, .12, .08))
        for _ in range(105):
            r, a = .84 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
            at = np.array([math.cos(a) * r, rng.uniform(-.28, .28), math.sin(a) * r])
            leaf(ginkgo_outline(rng), rng, at, rng.uniform(.1, .17), None, tint(rng, (.85, .85, .85), .18), s, .12)
    elif kind == "sakura":
        twigs(s, rng, .8, 4, color=(.1, .06, .055))
        for _ in range(64):
            r, a = .83 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
            at = np.array([math.cos(a) * r, rng.uniform(-.3, .3), math.sin(a) * r])
            face = rot((rng.uniform(-1, 1), .01, rng.uniform(-1, 1)), rng.uniform(0, 1.05))
            size, turn, tone = rng.uniform(.075, .115), rng.random() * 6, tint(rng, (.9, .84, .86), .07)
            for p in range(5):
                m = face @ rot((0, 1, 0), turn + p * math.tau / 5)
                shape = [(0, .08), (-.3, .45), (-.36, .75), (-.2, .98), (-.04, .9), (.04, .9), (.2, .98), (.36, .75), (.3, .45)]
                s.poly([m @ np.array([x, -.16 * z, z]) * size + at for x, z in shape], tone, m @ np.array([0, -.03, .5]) * size + at)
            for _ in range(7):
                q = rng.uniform(0, math.tau)
                end = face @ np.array([math.cos(q) * .33, -.3, math.sin(q) * .33]) * size + at
                s.strand([face @ np.array([0, -.1, 0]) * size + at, end], (.005, .005), (.62, .27, .33), (.85, .62, .3))
    elif kind == "pine":
        for _ in range(17):
            r, a = .66 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
            at = np.array([math.cos(a) * r, rng.uniform(-.25, .25), math.sin(a) * r * .8 - .1])
            s.strand([at * .2 + [0, .3, -.12], at + [0, .1, 0]], (.026, .014), (.09, .062, .045))
            for _ in range(74):
                b = rng.gauss(0, .92)
                d = np.array([math.sin(b), rng.uniform(-.7, .7), math.cos(b)])
                l = rng.uniform(.2, .34)
                bend = np.array([d[0] * .1, 0, .07])
                s.strand([at, at + d * l * .55, at + d * l + bend * l], (.0105, .0095, .003), tint(rng, (.42, .5, .4), .22), tint(rng, (.72, .8, .6), .16))
    elif kind == "bamboo":
        shape = lance(.085)
        for _ in range(15):
            r, a = .55 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
            at = np.array([math.cos(a) * r, rng.uniform(-.25, .25), math.sin(a) * r + .2])
            s.strand([np.array([0, .3, .3]), at], (.01, .006), (.45, .5, .3))
            for _ in range(rng.randint(3, 6)):
                leaf(shape, rng, at, rng.uniform(.3, .5), math.pi + rng.uniform(-1.05, 1.05), tint(rng, (.75, .82, .7), .2), s, .16)
    elif kind == "cedar":
        # Sugi carries its needles on hanging cords, so a bough reads as a bunch of soft ropes, never as a flat leaf.
        def cord(at, a, l, dark):
            d, sag = np.array([math.sin(a), 0, math.cos(a)]), rng.uniform(.2, .5)
            path = [at + d * l * t + np.array([0, 0, -sag * l * t * t]) for t in np.linspace(0, 1, 15)]
            low, tip = tint(rng, (.36 * dark, .43 * dark, .34 * dark), .14), tint(rng, (.68 * dark, .77 * dark, .53 * dark), .12)
            s.strand(path, np.linspace(.02, .006, 15), low, tip)
            for j in range(1, 15):
                run = path[j] - path[j - 1]
                along, size = math.atan2(run[0], run[2]), .052 * (1 - .55 * j / 15)
                for side in (-1, 1):
                    q = along + side * rng.uniform(.4, .75)
                    end = path[j] + np.array([math.sin(q), rng.uniform(-.4, .4), math.cos(q)]) * size
                    s.strand([path[j], end], (.0085, .002), low, tip)
        for _ in range(6):
            a = rng.uniform(0, math.tau)
            s.strand([np.array([0, .32, .2]), np.array([math.cos(a) * .5, .32, math.sin(a) * .34 + .1])], (.02, .006), (.1, .07, .05))
        for i in range(120):
            r, a = .6 * ((i + .5) / 120) ** .62, i * 2.39996 + rng.uniform(-.3, .3)
            at = np.array([math.cos(a) * r, .3 - .6 * rng.random(), math.sin(a) * r * .74 + .16])
            out = math.atan2(at[0], at[2] + .1) if r > .16 else rng.uniform(0, math.tau)
            for _ in range(4):
                cord(at, out + rng.gauss(0, .5), rng.uniform(.13, .24) + .22 * r * rng.random(), rng.uniform(.62, 1.1))
    elif kind == "fern":
        # One frond, standing. The site arches it.
        lean = rng.uniform(-.05, .05)
        spine = lambda t: np.array([lean * math.sin(t * 3), 0, -.97 + 1.92 * t])
        s.strand([spine(t) for t in np.linspace(0, 1, 16)], np.linspace(.03, .006, 16), (.3, .27, .14), (.5, .62, .3))
        for i in range(23):
            t = .12 + .86 * i / 22
            l = .44 * math.sin(math.pi * min(1, t * .92 + .1)) ** .8 * (1 - .25 * t) + .015
            for side in (-1, 1):
                a, at = side * rng.uniform(1.12, 1.3) * (1 - .22 * t), spine(t)
                d = np.array([math.sin(a), rng.uniform(-.12, .12), math.cos(a)])
                path = [at + d * l * u + np.array([0, 0, -.12 * l * u * u]) for u in np.linspace(0, 1, 12)]
                tone, tip = tint(rng, (.4, .55, .27), .13), tint(rng, (.68, .82, .42), .1)
                s.strand(path, np.linspace(.011, .004, 12), tone, tip)
                for j in range(1, 12):
                    w = .05 * (1 - (j / 12.5) ** 2) * min(1, l / .26)
                    for up in (-1, 1):
                        q = a + up * 1.05
                        end = path[j] + np.array([math.sin(q), 0, math.cos(q)]) * w
                        s.strand([path[j], (path[j] + end) / 2, end], (.024, .026, .004), tone, tip)
    return s


def bend(rng, height, amount=.1):
    lean = rng.uniform(-amount, amount)
    return lambda t: np.array([lean * t * t, 0, height * t])


def grassy(s, rng, n, top, color, tip, width=.026):
    for _ in range(n):
        x, l, a = rng.uniform(-.07, .07), rng.uniform(.5, 1) * top, rng.uniform(-.36, .36)
        path = [np.array([x + a * l * t * t, rng.uniform(-.02, .02), l * (t - .16 * abs(a) * t * t * 2)]) for t in np.linspace(0, 1, 8)]
        s.strand(path, [width * (1 - t ** 2.2) + .001 for t in np.linspace(0, 1, 8)], tint(rng, color), tint(rng, tip))


def stem(kind, rng):
    s = Sheet()
    if kind == "susuki":
        axis = bend(rng, 1.36, .1)
        grassy(s, rng, 5, .8, (.14, .17, .08), (.55, .5, .28), .017)
        s.strand([axis(t) for t in np.linspace(0, 1, 12)], np.linspace(.011, .004, 12), (.36, .33, .17), (.72, .6, .42))
        lee = rng.choice((-1, 1))
        racemes = rng.randint(21, 27)
        for i in range(racemes):
            k = i / (racemes - 1)
            at = axis(.7 + .3 * k ** .8)
            a = lee * rng.uniform(-.1, .5) * (1.1 - .5 * k) + rng.uniform(-.13, .13)
            l = rng.uniform(.36, .54) * (1 - .3 * k)
            sag = rng.uniform(.1, .3)
            path = [at + np.array([math.sin(a) * l * t + lee * sag * .62 * l * t ** 2.6, rng.uniform(-.004, .004), math.cos(a) * l * t - sag * l * t ** 3]) for t in np.linspace(0, 1, 44)]
            tone = tint(rng, (.95, .91, .84), .05)
            s.strand(path, np.linspace(.0036, .0014, 44), (.7, .55, .4), tone)
            for j in range(2, 44):
                d = path[j] - path[j - 1]
                q0 = math.atan2(d[0], d[2])
                full = math.sin(math.pi * min(1, .12 + j / 47)) ** .5
                for _ in range(4):
                    q, m = q0 + rng.choice((-1, 1)) * rng.uniform(.07, .42), rng.uniform(.026, .062) * full
                    end = path[j] + np.array([math.sin(q), rng.uniform(-.35, .35), math.cos(q)]) * m
                    s.strand([path[j], (path[j] + end) / 2 + np.array([0, 0, .002]), end], (.0034, .003, .0007), tint(rng, (.86, .76, .64), .08), tone)
    elif kind == "lily":
        axis = bend(rng, 1.36, .05)
        s.strand([axis(t) for t in np.linspace(0, 1, 9)], np.linspace(.034, .026, 9), (.13, .2, .07), (.26, .34, .12))
        top = axis(1)
        flowers = rng.randint(6, 8)
        for f in range(flowers):
            az = f / flowers * math.tau + rng.uniform(-.2, .2)
            out = np.array([math.cos(az), math.sin(az), .52])
            out /= np.linalg.norm(out)
            root = top + out * .075
            side = np.cross(out, (0, 0, 1))
            side /= np.linalg.norm(side)
            over = np.cross(side, out)
            s.strand([top, root], (.016, .02), (.3, .3, .1), (.6, .05, .05))
            for p in range(6):
                q = p / 6 * math.tau + rng.uniform(-.15, .15)
                r = side * math.cos(q) + over * math.sin(q)
                across = np.cross(out, r)
                path, l = [], rng.uniform(.3, .37)
                for t in np.linspace(0, 1, 13):
                    curl = 2.75 * t
                    path.append(root + (out * math.sin(curl) * .5 + r * (1 - math.cos(curl)) * .52) * l + across * .013 * math.sin(t * 19 + p))
                s.ribbon(path, [.041 * math.sin(math.pi * (t * .86 + .1)) ** .6 for t in np.linspace(0, 1, 13)], tint(rng, (.62, .02, .03)), across, tint(rng, (.95, .10, .07)))
                path = [root + (out * (t * .95 - .12 * t * t) + r * .34 * t + np.array([0, 0, .34 * t * t])) * .46 for t in np.linspace(0, 1, 10)]
                s.strand(path, np.linspace(.0075, .005, 10), (.75, .05, .05), (.97, .2, .13))
                e = path[-1]
                s.strand([e - [.011, 0, .003], e + [.011, 0, .003]], (.011, .011), (.5, .2, .07))
    elif kind == "iris":
        grassy(s, rng, 7, 1.12, (.06, .17, .07), (.24, .44, .16), .052)
        axis = bend(rng, 1.4, .05)
        s.strand([axis(t) for t in np.linspace(0, 1, 9)], np.linspace(.026, .02, 9), (.10, .22, .08), (.2, .34, .13))
        top = axis(1)
        turn = rng.uniform(0, math.tau)
        deep, pale = tint(rng, (.10, .075, .52), .1), tint(rng, (.30, .25, .86), .1)
        for p in range(3):
            a = turn + p * math.tau / 3
            r, across = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
            path = [top + r * (.05 + .26 * math.sin(t * 1.9)) + np.array([0, 0, .1 * math.sin(t * 2.6) - .3 * t ** 2.3]) for t in np.linspace(0, 1, 13)]
            s.ribbon(path, [.045 + .21 * math.sin(math.pi * min(1, t * .98)) ** .8 * t ** .5 for t in np.linspace(0, 1, 13)], pale, across, deep)
            mark = [q + np.array([0, -.004, .006]) + r * .004 for q in path[1:7]]
            s.ribbon(mark, np.linspace(.03, .006, 6), (.95, .8, .22), across, (.96, .93, .8))
            a += math.pi / 3
            r, across = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
            path = [top + r * (.03 + .1 * math.sin(t * 2.6)) + np.array([0, 0, .33 * t]) for t in np.linspace(0, 1, 9)]
            s.ribbon(path, [.03 + .115 * math.sin(math.pi * min(1, t)) for t in np.linspace(0, 1, 9)], deep, across, pale)
        bud = axis(.8)
        s.strand([bud, bud + [.05, 0, .1], bud + [.065, 0, .23]], (.02, .045, .004), (.14, .28, .1), (.16, .12, .6))
    elif kind == "daisy":
        grassy(s, rng, 7, .7, (.08, .16, .07), (.3, .42, .17), .016)
        for _ in range(rng.randint(4, 6)):
            lean, h = rng.uniform(-.3, .3), rng.uniform(.95, 1.52)
            path = [np.array([lean * t * t, rng.uniform(-.02, .02), h * t]) for t in np.linspace(0, 1, 7)]
            s.strand(path, np.linspace(.013, .009, 7), (.12, .2, .08), (.3, .38, .17))
            face = rot((1, 0, 0), rng.uniform(-1.2, -.3)) @ rot((0, 0, 1), rng.uniform(-.8, .8))
            size = rng.uniform(.085, .125)
            petals = rng.randint(12, 16)
            for p in range(petals):
                m = face @ rot((0, 1, 0), p / petals * math.tau)
                s.poly([m @ np.array([x, -.12 * z * z, z]) * size + path[-1] for x, z in ((0, .1), (-.13, .5), (-.12, .88), (0, 1), (.12, .88), (.13, .5))], tint(rng, (.93, .92, .9), .05))
            s.poly([face @ np.array([math.cos(a) * .24, -.12, math.sin(a) * .24]) * size + path[-1] for a in np.linspace(0, math.tau, 12, endpoint=False)], (.86, .6, .12))
    return s


def bit(kind, rng):
    """One loose leaf or petal, for the wind to carry."""
    s = Sheet()
    if kind == "maple":
        leaf(maple_outline(), rng, np.zeros(3), .82, 0, (.86, .86, .86), s, .1)
        s.strand([np.array([0, 0, 0]), np.array([.05, 0, -.4])], (.05, .02), (.6, .6, .6))
    elif kind == "ginkgo":
        leaf(ginkgo_outline(rng), rng, np.array([0, 0, -.45]), .95, 0, (.9, .9, .9), s, .1)
        s.strand([np.array([0, 0, -.45]), np.array([.04, 0, -.9])], (.05, .02), (.8, .8, .7))
    elif kind == "petal":
        shape = [(0, -.8), (-.42, -.3), (-.56, .2), (-.4, .66), (-.08, .52), (.08, .52), (.4, .66), (.56, .2), (.42, -.3)]
        s.poly([np.array([x, -.1 * z * z, z]) for x, z in shape], (.93, .88, .9))
    else:  # a strip of paper
        s.ribbon([np.array([.05 * math.sin(t * 5), 0, t * 1.7 - .85]) for t in np.linspace(0, 1, 9)], [.42] * 9, (.93, .91, .85))
    return s


def setup(w, h, span, center):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 96
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.cycles.transparent_max_bounces = 4
    scene.render.film_transparent = True
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "16"
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.12
    scene.world = world
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = span
    cam.location = (0, -8, center)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    mat = bpy.data.materials.new("petal")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    attr = nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "tone"
    diff, trans, mixer, out = (nodes.new(n) for n in ("ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    mixer.inputs[0].default_value = .4
    links.new(attr.outputs["Color"], diff.inputs[0])
    links.new(attr.outputs["Color"], trans.inputs[0])
    links.new(diff.outputs[0], mixer.inputs[1])
    links.new(trans.outputs[0], mixer.inputs[2])
    links.new(mixer.outputs[0], out.inputs[0])
    return scene, mat


def render(sheet, w, h, span, center, path):
    scene, mat = setup(w, h, span, center)
    mesh = bpy.data.meshes.new("card")
    mesh.from_pydata([tuple(v) for v in sheet.v], [], sheet.f)
    attr = mesh.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", np.c_[np.array(sheet.c, float), np.ones(len(sheet.c))].ravel())
    mesh.materials.append(mat)
    scene.collection.objects.link(bpy.data.objects.new("card", mesh))
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def bleed(im):
    """Spread colour under the transparent pixels so mipmaps don't pick up a dark fringe."""
    a = np.asarray(im).astype(float) / 255
    rgb, al = a[..., :3] * a[..., 3:], a[..., 3:].copy()
    out, seen = a[..., :3].copy(), al > .02
    blur_rgb, blur_a = rgb, al
    for _ in range(9):
        blur_rgb = sum(np.roll(blur_rgb, (dy, dx), (0, 1)) for dy, dx in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) / 5
        blur_a = sum(np.roll(blur_a, (dy, dx), (0, 1)) for dy, dx in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) / 5
        fill = ~seen & (blur_a > .001)
        out = np.where(fill, blur_rgb / np.maximum(blur_a, 1e-5), out)
        seen = seen | fill
        blur_rgb, blur_a = out * seen, seen.astype(float)
    mean = rgb.sum((0, 1)) / max(al.sum(), 1)
    out = np.where(seen, out, mean)
    return Image.fromarray((np.dstack([out, al]).clip(0, 1) * 255).round().astype("uint8"))


def sheet(folder, kind, make, w, h, span, center):
    """Four variants side by side. The site stacks the sheets into one array texture as it needs them."""
    page = Image.new("RGBA", (w * 4, h))
    for col in range(4):
        path = WORK / f"{kind}-{col}.png"
        render(make(kind, random.Random(f"{kind}{col}")), w * 2, h * 2, span, center, path)
        page.paste(bleed(Image.open(path).convert("RGBA").resize((w, h), Image.LANCZOS)), (col * w, 0))
    out = OUT / folder / f"{kind}.webp"
    out.parent.mkdir(exist_ok=True)
    page.save(WORK / f"{kind}.png")
    page.save(out, quality=78, alpha_quality=82, method=6, exact=True)
    print("sheet", folder, kind, page.size, out.stat().st_size)


STEMS, LEAVES, BITS = ["susuki", "lily", "iris", "daisy"], ["maple", "ginkgo", "sakura", "pine", "bamboo", "cedar", "fern"], ["maple", "ginkgo", "petal", "paper"]

if __name__ == "__main__":
    which = sys.argv[1:] or ["stems", "leaves", "bits"]
    for kind in STEMS:
        if "stems" in which or kind in which:
            sheet("stems", kind, stem, 512, 1024, 2.0, 1.0)
    for kind in LEAVES:
        if "leaves" in which or kind in which:
            sheet("leaves", kind, cluster, 384, 384, 2.0, 0)
    for kind in BITS:
        if "bits" in which:
            sheet("bits", kind, bit, 64, 64, 2.1, 0)
