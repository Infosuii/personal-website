"""Builds the architecture and props, bakes ambient occlusion and packs one binary.

uv run --no-project --python 3.11 --with 'bpy==4.5.*' --with pillow python art/island/kit.py [names...]
"""
import gzip
import json
import math
import random
import struct
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / ".preview/kit"
OUT = ROOT / "src/island/files"
WORK.mkdir(parents=True, exist_ok=True)

PLAIN, TILE, THATCH, WOOD, STONE, PLASTER, GLOW, METAL = range(8)


def hexa(s):
    v = np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)


RED, INK, TIMBER, PALE, LIME, SLATE, ROCK, STRAW, GOLD, IRON, FLAME = map(hexa, (
    "#b8321c", "#1d1a19", "#4b3324", "#a8794c", "#e9e2d3", "#434a50", "#8d8c84", "#94794d", "#c99a3a", "#2b2c2e", "#ffb765"))


class Kit:
    """y is up. Every face carries colour, uv in metres, a surface kind and a piece number."""

    def __init__(self):
        self.p, self.c, self.uv, self.k, self.piece, self.f, self.smooth = [], [], [], [], [], [], []
        self.now = 0
        self.m = np.eye(4)
        self.stack = []

    def next(self):
        self.now += 1

    def push(self, at=(0, 0, 0), yaw=0, scale=1, tilt=None):
        self.stack.append(self.m.copy())
        t = np.eye(4)
        t[:3, 3] = at
        c, s = math.cos(yaw), math.sin(yaw)
        r = np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.]])
        if tilt:
            axis, a = np.asarray(tilt[0], float), tilt[1]
            axis /= np.linalg.norm(axis)
            K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
            q = np.eye(4)
            q[:3, :3] = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
            r = r @ q
        self.m = self.m @ t @ r @ np.diag([*(np.ones(3) * scale), 1])

    def pop(self):
        self.m = self.stack.pop()

    def add(self, points, faces, color, kind, uv=None, smooth=False):
        n = len(self.p)
        pts = (self.m @ np.c_[np.asarray(points, float), np.ones(len(points))].T).T[:, :3]
        self.p += list(pts)
        color = np.asarray(color, float)
        self.c += list(color if color.ndim == 2 else np.tile(color, (len(pts), 1)))
        self.uv += list(uv if uv is not None else np.zeros((len(pts), 2)))
        self.k += [kind] * len(pts)
        self.piece += [self.now] * len(pts)
        self.f += [tuple(n + i for i in f) for f in faces]
        self.smooth += [smooth] * len(faces)

    def quad(self, a, b, c, d, color, kind, nu=1, nv=1):
        a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d))
        lu, lv = np.linalg.norm(b - a), np.linalg.norm(d - a)
        pts, uv, faces = [], [], []
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv
                pts.append((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v)
                uv.append((u * lu, v * lv))
        for j in range(nv):
            for i in range(nu):
                q = j * (nu + 1) + i
                faces.append((q, q + 1, q + nu + 2, q + nu + 1))
        self.add(pts, faces, color, kind, uv)

    def box(self, center, size, color, kind=WOOD, yaw=0, tilt=None, seg=1.6, taper=1):
        self.push(center, yaw, 1, tilt)
        x, y, z = np.asarray(size, float) / 2
        t = taper
        v = {(sx, sy, sz): np.array([sx * x * (t if sy > 0 else 1), sy * y, sz * z * (t if sy > 0 else 1)]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)}
        n = lambda q: max(1, int(q * 2 / seg))
        for a, b, c, d, nu, nv in (
            ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1), n(x), n(y)), ((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1), n(x), n(y)),
            ((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1), n(z), n(y)), ((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1), n(z), n(y)),
            ((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1), n(x), n(z)), ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1), n(x), n(z))):
            self.quad(v[a], v[b], v[c], v[d], color, kind, nu, nv)
        self.pop()

    def beam(self, a, b, w, h, color, kind=WOOD):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        l = np.linalg.norm(d)
        d /= l
        side = np.cross(d, (0, 1, 0))
        side = side / np.linalg.norm(side) if np.linalg.norm(side) > 1e-4 else np.array([1., 0, 0])
        over = np.cross(side, d)
        c = [a + side * sx * w / 2 + over * sy * h / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        e = [q + d * l for q in c]
        n = max(1, int(l / 1.6))
        for i in range(4):
            j = (i + 1) % 4
            self.quad(c[i], e[i], e[j], c[j], color, kind, n, 1)
        self.quad(*c, color, kind)
        self.quad(*e[::-1], color, kind)

    def tube(self, path, radii, sides, color, kind=WOOD, cap=True):
        path = [np.asarray(q, float) for q in path]
        pts, uv, faces = [], [], []
        length = 0
        ref = np.array([1., .02, .1])
        for i, p in enumerate(path):
            d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
            d /= np.linalg.norm(d)
            s = np.cross(d, ref)
            s /= np.linalg.norm(s)
            o = np.cross(s, d)
            if i:
                length += np.linalg.norm(p - path[i - 1])
            for j in range(sides + 1):
                a = j / sides * math.tau
                pts.append(p + (s * math.cos(a) + o * math.sin(a)) * radii[i])
                uv.append((j / sides * radii[0] * math.tau, length))
            if i:
                for j in range(sides):
                    b = i * (sides + 1) + j
                    faces.append((b - sides - 1, b, b + 1, b - sides))
        self.add(pts, faces, color, kind, uv, True)
        if cap:
            for i, order in ((0, 1), (len(path) - 1, -1)):
                ring = pts[i * (sides + 1):i * (sides + 1) + sides][::order]
                self.add([path[i], *ring], [(0, 1 + j, 1 + (j + 1) % sides) for j in range(sides)], color, kind)

    def lathe(self, profile, sides, color, kind=STONE, smooth=True, power=2):
        """power > 2 squares the circle off, which suits carved stone."""
        pts, uv, faces = [], [], []
        length = 0
        for i, (r, y) in enumerate(profile):
            if i:
                length += math.dist(profile[i - 1], (r, y))
            for j in range(sides + 1):
                a = j / sides * math.tau
                c, s = math.cos(a), math.sin(a)
                k = (abs(c) ** power + abs(s) ** power) ** (-1 / power)
                pts.append((c * r * k, y, s * r * k))
                uv.append((a * max(q[0] for q in profile), length))
            if i:
                for j in range(sides):
                    b = i * (sides + 1) + j
                    faces.append((b - sides - 1, b, b + 1, b - sides))
        self.add(pts, faces, color, kind, uv, smooth)


def skirt(k, inner, outer, y, h, lift, color=SLATE, kind=TILE, thick=.14, under=TIMBER, split=False, n=12, curve=1.55, ridge=.11):
    """A hipped roof between two rectangles: concave slopes, eaves that rise at the corners."""
    (iw, id_), (ow, od) = inner, outer

    def pos(side, s, t, drop=0.):
        t = min(t, 1.)
        w, d = iw + (ow - iw) * t, id_ + (od - id_) * t
        q = abs(s) ** 3.2
        yy = y + h * (1 - t) ** curve + lift * q * t ** 2.2 - drop
        f = 1 + .018 * q * t
        if side == 0: return s * w * f, yy, d * f
        if side == 1: return w * f, yy, -s * d * f
        if side == 2: return -s * w * f, yy, -d * f
        return -w * f, yy, s * d * f

    rows = 7
    for side in range(4):
        if split:
            k.next()
        span = (ow if side % 2 == 0 else od)
        slope = math.hypot(h, (od - id_ if side % 2 == 0 else ow - iw))
        for drop, flip, col, kd in ((0, False, color, kind), (thick, True, under, WOOD)):
            pts, uv, faces = [], [], []
            for j in range(rows + 1):
                for i in range(n + 1):
                    s, t = i / n * 2 - 1, j / rows
                    pts.append(pos(side, s, t, drop * (.35 + .65 * t)))
                    w = (iw + (ow - iw) * t) if side % 2 == 0 else (id_ + (od - id_) * t)
                    uv.append((s * w + 50, t * slope))
            for j in range(rows):
                for i in range(n):
                    b = j * (n + 1) + i
                    f = (b, b + n + 1, b + n + 2, b + 1)
                    faces.append(f[::-1] if flip else f)
            k.add(pts, faces, col, kd, uv, True)
        for i in range(n):
            a, b = i / n * 2 - 1, (i + 1) / n * 2 - 1
            k.add([pos(side, a, 1, thick), pos(side, b, 1, thick), pos(side, b, 1), pos(side, a, 1)], [(0, 1, 2, 3)], color * .6, PLAIN)
        path = [np.array(pos(side, 1, t)) + (0, ridge * .5, 0) for t in np.linspace(0, 1, 8)]
        k.tube(path, [ridge] * 7 + [ridge * 1.35], 6, color * .8, PLAIN)
        # Rafters, seen from below.
        count = int(span * 2 / .55)
        for i in range(count):
            s = (i + .5) / count * 2 - 1
            a, b = np.array(pos(side, s, .25, thick * .9)), np.array(pos(side, s, .97, thick * 1.45))
            k.beam(a, b, .07, .09, under * 1.25)


def gable(k, w, d, y, h, over=.6, color=SLATE, kind=TILE, thick=.16, wall=LIME, curve=1.35, ridge=.16, lift=.18, n=8, trim=TIMBER):
    """Ridge along x. w and d are half sizes of the walls below."""
    ex, ez = w + over, d + over

    def pos(s, t, x, drop=0.):
        return x, y + h * (1 - t) ** curve + lift * abs(x / ex) ** 3 * (.3 + .7 * t) - drop, s * ez * t
    m = 8
    for s in (-1, 1):
        for drop, flip, col, kd in ((0, s < 0, color, kind), (thick, s > 0, trim, WOOD)):
            pts, uv, faces = [], [], []
            for j in range(n + 1):
                for i in range(m + 1):
                    x, t = (i / m * 2 - 1) * ex, j / n
                    pts.append(pos(s, t, x, drop))
                    uv.append((x + 50, t * math.hypot(h, ez)))
            for j in range(n):
                for i in range(m):
                    b = j * (m + 1) + i
                    f = (b, b + m + 1, b + m + 2, b + 1)
                    faces.append(f[::-1] if flip else f)
            k.add(pts, faces, col, kd, uv, True)
        for i in range(m):
            a, b = (i / m * 2 - 1) * ex, ((i + 1) / m * 2 - 1) * ex
            k.add([pos(s, 1, a, thick), pos(s, 1, b, thick), pos(s, 1, b), pos(s, 1, a)], [(0, 1, 2, 3)], color * .6, PLAIN)
        for e in (-1, 1):
            path = [np.array(pos(s, t, e * ex)) + (0, -.05, 0) for t in np.linspace(0, 1, 7)]
            k.tube(path, [thick * .72] * 7, 6, color * .7 if kind == TILE else color * .8, PLAIN)
    for e in (-1, 1):
        pts = [(e * w, y - .05, -d), (e * w, y - .05, d)]
        tri = [pts[0], pts[1]] + [(e * w, pos(1, t, 0)[1] - thick, z) for t, z in ((t, t * ez) for t in np.linspace(.86, 0, 6))] + [(e * w, pos(1, t, 0)[1] - thick, -t * ez) for t in np.linspace(.1, .86, 5)]
        c = (e * w, y + h * .35, 0)
        k.add([c, *tri], [((0, 1 + i, 1 + (i + 1) % len(tri)) if e < 0 else (0, 1 + (i + 1) % len(tri), 1 + i)) for i in range(len(tri))], wall, PLASTER)
        k.beam((e * (w + .03), y + .05, -d * .7), (e * (w + .03), y + .05, d * .7), .08, .14, trim)
        k.beam((e * (w + .03), y, 0), (e * (w + .03), y + h * .8, 0), .08, .12, trim)
    path = [(x, pos(1, 0, x)[1] + ridge * .55, 0) for x in np.linspace(-ex, ex, 9)]
    k.tube(path, [ridge * 1.25] + [ridge] * 7 + [ridge * 1.25], 6, color * .75, PLAIN)


def torii(k, h=5.4, w=3.9, legs=False):
    r = h * .042
    for s in (-1, 1):
        lean = .035 * h
        k.tube([(s * (w / 2 + lean), 0, 0), (s * w / 2, h * .86, 0)], [r * 1.12, r * .94], 14, RED)
        k.tube([(s * (w / 2 + lean), -.3, 0), (s * (w / 2 + lean * .87), h * .11, 0)], [r * 1.26, r * 1.24], 14, INK)
        if legs:
            for z in (-1, 1):
                q = (s * (w / 2 + lean), z * h * .2)
                k.tube([(q[0], -.3, q[1] * 1.12), (q[0], h * .46, q[1])], [r * .62, r * .55], 10, RED)
                k.box((q[0], h * .475, q[1]), (r * 2.2, h * .012, r * 2.2), SLATE * .8, PLAIN)
                k.box((q[0], h * .49, q[1]), (r * 1.4, h * .014, r * 1.4), SLATE, PLAIN)
            for y in (h * .17, h * .38):
                k.beam((s * (w / 2 + lean * .7), y, -h * .235), (s * (w / 2 + lean * .7), y, h * .235), r * .62, r * .95, RED)
    k.beam((-w * .68, h * .665, 0), (w * .68, h * .665, 0), r * .95, r * 1.55, RED)
    k.box((0, h * .76, 0), (r * 1.35, h * .15, r * .9), RED)
    k.box((0, h * .765, r * .62), (r * 1.7, h * .115, r * .22), INK)
    for s in (-1, 1):  # wedges
        k.box((s * (w / 2 + r * 1.35), h * .69, 0), (r * .9, r * .4, r * 1.25), INK)
    top = lambda x: h * .865 + .055 * h * (abs(x) / (w * .86)) ** 2.6
    xs = np.linspace(-w * .84, w * .84, 15)
    for y0, hh, dd, col, kd in ((0, r * 1.25, r * 1.45, RED, WOOD), (r * 1.22, r * .85, r * 2.05, SLATE * .55, PLAIN)):
        for a, b in zip(xs, xs[1:]):
            ya, yb = top(a) + y0 + hh / 2, top(b) + y0 + hh / 2
            k.beam((a * (1 + .02 * (y0 > 0)), ya, 0), (b * (1 + .02 * (y0 > 0)), yb, 0), dd, hh, col, kd)


def stone_lantern(k):
    six = lambda pts, kind=STONE, c=ROCK: k.lathe(pts, 6, c, kind, False)
    six([(0, 0), (.5, 0), (.5, .12), (.42, .2), (.3, .27)])
    k.lathe([(.17, .24), (.155, .3), (.15, .62), (.19, .66), (.19, .71), (.15, .75), (.155, 1.06), (.18, 1.1)], 12, ROCK)
    six([(.18, 1.08), (.36, 1.2), (.4, 1.25), (.4, 1.32), (.28, 1.35)])
    k.lathe([(.135, 1.34), (.135, 1.66)], 6, FLAME, GLOW, False)
    for i in range(6):
        a = i / 6 * math.tau
        k.box((math.cos(a) * .22, 1.5, math.sin(a) * .22), (.085, .34, .085), ROCK, STONE, yaw=-a)
    for y in (1.36, 1.645):
        six([(.13, y - .03), (.25, y - .03), (.25, y + .03), (.13, y + .03)])
    six([(.2, 1.66), (.5, 1.69), (.545, 1.79), (.43, 1.84), (.27, 1.95), (.14, 2.05), (.09, 2.07)])
    k.lathe([(.07, 2.05), (.115, 2.11), (.12, 2.17), (.06, 2.27), (0, 2.34)], 10, ROCK)


def pagoda(k):
    y = 0
    k.box((0, .32, 0), (9.2, .64, 9.2), ROCK, STONE, seg=1)
    k.next()
    k.box((0, .74, 0), (8.2, .22, 8.2), ROCK * .9, STONE, seg=1)
    y = .85
    for level in range(5):
        half = 2.75 - level * .3
        h = 2.5 - level * .16
        eave = half + 2.05 - level * .11
        if level:
            k.next()
            k.box((0, y + .05, 0), (half * 2 + .9, .12, half * 2 + .9), TIMBER)
            for s in range(4):
                k.next()
                k.push(yaw=s * math.pi / 2)
                q = half + .42
                for yy in (.32, .55):
                    k.beam((-q, y + yy, q), (q, y + yy, q), .06, .06, RED)
                for x in np.linspace(-q, q, 6):
                    k.box((x, y + .3, q), (.07, .6, .07), RED)
                k.pop()
        for i in range(12):
            k.next()
            s, j = i // 3, i % 3
            k.push(yaw=s * math.pi / 2)
            x = half * (-1 + j * 2 / 3)
            k.tube([(x, y, half), (x, y + h, half)], [.15, .14], 9, RED)
            k.pop()
        for s in range(4):
            k.push(yaw=s * math.pi / 2)
            for j in range(3):
                k.next()
                a, b = half * (-1 + j * 2 / 3) + .14, half * (-1 + (j + 1) * 2 / 3) - .14
                z = half - .05
                if j == 1:
                    k.quad((a, y + .1, z), (b, y + .1, z), (b, y + h * .82, z), (a, y + h * .82, z), TIMBER * .8, WOOD, 1, 2)
                    for x in np.linspace(a + .12, b - .12, 3):
                        k.box((x, y + h * .44, z + .04), (.06, h * .7, .05), RED * .7)
                else:
                    k.quad((a, y + .1, z), (b, y + .1, z), (b, y + h * .82, z), (a, y + h * .82, z), LIME, PLASTER, 1, 2)
                    k.quad((a + .16, y + h * .34, z + .015), (b - .16, y + h * .34, z + .015), (b - .16, y + h * .7, z + .015), (a + .16, y + h * .7, z + .015), FLAME, GLOW)
                    for x in np.linspace(a + .16, b - .16, 6):
                        k.box((x, y + h * .52, z + .035), (.035, h * .37, .035), INK)
            for yy, t in ((.1, .16), (h * .84, .18)):
                k.next()
                k.beam((-half - .1, y + yy, half), (half + .1, y + yy, half), .16, t, RED)
            k.next()  # bracket sets under the eaves
            for x in np.linspace(-half, half, 4):
                for r, yy in ((.3, .0), (.62, .16), (.96, .32)):
                    k.box((x, y + h * .9 + yy, half + r * .55), (.17, .13, r * 1.1 + .1), TIMBER * 1.3)
                    k.box((x, y + h * .9 + yy, half + r * .8), (.62, .1, .13), RED * .9)
            k.pop()
        top = 2.75 - (level + 1) * .3
        skirt(k, (max(.35, top + .15) if level < 4 else .3,) * 2, (eave, eave), y + h + .02, 1.28 if level < 4 else 2.0, .5, split=True)
        y += h + (1.12 if level < 4 else 1.95)
    k.next()
    k.lathe([(.55, y - .1), (.6, y + .15), (.42, y + .3), (.46, y + .5), (.16, y + .62), (.09, y + .7)], 12, GOLD * .7, METAL)
    k.tube([(0, y + .5, 0), (0, y + 5.4, 0)], [.075, .03], 8, GOLD * .7, METAL)
    for i in range(9):
        k.next()
        yy, r = y + 1.0 + i * .36, .5 - i * .032
        k.lathe([(r * .3, yy), (r, yy - .03), (r * 1.03, yy + .03), (r * .3, yy + .05)], 14, GOLD * .75, METAL)
    k.next()
    k.lathe([(.03, y + 4.5), (.17, y + 4.8), (.1, y + 5.05), (.15, y + 5.2), (.0, y + 5.55)], 10, GOLD, METAL)


def ishigaki(k, w, d, h, batter=.36):
    """Dry-stone castle base with a fan-shaped curve."""
    rng = random.Random(4)
    n = 7
    for side in range(4):
        hw, hd = (w, d) if side % 2 == 0 else (d, w)
        k.push(yaw=side * math.pi / 2)
        for j in range(n):
            ya, yb = h * j / n, h * (j + 1) / n
            o = lambda yy: batter * h * (1 - yy / h) ** 1.7
            m = int((hw + o(ya)) * 2 / 1.15)
            for i in range(m):
                xa = lambda q, yy: (q / m * 2 - 1) * (hw + o(yy))
                j1, j2 = (0 if i == 0 else rng.uniform(-.2, .2)), 0
                bump = rng.uniform(0, .1)
                col = ROCK * rng.uniform(.5, .86)
                a, b = i, i + 1
                g = .025
                c = [(xa(a, ya) + g, ya + g, hd + o(ya)), (xa(b, ya) - g, ya + g, hd + o(ya)), (xa(b, yb) - g, yb - g, hd + o(yb)), (xa(a, yb) + g, yb - g, hd + o(yb))]
                mid = np.mean(c, 0) + (0, 0, .13 + bump)
                k.add([*c, mid], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], col, STONE, [(q[0], q[1]) for q in (*c, mid)])
            k.quad((-hw - o(ya), ya, hd + o(ya) - .06), (hw + o(ya), ya, hd + o(ya) - .06), (hw + o(yb), yb, hd + o(yb) - .06), (-hw - o(yb), yb, hd + o(yb) - .06), ROCK * .16, STONE, 4, 1)
        k.pop()
    k.quad((-w, h, d), (w, h, d), (w, h, -d), (-w, h, -d), ROCK * .5, STONE, 4, 4)


def castle(k):
    ishigaki(k, 8.2, 6.8, 6.6)
    y = 6.6
    tiers = [(7.4, 6.0, 3.4), (6.3, 5.0, 3.0), (5.1, 4.0, 2.8), (4.0, 3.1, 2.6), (3.0, 2.35, 2.7)]
    for i, (w, d, h) in enumerate(tiers):
        k.box((0, y + h / 2, 0), (w * 2, h, d * 2), LIME, PLASTER, seg=1.4)
        k.box((0, y + h * .13, 0), (w * 2 + .1, h * .26, d * 2 + .1), INK * 2.2, WOOD, seg=1.4)
        for side in range(4):
            hw, hd = (w, d) if side % 2 == 0 else (d, w)
            k.push(yaw=side * math.pi / 2)
            m = max(2, int(hw * 2 / 1.7))
            for j in range(m):
                x = (j + .5) / m * 2 * hw - hw
                k.quad((x - .3, y + h * .42, hd + .02), (x + .3, y + h * .42, hd + .02), (x + .3, y + h * .74, hd + .02), (x - .3, y + h * .74, hd + .02), FLAME * .9, GLOW)
                for q in np.linspace(-.3, .3, 5):
                    k.box((x + q, y + h * .58, hd + .045), (.06, h * .34, .06), INK * 1.6)
                k.box((x, y + h * .4, hd + .06), (.78, .08, .1), LIME * .9, PLASTER)
            k.pop()
        if i < 4:
            nw, nd = tiers[i + 1][:2]
            skirt(k, (nw + .05, nd + .05), (w + 1.35, d + 1.35), y + h - .1, 1.75, .42, thick=.2, under=LIME * .8, n=14, ridge=.14)
            if i in (0, 2):
                for s in (0, math.pi):
                    k.push((0, 0, 0), s)
                    k.push((0, y + h + .25, d + .15), math.pi / 2)
                    gable(k, 1.05, 1.9 - i * .2, 0, 1.75 - i * .15, .32, lift=.1, ridge=.1)
                    k.pop()
                    k.pop()
            if i == 1:
                for s in (math.pi / 2, -math.pi / 2):
                    k.push((0, 0, 0), s)
                    k.push((0, y + h + .25, w + .1), math.pi / 2)
                    gable(k, 1.0, 1.6, 0, 1.5, .3, lift=.1, ridge=.1)
                    k.pop()
                    k.pop()
            y += h + 1.35
        else:
            for s in range(4):
                hw, hd = (w, d) if s % 2 == 0 else (d, w)
                k.push(yaw=s * math.pi / 2)
                for yy in (.35, .68):
                    k.beam((-hw - .5, y + yy, hd + .5), (hw + .5, y + yy, hd + .5), .07, .07, RED)
                for x in np.linspace(-hw - .5, hw + .5, 8):
                    k.box((x, y + .35, hd + .5), (.08, .75, .08), RED)
                k.pop()
            k.box((0, y, 0), (w * 2 + 1.1, .14, d * 2 + 1.1), TIMBER)
            skirt(k, (w * .72, d * .5), (w + 1.4, d + 1.4), y + h - .1, 1.0, .5, thick=.2, under=LIME * .8, n=14, ridge=.14)
            gable(k, w * .72, d * .5, y + h + .75, 1.75, .5, lift=.24, ridge=.2)
            for e in (-1, 1):  # shachi on the ridge
                k.tube([(e * (w * .72 + .3), y + h + 2.6, 0), (e * (w * .72 + .34), y + h + 3.0, 0), (e * (w * .72 + .12), y + h + 3.35, 0), (e * (w * .72 + .3), y + h + 3.75, 0)], [.2, .17, .1, .02], 7, GOLD, METAL)


def farmhouse(k):
    """Gassho-zukuri: a steep thatched roof like two hands at prayer."""
    w, d, h = 4.6, 3.3, 2.5
    k.box((0, .14, 0), (w * 2 + .7, .28, d * 2 + .7), ROCK * .8, STONE)
    k.box((0, .28 + h / 2, 0), (w * 2, h, d * 2), LIME * .82, PLASTER, seg=1)
    for side in range(4):
        hw, hd = (w, d) if side % 2 == 0 else (d, w)
        k.push(yaw=side * math.pi / 2)
        m = 5 if side % 2 == 0 else 4
        for x in np.linspace(-hw, hw, m + 1):
            k.box((x, .28 + h / 2, hd + .02), (.17, h, .14), TIMBER)
        for yy in (.4, .28 + h * .5, .28 + h - .1):
            k.beam((-hw, yy, hd + .02), (hw, yy, hd + .02), .1, .13, TIMBER)
        for j in range(m):
            if (j + side) % 3 == 2:
                continue
            k.next()
            x = (j + .5) / m * 2 * hw - hw
            g = hw / m * .74
            k.quad((x - g, .28 + h * .54, hd + .04), (x + g, .28 + h * .54, hd + .04), (x + g, .28 + h * .92, hd + .04), (x - g, .28 + h * .92, hd + .04), FLAME, GLOW)
            for q in np.linspace(-g, g, 5):
                k.box((x + q, .28 + h * .73, hd + .06), (.04, h * .38, .04), INK * 1.5)
            k.box((x, .28 + h * .73, hd + .06), (g * 2, .04, .04), INK * 1.5)
        k.pop()
    roof = 5.9
    gable(k, w - .1, d, .28 + h - .35, roof, .85, STRAW, THATCH, .5, LIME * .7, curve=1.06, ridge=.34, lift=0, n=9)
    for e in (-1, 1):
        for y, q in ((3.6, .9), (5.3, .55)):
            k.next()
            k.quad(*[(e * (w - .06), y + dy, z * q * e * -1) for dy, z in ((0, -1), (0, 1), (.75, 1), (.75, -1))], FLAME, GLOW)
            for z in np.linspace(-q, q, 5):
                k.box((e * (w - .04), y + .37, z), (.05, .75, .045), INK * 1.5)
    top = .28 + h - .35 + roof
    for x in np.linspace(-w * .95, w * .95, 8):
        for s in (-1, 1):
            k.beam((x, top + .42, -s * .1), (x, top - .3, s * .72), .09, .09, TIMBER)


def hall(k):
    """A small sutra library."""
    k.box((0, .35, 0), (8, .7, 6.6), ROCK, STONE, seg=1)
    for i in range(3):
        k.box((0, .12 + i * .2, 3.75 - i * .32), (2.6, .24, .5), ROCK * .95, STONE)
    w, d, h = 3, 2.3, 2.8
    k.box((0, .78, 0), (w * 2 + 1.7, .16, d * 2 + 1.7), TIMBER * 1.2)
    k.box((0, .8 + h / 2, 0), (w * 2 - .2, h, d * 2 - .2), LIME, PLASTER, seg=1)
    for side in range(4):
        hw, hd = (w, d) if side % 2 == 0 else (d, w)
        k.push(yaw=side * math.pi / 2)
        for x in np.linspace(-hw, hw, 4):
            k.tube([(x, .8, hd), (x, .8 + h, hd)], [.14, .13], 9, RED)
        for yy in (.95, .8 + h * .8):
            k.beam((-hw, yy, hd), (hw, yy, hd), .13, .16, RED)
        for j in range(3):
            x = (j - 1) * hw * 2 / 3
            k.quad((x - hw / 3 + .2, 1.1, hd - .06), (x + hw / 3 - .2, 1.1, hd - .06), (x + hw / 3 - .2, .8 + h * .74, hd - .06), (x - hw / 3 + .2, .8 + h * .74, hd - .06), FLAME * .8, GLOW)
            for q in np.linspace(-1, 1, 7):
                k.box((x + q * (hw / 3 - .2), 1.1 + h * .3, hd - .03), (.04, h * .62, .04), INK)
            for q in np.linspace(0, 1, 5):
                k.box((x, 1.12 + q * h * .6, hd - .03), (hw * .56, .035, .04), INK)
        for x in np.linspace(-hw, hw, 5):
            for r in (.25, .55):
                k.box((x, .8 + h * .9 + r * .4, hd + r * .5), (.15, .12, r + .1), TIMBER * 1.3)
        k.pop()
    skirt(k, (1.9, .9), (w + 1.75, d + 1.75), .8 + h + .15, 1.35, .55, n=14)
    gable(k, 1.9, .9, .8 + h + 1.4, 1.3, .55, lift=.2, ridge=.15)


def watchtower(k):
    h = 7.4
    legs = [(x, z) for x in (-1, 1) for z in (-1, 1)]
    q = lambda y: 1.75 - .62 * y / h
    for x, z in legs:
        k.tube([(x * q(-.4), -.4, z * q(-.4)), (x * q(h), h, z * q(h))], [.15, .12], 8, TIMBER)
    for lo, hi in ((.3, 2.5), (2.5, 4.7), (4.7, 6.9)):
        for side in range(4):
            k.push(yaw=side * math.pi / 2)
            k.beam((-q(hi), hi, q(hi)), (q(hi), hi, q(hi)), .11, .13, TIMBER * 1.2)
            k.beam((-q(lo), lo, q(lo)), (q(hi), hi, q(hi)), .07, .09, TIMBER)
            k.beam((q(lo), lo, q(lo)), (-q(hi), hi, q(hi)), .07, .09, TIMBER)
            k.pop()
    k.box((0, h, 0), (3.5, .16, 3.5), TIMBER * 1.3)
    for side in range(4):
        k.push(yaw=side * math.pi / 2)
        for yy in (.4, .8):
            k.beam((-1.68, h + yy, 1.68), (1.68, h + yy, 1.68), .07, .08, TIMBER * 1.2)
        for x in np.linspace(-1.68, 1.68, 5):
            k.box((x, h + .42, 1.68), (.08, .85, .08), TIMBER)
        k.pop()
    for s in (-.28, .28):
        k.beam((s, 0, 2.45), (s, h + .5, 1.55), .07, .07, TIMBER * 1.3)
    for i in range(17):
        t = (i + .5) / 17
        k.beam((-.28, t * h, 2.45 - .9 * t), (.28, t * h, 2.45 - .9 * t), .05, .05, TIMBER * 1.3)
    brazier(k, (0, h + .08, 0), 1.25)


def brazier(k, at=(0, 0, 0), s=1.):
    k.push(at, scale=s)
    for i in range(3):
        a = i / 3 * math.tau + .3
        k.beam((math.cos(a) * .52, 0, math.sin(a) * .52), (math.cos(a) * .16, 1.1, math.sin(a) * .16), .055, .055, IRON, METAL)
    for i in range(10):
        a = i / 10 * math.tau
        k.beam((math.cos(a) * .17, .82, math.sin(a) * .17), (math.cos(a) * .42, 1.42, math.sin(a) * .42), .032, .032, IRON, METAL)
    for y, r in ((.83, .18), (1.12, .3), (1.41, .43)):
        k.tube([(math.cos(a) * r, y, math.sin(a) * r) for a in np.linspace(0, math.tau, 15)], [.024] * 15, 5, IRON, METAL, False)
    rng = random.Random(3)
    for i in range(7):
        a = rng.uniform(0, math.tau)
        k.tube([(math.cos(a) * .22, .9, math.sin(a) * .22), (-math.cos(a) * .2, 1.38 + rng.uniform(-.1, .1), -math.sin(a) * .2)], [.055, .045], 6, FLAME * (.5 if i % 2 else 1), GLOW)
    k.pop()


def boat(k):
    n, half = 14, 3.1

    def hull(t, s, y):
        x = (t * 2 - 1) * half
        belly = max(0, 1 - abs(t * 2 - 1) ** 2.7)
        rise = .55 * abs(t * 2 - 1) ** 3
        return x, y * .55 + rise * (.45 + .55 * y) - .12, s * (.1 + .62 * belly) * (.62 + .38 * y)
    for s in (-1, 1):
        for a, b, inside in ((0, 1, False), (1, 0, True)):
            pts, uv, faces = [], [], []
            for j in range(3):
                for i in range(n + 1):
                    y = j / 2
                    x, yy, z = hull(i / n, s, y)
                    pts.append((x, yy, z * (.94 if inside else 1)))
                    uv.append((i / n * half * 2, y * .6))
            for j in range(2):
                for i in range(n):
                    q = j * (n + 1) + i
                    f = (q, q + 1, q + n + 2, q + n + 1)
                    faces.append(f if (s > 0) != inside else f[::-1])
            k.add(pts, faces, TIMBER * (1.1 if inside else .75), WOOD, uv)
        path = [np.array(hull(i / n, s, 1)) + (0, .02, 0) for i in range(n + 1)]
        k.tube(path, [.045] * (n + 1), 5, TIMBER * 1.5)
    pts = [hull(i / n, s, .12) for i in range(n + 1) for s in (-1, 1)]
    k.add(pts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], TIMBER * 1.2, WOOD, [(p[0], p[2]) for p in pts])
    for t in (.28, .5, .7):
        a, b = hull(t, -1, .8), hull(t, 1, .8)
        k.beam(a, b, .26, .05, PALE)
    k.tube([(2.5, .6, 0), (3.2, 1.55, 0), (3.75, 1.75, 0)], [.045, .04, .03], 6, TIMBER)
    k.push((3.75, .35, 0))
    for i in range(8):
        a = i / 8 * math.tau
        k.beam((math.cos(a) * .1, .52, math.sin(a) * .1), (math.cos(a) * .27, .95, math.sin(a) * .27), .025, .025, IRON, METAL)
    for i in range(5):
        a = i * 1.3
        k.tube([(math.cos(a) * .12, .58, math.sin(a) * .12), (-math.cos(a) * .12, .92, -math.sin(a) * .12)], [.05, .04], 5, FLAME, GLOW)
    k.tube([(0, .95, 0), (0, 1.4, 0)], [.012, .012], 4, IRON, METAL)
    k.pop()
    figure(k, (-1.7, .1, 0), math.pi / 2, .95)
    k.tube([(-1.45, 1.25, .16), (-2.4, .35, .75), (-3.3, -.55, 1.2)], [.028, .028, .03], 5, PALE)


def figure(k, at, yaw, s=1., cloak=hexa("#2b3038")):
    """A small standing traveller in a sedge hat."""
    k.push(at, yaw, s)
    k.lathe([(.0, 0), (.27, 0), (.25, .3), (.2, .75), (.22, 1.1), (.2, 1.3), (.08, 1.42)], 10, cloak, PLAIN)
    k.lathe([(.0, 1.38), (.09, 1.42), (.11, 1.52), (.09, 1.62), (0, 1.66)], 8, hexa("#b98a66"), PLAIN)
    k.lathe([(.4, 1.53), (.39, 1.55), (.16, 1.7), (0, 1.79)], 14, STRAW * 1.2, THATCH)
    k.lathe([(0, 1.6), (.39, 1.535)], 14, STRAW * .5, THATCH)
    k.pop()


def eagle(k):
    """Soaring golden eagle. x is the span, z points to the beak. The site bends the wings from x alone."""
    rng = random.Random(8)
    dark, brown, tan, gold, pale = map(hexa, ("#2a1a12", "#5a3a22", "#8d5f33", "#c98f3f", "#d9c3a0"))

    def feather(root, tip, width, color, end, lift=0., cup=.16, round_=.8, sub=6, bar=0.):
        root, tip = np.asarray(root, float), np.asarray(tip, float)
        d = tip - root
        l = np.linalg.norm(d)
        d /= l
        side = np.cross((0, 1, 0), d)
        side /= np.linalg.norm(side)
        up = np.cross(d, side)
        pts, cols, faces = [], [], []
        for i in range(sub + 1):
            t = i / sub
            w = width * (.42 + .58 * min(1, t * 2.6)) * (1 - max(0, (t - round_) / (1 - round_)) ** 2 * .96) * .5
            c = root + d * l * t + up * lift * l * math.sin(t * math.pi * .8)
            tone = np.asarray(color) * (1 - t ** 1.4) + np.asarray(end) * t ** 1.4
            if bar and int(t * sub + .5) % 2:
                tone = tone * (1 - bar)
            for q in (-1, 0, 1):
                pts.append(c + side * w * q - up * abs(q) * w * cup)
                cols.append(tone * (1.12 if q == 0 else .82 if q < 0 else 1.))
            if i:
                b = (i - 1) * 3
                faces += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4)]
        k.add(pts, faces, np.array(cols), PLAIN, [(p[0], p[2]) for p in pts], True)

    # Body: rings from tail root to beak.
    rings = [(-.36, .0, .02), (-.3, .055, .03), (-.18, .095, .02), (-.02, .125, 0), (.13, .118, .005), (.24, .085, .03), (.31, .066, .055), (.37, .068, .07), (.43, .056, .07), (.475, .03, .06), (.5, .0, .05)]
    pts, cols, faces, sides = [], [], [], 14
    for i, (z, r, y) in enumerate(rings):
        for j in range(sides):
            a = j / sides * math.tau
            pts.append((math.cos(a) * r * 1.06, y + math.sin(a) * r * .86, z))
            back = max(0, math.sin(a))
            c = brown * (.72 + .4 * back)
            if z > .2:
                c = c * (1 - min(1, (z - .2) / .1)) + gold * (.7 + .35 * back) * min(1, (z - .2) / .1)
            cols.append(c)
        if i:
            for j in range(sides):
                b = (i - 1) * sides
                faces.append((b + j, b + (j + 1) % sides, b + sides + (j + 1) % sides, b + sides + j))
    k.add(pts, faces, np.array(cols), PLAIN, [(p[0], p[2]) for p in pts], True)
    # Beak, hooked.
    k.tube([(0, .052, .47), (0, .05, .52), (0, .032, .55), (0, .006, .556)], [.03, .024, .014, .002], 7, hexa("#d8a53a"), PLAIN)
    k.tube([(0, .043, .53), (0, .03, .552), (0, .004, .558)], [.017, .013, .002], 7, hexa("#26221f"), PLAIN)
    for s in (-1, 1):
        k.box((s * .05, .092, .418), (.014, .016, .018), hexa("#120c08"), PLAIN)
    # Back and nape: small feathers, front rows on top.
    for row in range(9):
        z = -.26 + row * .072
        r = np.interp(z, [q[0] for q in rings], [q[1] for q in rings])
        y = np.interp(z, [q[0] for q in rings], [q[2] for q in rings])
        n = 5 + int(r * 38)
        for j in range(n):
            a = math.pi * (.06 + .88 * (j + .5 * (row % 2)) / max(1, n - .5))
            p = np.array([math.cos(a) * r * 1.08, y + math.sin(a) * r * .9 + .004 + row * .0012, z])
            tone = (brown if z < .17 else gold) * rng.uniform(.8, 1.15)
            feather(p, p + np.array([math.cos(a) * .012, -.006, -.105]), .058, tone * .8, (tan if z < .17 else pale) * rng.uniform(.8, 1.05), sub=3, round_=.45)
    # Tail fan.
    for i in range(12):
        q = (i - 5.5) / 5.5
        a = q * .5
        root = (q * .05, .012 - abs(q) * .006 + .0016 * (6 - abs(i - 5.5)), -.3)
        l = .4 - .05 * q * q
        feather(root, (root[0] + math.sin(a) * l, .0 - abs(q) * .02, root[2] - math.cos(a) * l), .085, pale * .62, dark, sub=8, round_=.84, bar=.3)

    # Wings. The leading edge runs shoulder, elbow, wrist, hand.
    lead = [(.07, .055, .17), (.3, .085, .2), (.52, .1, .285), (.68, .1, .3), (.8, .098, .275), (.88, .095, .23)]
    lx = [p[0] for p in lead]
    edge = lambda x: np.array([x, np.interp(x, lx, [p[1] for p in lead]), np.interp(x, lx, [p[2] for p in lead])])
    for s in (-1, 1):
        m = lambda p: np.array([s * p[0], p[1], p[2]])
        bone = [m(edge(x)) for x in np.linspace(.05, .88, 12)]
        k.tube(bone, list(np.linspace(.05, .014, 12)), 8, brown * .9, PLAIN)
        # Primaries: ten long fingers, the outer ones notched and spread.
        for i in range(10):
            t = i / 9
            x = .6 + .275 * t
            root = edge(x) + (0, -.012 - .0025 * i, -.035)
            a = 1.42 * t ** 1.15 + .06
            l = .5 + .13 * math.sin(math.pi * min(1, .35 + .62 * t)) - .1 * t ** 5
            tip = root + np.array([math.sin(a) * l, .012 + .07 * t ** 2, -math.cos(a) * l])
            feather(m(root), m(tip), .105 - .038 * t, brown * .72, dark * .62, lift=.03, sub=8, round_=.86 - .1 * t, cup=.12, bar=.16)
        # Secondaries.
        for i in range(15):
            t = i / 14
            root = edge(.1 + .5 * t) + (0, -.014, -.05)
            feather(m(root), m(root + np.array([.02 + .05 * t, -.014, -.345 - .05 * math.sin(t * math.pi) - .02 * t])), .078, brown * .8, dark * .8, lift=.03, sub=6, round_=.84, bar=.2)
        # Coverts: three overlapping rows, each shorter and lighter than the one below.
        for row, (n, l, back, y, c0, c1) in enumerate(((22, .2, -.03, .0, brown * .92, tan * .92), (24, .135, -.012, .009, brown * 1.1, tan * 1.12), (26, .085, .012, .017, tan * .8, gold * .82))):
            for i in range(n):
                t = i / (n - 1)
                x = .08 + .77 * t
                a = max(0, t - .66) * 2.5
                root = edge(x) + (0, y, back)
                q = l * (1 - .28 * t)
                j = rng.uniform(.86, 1.12)
                feather(m(root), m(root + np.array([math.sin(a) * q + .012, -.012, -math.cos(a) * q])), .066 - .006 * row, np.asarray(c0) * j, np.asarray(c1) * j, sub=4, round_=.6)
        # Alula and the lit front edge.
        for i in range(3):
            root = edge(.62 + i * .03) + (0, .02, .005)
            feather(m(root), m(root + np.array([.12 + .03 * i, .0, -.045])), .04, brown, dark, sub=4)


def swallow(k):
    """Barn swallow, built on the eagle's hinges so the same rig flies it."""
    blue, sheen, rust, cream = map(hexa, ("#1b2744", "#33507f", "#a8492a", "#e8d9c0"))

    def blade(points, widths, color, end, y=0.):
        n, pts, cols, faces = len(points), [], [], []
        for i, ((x, z), w) in enumerate(zip(points, widths)):
            a, b = points[max(0, i - 1)], points[min(n - 1, i + 1)]
            d = np.array([b[0] - a[0], b[1] - a[1]])
            d /= np.linalg.norm(d)
            t = i / (n - 1)
            for q in (-1, 0, 1):
                pts.append((x - d[1] * w * q, y + .012 * (1 - abs(q)), z + d[0] * w * q))
                cols.append((np.asarray(color) * (1 - t) + np.asarray(end) * t) * (1.15 if q == 0 else .9))
            if i:
                c = (i - 1) * 3
                faces += [(c, c + 1, c + 4, c + 3), (c + 1, c + 2, c + 5, c + 4)]
        k.add(pts, faces, np.array(cols), PLAIN, [(p[0], p[2]) for p in pts], True)
    rings = [(-.4, .0, .01), (-.32, .05, .015), (-.18, .1, .01), (0, .135, 0), (.15, .13, .005), (.27, .105, .025), (.36, .095, .035), (.43, .06, .035), (.49, .014, .025), (.52, .0, .02)]
    pts, cols, faces, sides = [], [], [], 14
    for i, (z, r, y) in enumerate(rings):
        for j in range(sides):
            a = j / sides * math.tau
            up = math.sin(a)
            pts.append((math.cos(a) * r, y + up * r * .82, z))
            c = blue * (.8 + .5 * max(0, up)) if up > -.12 else cream
            if z > .3 and up < .35:
                c = rust
            cols.append(c)
        if i:
            for j in range(sides):
                b = (i - 1) * sides
                faces.append((b + j, b + (j + 1) % sides, b + sides + (j + 1) % sides, b + sides + j))
    k.add(pts, faces, np.array(cols), PLAIN, [(p[0], p[2]) for p in pts], True)
    for s in (-1, 1):
        # Long scythe wings: a few overlapping blades swept back to a point.
        for i in range(9):
            t = i / 8
            x0, z0 = .07 + .7 * t, .14 + .1 * math.sin(t * 2.6)
            l, a = .3 + .52 * t ** 1.5, .25 + 1.12 * t
            path = [(s * (x0 + math.sin(a) * l * q), z0 - .02 - math.cos(a) * l * q - .06 * q * q) for q in np.linspace(0, 1, 7)]
            blade(path, [(.1 - .03 * t) * (1 - q ** 3 * .9) for q in np.linspace(0, 1, 7)], sheen * .8, blue * .55, .03 - .003 * i)
        blade([(s * x, z) for x, z in ((.05, .15), (.3, .2), (.55, .24), (.8, .2), (1.0, .08))], [.075, .068, .056, .042, .014], sheen, blue, .045)
        # Streamers.
        blade([(s * .03, -.28), (s * .07, -.5), (s * .12, -.75), (s * .17, -1.02)], [.045, .04, .018, .004], blue, blue * .6, .01)
    for q in (-.5, .5):
        blade([(q * .05, -.28), (q * .12, -.46), (q * .18, -.58)], [.045, .04, .012], blue, blue * .7, .015)


def koi(k):
    """Kohaku: white with red patches. Nose at +z, tail bends in the shader."""
    white, red = hexa("#f3ece0"), hexa("#d8351b")
    rings = [(-.62, .02, .05), (-.5, .035, .062), (-.34, .07, .085), (-.14, .115, .12), (.08, .145, .14), (.28, .15, .135), (.46, .125, .11), (.6, .085, .08), (.69, .04, .045), (.71, .0, .0)]
    zs = np.linspace(-.62, .71, 34)
    w, h = (np.interp(zs, [r[0] for r in rings], [r[i] for r in rings]) for i in (1, 2))
    rng = random.Random(4)
    spots = [(.5, .13, .0), (.22, .19, .03), (-.08, .12, -.04), (-.34, .13, .02), (.02, .1, .1)]
    pts, cols, faces, sides = [], [], [], 18
    for i, z in enumerate(zs):
        for j in range(sides):
            a = j / sides * math.tau
            x, y = math.cos(a) * w[i], math.sin(a) * h[i]
            pts.append((x, y, z))
            c = white * (.86 + .18 * max(0, math.sin(a)))
            for cz, r, cx in spots:
                d = math.hypot((z - cz) * .82, (x - cx) * 1.1) + .02 * math.sin(z * 40 + x * 30)
                if y > -.03 and d < r:
                    c = red * (.85 + .25 * max(0, math.sin(a)))
            scale = .93 + .07 * math.sin(z * 95) * math.sin(a * 16)
            cols.append(c * scale)
        if i:
            for j in range(sides):
                b = (i - 1) * sides
                faces.append((b + j, b + (j + 1) % sides, b + sides + (j + 1) % sides, b + sides + j))
    k.add(pts, faces, np.array(cols), PLAIN, [(p[0], p[2]) for p in pts], True)

    def fin(root, ribs, color=white):
        """ribs: tips fanning out from a root edge."""
        n = len(ribs)
        pts, cols, faces = [], [], []
        for i, tip in enumerate(ribs):
            r = np.asarray(root[0], float) * (1 - i / (n - 1)) + np.asarray(root[1], float) * i / (n - 1)
            for q in (0, .5, 1):
                pts.append(r * (1 - q) + np.asarray(tip, float) * q)
                cols.append(color * (1.0 - .12 * q) * (1 if i % 2 else .9))
            if i:
                b = (i - 1) * 3
                faces += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4)]
        k.add(pts, faces, np.array(cols), PLAIN, [(p[0], p[2]) for p in pts], True)
    fin(((0, .05, -.6), (0, -.05, -.6)), [(0, .24, -.98), (0, .16, -1.02), (0, .05, -.9), (0, -.04, -.9), (0, -.15, -1.0), (0, -.2, -.94)])
    fin(((0, .13, .2), (0, .1, -.22)), [(0, .25, .1), (0, .26, .0), (0, .23, -.12), (0, .18, -.24), (0, .12, -.34)], white * .96)
    for s in (-1, 1):
        fin(((s * .12, -.06, .36), (s * .12, -.07, .26)), [(s * .36, -.07, .3), (s * .4, -.075, .2), (s * .37, -.08, .11), (s * .28, -.08, .06), (s * .18, -.08, .12)])
        fin(((s * .08, -.1, .0), (s * .07, -.1, -.08)), [(s * .2, -.12, -.04), (s * .22, -.12, -.12), (s * .15, -.12, -.17)])
        k.box((s * .1, .045, .56), (.02, .03, .03), hexa("#14110f"), PLAIN)


def scaffold(k):
    """Bamboo poles and boards lashed round a square tower, three lifts high."""
    rng = random.Random(9)
    pole, r, half = hexa("#a48a4c"), .055, 5.6
    for side in range(4):
        k.push(yaw=side * math.pi / 2)
        for i in range(5):
            x = -half + i * half / 2
            top = rng.uniform(9.4, 11.6)
            for d in (0, 1.15):
                k.tube([(x + rng.uniform(-.05, .05), -.2, half + d), (x + rng.uniform(-.12, .12), top - d * .8, half + d + rng.uniform(-.08, .08))], [r * 1.1, r * .75], 6, pole * rng.uniform(.75, 1.1))
        for lift in range(1, 5):
            y = lift * 2.35
            for d in (0, 1.15):
                k.beam((-half - .5, y, half + d + .07), (half + .5, y + rng.uniform(-.06, .06), half + d + .07), r * 1.6, r * 1.6, pole * rng.uniform(.75, 1.05))
            for i in range(4):
                if rng.random() < .8:
                    k.box((-half + (i + .5) * half / 2, y + .09, half + .58), (half / 2 * .96, .05, .95), PALE * rng.uniform(.5, .8), WOOD, yaw=rng.uniform(-.02, .02))
        for i in (0, 2):
            k.beam((-half + i * half / 2, .1, half + 1.25), (-half + (i + 1.6) * half / 2, 4.7, half + 1.25), r * 1.5, r * 1.5, pole * .85)
        k.pop()


def cyclist(k):
    """A rider in a sedge hat and straw raincoat, facing +z. The site hangs a lantern on the handlebars."""
    steel, tyre, skin, navy = hexa("#7a1f16"), hexa("#17181a"), hexa("#b08260"), hexa("#262c38")
    for z in (-.54, .54):
        k.tube([(0, .35 + math.sin(a) * .34, z + math.cos(a) * .34) for a in np.linspace(0, math.tau, 25)], [.021] * 25, 6, tyre, PLAIN, False)
        for a in np.linspace(0, math.pi, 7)[:-1]:
            k.beam((0, .35 + math.sin(a) * .33, z + math.cos(a) * .33), (0, .35 - math.sin(a) * .33, z - math.cos(a) * .33), .006, .006, ROCK, METAL)
        k.tube([(-.05, .35, z), (.05, .35, z)], [.03, .03], 8, IRON, METAL)
    crank, seat, head = (0, .31, -.04), (0, .9, -.24), (0, .9, .38)
    for a, b, r in ((crank, seat, .018), (seat, head, .017), (crank, head, .02), ((0, .35, -.54), crank, .012), ((0, .35, -.54), (0, .84, -.23), .011), (head, (0, .35, .54), .016), ((0, .84, .37), (0, 1.02, .35), .015)):
        k.tube([a, b], [r, r], 7, steel, METAL)
    k.tube([(-.27, 1.0, .22), (-.2, 1.03, .34), (0, 1.02, .37), (.2, 1.03, .34), (.27, 1.0, .22)], [.014] * 5, 7, IRON, METAL)
    k.box((0, .95, -.25), (.13, .05, .25), tyre, PLAIN)
    for s, (py, pz) in ((-1, (.16, .02)), (1, (.45, -.1))):
        k.tube([(s * .1, .98, -.2), (s * .13, .8 + (py - .3) * .5, .16), (s * .11, py + .08, pz)], [.085, .065, .042], 9, navy, PLAIN)
        k.box((s * .11, py + .02, pz + .05), (.075, .05, .22), tyre, PLAIN)
        k.tube([(s * .17, 1.42, .02), (s * .24, 1.2, .12), (s * .2, 1.05, .32)], [.055, .045, .035], 8, navy, PLAIN)
    k.push((0, .95, -.22), 0, 1, ((1, 0, 0), .46))
    k.lathe([(.3, -.16), (.25, .02), (.21, .22), (.2, .42), (.13, .56), (.05, .6)], 18, STRAW * .85, THATCH)
    k.lathe([(.27, .3), (.225, .44), (.13, .57)], 18, STRAW * 1.1, THATCH)
    k.pop()
    k.push((0, 1.5, .1), 0, 1, ((1, 0, 0), .16))
    k.lathe([(0, 0), (.07, .02), (.092, .1), (.085, .18), (0, .24)], 12, skin, PLAIN)
    k.lathe([(.38, .105), (.37, .125), (.2, .23), (.05, .31), (0, .32)], 22, STRAW * 1.15, THATCH)
    k.lathe([(0, .2), (.1, .185), (.37, .11)], 22, STRAW * .45, THATCH)
    k.pop()


def fallen(k):
    """A cedar down across a road: roots in the air on the left, broken limbs along the trunk."""
    rng = random.Random(6)
    bark, wood = hexa("#4a372c"), hexa("#a07c55")
    spine = [(-5.6, .98, .1), (-3.8, .84, .02), (-1.6, .72, -.05), (.8, .64, .04), (3.4, .6, .16), (6.2, .66, .2), (8.4, .78, .12)]
    fine = [np.array([np.interp(t, np.linspace(0, 1, 7), [p[i] for p in spine]) for i in range(3)]) + (0, .03 * math.sin(t * 19), .03 * math.cos(t * 15)) for t in np.linspace(0, 1, 26)]
    k.tube(fine, [(.66 - .4 * t) * (1 + .05 * math.sin(t * 47)) * (1 + .55 * max(0, .1 - t) * 8) for t in np.linspace(0, 1, 26)], 16, bark)
    for i in range(24):  # roots
        a, l = i / 24 * math.tau + rng.uniform(-.1, .1), rng.uniform(1.0, 2.1)
        c, s = math.cos(a), math.sin(a)
        if s < -.35:
            l *= .5
        root = np.array([-5.5, .98, .1])
        k.tube([root + (0, s * .3, c * .3), root + (-.35, s * l * .5, c * l * .5), root + (-.2 - rng.uniform(0, .5), s * l * .85 + .1, c * l * .85), root + (.1 - rng.uniform(0, .7), s * l, c * l * 1.05)], [.2, .13, .075, .015], 7, bark * rng.uniform(.7, 1.1))
    k.push((-5.72, .98, .1), 0, 1, ((0, 0, 1), math.pi / 2))
    k.lathe([(0, .16), (.55, .1), (1.0, .02), (1.12, -.1), (.4, -.2)], 15, hexa("#33271e"), STONE)
    k.pop()
    for i in range(15):  # snapped limbs
        t = rng.uniform(.22, .97)
        p = fine[int(t * 25)]
        a, l = rng.uniform(-.5, math.pi + .5), rng.uniform(.35, 1.5) * (1.1 - .5 * t)
        d = np.array([rng.uniform(.2, .8), math.sin(a), math.cos(a)])
        r = .1 * (1.2 - t)
        k.tube([p, p + d * l * .5 + (0, .05, 0), p + d * l], [r * 1.3, r, r * .55], 6, bark * rng.uniform(.8, 1.1))
    for i in range(9):  # moss and scraps of bark on the ground
        k.box((rng.uniform(-4, 6), .03, rng.uniform(-1.3, 1.3)), (rng.uniform(.2, .5), .03, rng.uniform(.06, .16)), bark * .8, WOOD, yaw=rng.uniform(0, 3))


def origami(k):
    """A folded paper crane. The site hinges the wings along the body, so they are separate pieces."""
    paper, back = hexa("#f6efe2"), hexa("#d23a22")

    def fold(points, color):
        for order, y in ((1, .004), (-1, -.004)):
            pts = [np.asarray(p, float) for p in points]
            k.add([p + (0, y, 0) for p in pts][::order], [tuple(range(len(pts)))], color, PLAIN, [(p[0], p[2]) for p in pts][::order])
    keel, ridge, front, rear = (0, -.2, .02), (0, .16, 0), (0, .02, .3), (0, .02, -.3)
    for s in (-1, 1):
        side = (s * .13, .02, 0)
        for a, b, c in ((front, keel, side), (keel, rear, side), (front, side, ridge), (side, rear, ridge)):
            fold([a, b, c][::s], paper * (.96 if a is front else .9))
        # Neck and tail: long thin darts.
        fold([(s * .045, .0, .2), (0, -.06, .26), (0, .6, .66)][::s], paper)
        fold([(s * .045, .0, -.2), (0, -.06, -.26), (0, .5, -.8)][::s], paper * .92)
        fold([(s * .03, .53, .62), (0, .6, .66), (0, .47, .84)][::s], back)
    for s in (-1, 1):
        k.next()
        root = [(s * .02, .13, .2), (s * .02, .13, -.2)]
        fold([root[0], root[1], (s * .62, .14, -.17), (s * .6, .14, .13)][::s], paper)
        fold([(s * .6, .14, .13), (s * .62, .14, -.17), (s * 1.12, .12, -.1)][::s], paper * .97)


def timber(k):
    """A stack of squared beams waiting for the builders."""
    rng = random.Random(2)
    for row in range(3):
        for i in range(6 - row):
            k.box(((i - (5 - row) / 2) * .36, .2 + row * .36, rng.uniform(-.2, .2)), (.32, .32, rng.uniform(4.2, 5.2)), PALE * rng.uniform(.6, .95), WOOD)
    for z in (-1.4, 1.4):
        k.box((0, .02, z), (2.6, .1, .18), TIMBER)


def rock(k, seed, squash=.7, detail=4):
    rng = np.random.default_rng(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1)
    o = bpy.context.object
    v = np.array([q.co[:] for q in o.data.vertices])
    f = [tuple(p.vertices) for p in o.data.polygons]
    bpy.data.objects.remove(o)
    v = v[:, [0, 2, 1]]
    f = [q[::-1] for q in f]
    for _ in range(15):  # shear planes give it faces, like split granite
        n = rng.normal(size=3)
        n[1] *= .75
        n /= np.linalg.norm(n)
        cut = rng.uniform(.56, .86)
        over = np.maximum(0, v @ n - cut)
        v -= np.outer(over * .93, n)
    for scale, amp in ((2.1, .07), (4.7, .035), (10, .014)):
        w = rng.normal(size=(6, 3)) * scale
        ph = rng.uniform(0, 6, 6)
        v *= 1 + amp * np.sin(v @ w.T + ph).mean(1, keepdims=True) * 2.4
    v *= (1.15 + .5 * rng.random(), squash, .8 + .3 * rng.random())
    v[:, 1] -= v[:, 1].min() * .55
    tone = ROCK * .62
    up = np.clip(v[:, 1:2] / v[:, 1].max(), 0, 1)
    k.add(v, f, tone * (.75 + .35 * up), STONE, v[:, [0, 2]] + v[:, 1:2] * .5, True)


def chess(k, name):
    stone = hexa("#a9a498")
    base = [(0, 0), (.62, 0), (.64, .09), (.6, .17), (.5, .21), (.52, .29), (.44, .36)]
    if name == "pawn":
        k.lathe(base + [(.27, .55), (.2, .95), (.33, 1.03), (.33, 1.09), (.2, 1.13), (.26, 1.24), (.3, 1.4), (.26, 1.56), (.13, 1.67), (0, 1.7)], 20, stone)
    if name == "rook":
        k.lathe(base + [(.36, .55), (.31, 1.3), (.42, 1.42), (.46, 1.5), (.46, 1.74), (.36, 1.74), (.34, 1.62), (0, 1.62)], 20, stone)
        for i in range(6):
            a = i / 6 * math.tau
            k.box((math.cos(a) * .405, 1.82, math.sin(a) * .405), (.13, .2, .25), stone, STONE, yaw=-a)
    if name == "bishop":
        k.lathe(base + [(.3, .6), (.2, 1.25), (.36, 1.35), (.36, 1.41), (.21, 1.46), (.3, 1.68), (.29, 1.85), (.16, 2.08), (.06, 2.16), (.09, 2.22), (.06, 2.3), (0, 2.32)], 20, stone)
        k.box((.13, 1.94, 0), (.05, .34, .6), INK * 2, STONE, tilt=((0, 0, 1), -.6))
    if name == "queen":
        k.lathe(base + [(.33, .65), (.21, 1.55), (.38, 1.66), (.38, 1.73), (.22, 1.78), (.28, 2.02), (.4, 2.24), (.34, 2.25), (.2, 2.15), (0, 2.17)], 22, stone)
        for i in range(9):
            a = i / 9 * math.tau
            k.box((math.cos(a) * .36, 2.29, math.sin(a) * .36), (.09, .14, .09), stone, STONE, yaw=-a)
        k.lathe([(.16, 2.14), (.15, 2.26), (.09, 2.36), (0, 2.4)], 12, stone)
    if name == "king":
        k.lathe(base + [(.34, .7), (.23, 1.7), (.4, 1.82), (.4, 1.9), (.25, 1.95), (.31, 2.25), (.37, 2.46), (.28, 2.52), (.1, 2.62), (0, 2.63)], 22, stone)
        k.box((0, 2.84, 0), (.1, .5, .09), stone, STONE)
        k.box((0, 2.9, 0), (.32, .1, .085), stone, STONE)
    if name == "knight":
        k.lathe(base + [(.42, .5), (.4, .62), (.3, .66), (0, .66)], 20, stone)
        # Head and neck: rings swept along the arch of the neck, then the muzzle.
        spine = [(-.1, .55), (-.2, .85), (-.2, 1.2), (-.08, 1.55), (.1, 1.78), (.3, 1.74), (.48, 1.55), (.62, 1.34), (.68, 1.26)]
        size = [(.36, .27), (.34, .24), (.31, .2), (.29, .18), (.27, .18), (.24, .165), (.19, .135), (.155, .12), (.05, .06)]
        pts, faces, sides = [], [], 12
        for i, ((x, y), (a, b)) in enumerate(zip(spine, size)):
            p, q = spine[max(0, i - 1)], spine[min(len(spine) - 1, i + 1)]
            d = np.array([q[0] - p[0], q[1] - p[1]])
            d /= np.linalg.norm(d)
            for j in range(sides):
                t = j / sides * math.tau
                pts.append((x - d[1] * math.cos(t) * a, y + d[0] * math.cos(t) * a, math.sin(t) * b))
            if i:
                for j in range(sides):
                    u = (i - 1) * sides
                    faces.append((u + j, u + (j + 1) % sides, u + sides + (j + 1) % sides, u + sides + j))
        faces.append(tuple(len(pts) - sides + j for j in range(sides)))
        k.add(pts, faces, stone, STONE, [(p[0], p[1]) for p in pts], True)
        for s in (-1, 1):
            k.tube([(.02, 1.82, s * .09), (-.02, 2.02, s * .11), (.02, 2.12, s * .1)], [.075, .055, .005], 6, stone, STONE)
        for i in range(9):  # cropped mane
            t = i / 8
            a = np.array([-.42 + .12 * math.sin(t * 3), .8 + t * 1.12])
            x = -.5 + .06 * t - .12 * math.sin(t * math.pi) + .42 * t ** 2.4
            k.box((x + .08, a[1], 0), (.2, .17, .1), stone * .85, STONE, tilt=((0, 0, 1), .5 - t * .9))


def jizo(k):
    s = ROCK * .95
    k.lathe([(0, 0), (.62, 0), (.6, .16), (.46, .2), (.44, .3)], 16, s)
    k.lathe([(.4, .28), (.44, .5), (.42, .9), (.37, 1.25), (.27, 1.5), (.14, 1.58)], 16, s)
    k.lathe([(.12, 1.52), (.25, 1.64), (.31, 1.84), (.29, 2.05), (.18, 2.21), (0, 2.27)], 16, s)
    k.lathe([(.13, 1.54), (.29, 1.56), (.41, 1.3), (.435, 1.02), (.41, 1.0)], 16, RED, PLAIN)
    for q in (-1, 1):
        k.tube([(q * .36, 1.2, .12), (q * .32, .95, .36), (q * .06, 1.02, .46)], [.12, .11, .07], 7, s, STONE)


def bridge(k, length=7.5, rise=1.15, w=2.1, plain=False):
    n = 22
    y = lambda x: rise * (1 - (2 * x / length) ** 2) + .1
    xs = np.linspace(-length / 2, length / 2, n + 1)
    for a, b in zip(xs, xs[1:]):
        m = (a + b) / 2
        k.box((m, y(m), 0), ((b - a) * .93, .1, w), PALE * .8, WOOD, tilt=((0, 0, 1), math.atan2(y(b) - y(a), b - a)))
    for s in (-1, 1):
        for a, b in zip(xs, xs[1:]):
            k.beam((a, y(a) - .16, s * w * .43), (b, y(b) - .16, s * w * .43), .16, .24, RED)
            for o in (.42, .82):
                k.beam((a, y(a) + o, s * w * .48), (b, y(b) + o, s * w * .48), .08, .09, RED)
        for x in np.linspace(-length / 2 + .1, length / 2 - .1, 7):
            k.box((x, y(x) + .42, s * w * .48), (.13, 1.05, .13), RED)
            k.box((x, y(x) + 1.0, s * w * .48), (.17, .12, .17), GOLD * .6, METAL, taper=.5)
        for x in (-length * .22, length * .22):
            k.tube([(x, -1.6, s * w * .4), (x, y(x) - .1, s * w * .4)], [.12, .12], 8, RED * .7)


def wall(k):
    """Temple wall, six metres, with a little tiled roof."""
    k.box((0, .25, 0), (6.02, .5, .82), ROCK * .8, STONE, seg=.8)
    k.box((0, 1.2, 0), (6.0, 1.5, .55), hexa("#b98a56"), PLASTER, seg=.7, taper=.985)
    for y in (.72, 1.05, 1.38, 1.71):
        k.box((0, y, 0), (6.01, .045, .6), LIME, PLASTER)
    k.box((0, 1.98, 0), (6.0, .1, .95), TIMBER)
    for s in (-1, 1):
        k.quad(*[(x, yy, z) for x, yy, z in (((-3, 2.05, s * .72), (3, 2.05, s * .72), (3, 2.5, 0), (-3, 2.5, 0)) if s > 0 else ((3, 2.05, -.72), (-3, 2.05, -.72), (-3, 2.5, 0), (3, 2.5, 0)))], SLATE, TILE, 6, 2)
        k.beam((-3, 2.03, s * .72), (3, 2.03, s * .72), .07, .1, SLATE * .6, PLAIN)
    k.tube([(-3, 2.55, 0), (3, 2.55, 0)], [.13, .13], 7, SLATE * .8, PLAIN)


def rover(k):
    """The Freenove 4WD, drawn large. Wheels are pieces 1 to 4 so they can spin."""
    green, dark = hexa("#1c6b49"), hexa("#17181b")
    k.box((0, .34, 0), (1.5, .045, .74), dark, PLAIN)
    k.box((-.05, .56, 0), (1.25, .04, .66), green, PLAIN)
    for x in (-.55, .48):
        for z in (-.26, .26):
            k.tube([(x, .34, z), (x, .56, z)], [.03, .03], 6, GOLD, METAL)
    k.box((-.16, .67, 0), (.66, .05, .44), hexa("#0f5c3b"), PLAIN)
    for x, z, w, h, d, c in ((-.02, .05, .16, .05, .16, IRON), (-.3, -.1, .12, .04, .1, IRON), (-.44, .1, .14, .13, .15, ROCK), (-.44, -.1, .14, .13, .14, ROCK), (.08, -.16, .2, .05, .05, INK)):
        k.box((x, .72 + h / 2, z), (w, h, d), c, METAL)
    k.box((-.1, .44, 0), (.78, .15, .42), hexa("#2a4d8f"), PLAIN)
    k.tube([(.62, .56, 0), (.62, .86, 0)], [.05, .05], 8, dark, PLAIN)
    k.box((.68, .97, 0), (.08, .26, .56), hexa("#2464b8"), PLAIN)
    for z in (-.15, .15):
        k.push((.71, .97, z), 0, 1, ((0, 0, 1), -math.pi / 2))
        k.lathe([(0, 0), (.105, 0), (.105, .12), (.085, .13), (.08, .07), (0, .07)], 14, ROCK * 1.1, METAL)
        k.pop()
    k.box((.68, 1.2, 0), (.09, .15, .17), dark, PLAIN)
    k.push((.72, 1.2, 0), 0, 1, ((0, 0, 1), -math.pi / 2))
    k.lathe([(0, 0), (.05, 0), (.05, .06), (.03, .065), (0, .05)], 12, INK, METAL)
    k.pop()
    for z in (-.24, .24):
        k.box((.76, .43, z), (.05, .09, .13), FLAME, GLOW)
    k.tube([(-.3, .74, .12), (.1, .98, .22), (.5, .95, .12), (.64, 1.1, .03)], [.018] * 4, 5, hexa("#c23a2a"), PLAIN)
    k.tube([(-.35, .74, -.12), (0, .95, -.24), (.45, .88, -.16), (.64, .95, -.06)], [.016] * 4, 5, hexa("#e0b23c"), PLAIN)
    for i, (x, z) in enumerate(((.5, .5), (.5, -.5), (-.5, .5), (-.5, -.5))):
        k.next()
        k.push((x, .3, z), 0, 1, ((1, 0, 0), math.pi / 2))
        k.lathe([(0, -.1), (.2, -.1), (.22, -.12), (.29, -.12), (.3, -.08), (.3, .08), (.29, .12), (.22, .12), (.2, .1), (0, .1)], 20, dark, PLAIN)
        k.lathe([(0, -.112), (.19, -.112)][::-1], 10, GOLD, PLAIN)
        k.lathe([(0, .112), (.19, .112)], 10, GOLD, PLAIN)
        for j in range(18):
            a = j / 18 * math.tau
            k.box((math.cos(a) * .3, 0, math.sin(a) * .3), (.035, .22, .05), dark * 1.4, PLAIN, yaw=-a)
        for j in range(5):
            a = j / 5 * math.tau
            for s in (-1, 1):
                k.box((math.cos(a) * .1, s * .115, math.sin(a) * .1), (.17, .012, .035), dark, PLAIN, yaw=-a)
        k.pop()


def arrow(k):
    k.tube([(0, -.12, 0), (0, .86, 0)], [.011, .01], 5, PALE)
    for i in range(3):
        a = i / 3 * math.tau
        c, s = math.cos(a), math.sin(a)
        for q in (1, -1):
            pts = [(0, .6, 0), (c * .055, .64, s * .055), (c * .055, .84, s * .055), (0, .86, 0)]
            k.add(pts, [(0, 1, 2, 3)[::q]], LIME * .8, PLAIN)


MODELS = {
    "torii": torii, "gate": lambda k: torii(k, 15, 10.6, True), "lantern": stone_lantern, "pagoda": pagoda, "castle": castle,
    "farmhouse": farmhouse, "hall": hall, "watchtower": watchtower, "brazier": brazier, "boat": boat, "eagle": eagle, "swallow": swallow, "koi": koi, "scaffold": scaffold, "timber": timber, "fallen": fallen, "cyclist": cyclist, "origami": origami,
    "bridge": bridge, "wall": wall, "rover": rover, "arrow": arrow, "jizo": jizo,
    **{f"rock{i}": (lambda k, i=i: rock(k, 11 + i, (.62, .95, .5, 1.35, .8)[i])) for i in range(5)},
    **{n: (lambda k, n=n: chess(k, n)) for n in ("pawn", "rook", "knight", "bishop", "queen", "king")},
}


def bake(name, k, distance):
    """Ambient occlusion per vertex, with the ground in place."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 128
    scene.world = bpy.data.worlds.new("w")
    scene.world.light_settings.distance = distance
    v = np.array(k.p)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(p[0], -p[2], p[1]) for p in v], [], k.f)
    mesh.polygons.foreach_set("use_smooth", k.smooth)
    ob = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(ob)
    if name not in ("boat", "rover", "arrow", "eagle", "swallow", "koi", "origami", "cyclist"):
        ground = bpy.data.meshes.new("g")
        ground.from_pydata([(-60, -60, -.01), (60, -60, -.01), (60, 60, -.01), (-60, 60, -.01)], [], [(0, 1, 2, 3)])
        scene.collection.objects.link(bpy.data.objects.new("g", ground))
    mesh.materials.append(bpy.data.materials.new("m"))
    attr = mesh.color_attributes.new("ao", "FLOAT_COLOR", "CORNER")
    mesh.color_attributes.active_color = attr
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    scene.render.bake.target = "VERTEX_COLORS"
    bpy.ops.object.bake(type="AO")
    mesh.calc_loop_triangles()
    ao = np.empty(len(mesh.loops) * 4)
    attr.data.foreach_get("color", ao)
    ao = ao.reshape(-1, 4)[:, 0]
    normal = np.empty(len(mesh.loops) * 3)
    mesh.corner_normals.foreach_get("vector", normal)
    normal = normal.reshape(-1, 3)[:, [0, 2, 1]] * (1, 1, -1)
    loops = np.empty(len(mesh.loops), int)
    mesh.loops.foreach_get("vertex_index", loops)
    tris = np.empty(len(mesh.loop_triangles) * 3, int)
    mesh.loop_triangles.foreach_get("loops", tris)
    c, uv, kind, piece = np.array(k.c), np.array(k.uv), np.array(k.k), np.array(k.piece)
    # Split vertices only where normals or occlusion really differ.
    key = np.c_[loops, np.round(normal * 24), np.round(ao * 12)].astype(int)
    _, first, inverse = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inverse = inverse.ravel()
    return dict(p=v[loops[first]], n=normal[first], c=c[loops[first]], ao=np.bincount(inverse, ao) / np.bincount(inverse),
                uv=uv[loops[first]], kind=kind[loops[first]], piece=piece[loops[first]], i=inverse[tris])


def pack(name, m):
    blob = bytearray()

    def put(a):
        while len(blob) % 4:
            blob.append(0)
        o = len(blob)
        blob.extend(a.tobytes())
        return o
    lo, hi = m["p"].min(0), m["p"].max(0)
    span = np.maximum(hi - lo, 1e-4)
    order = np.argsort(np.unique(m["i"], return_index=True)[1])
    used = np.unique(m["i"])[order]
    remap = np.zeros(len(m["p"]), int)
    remap[used] = np.arange(len(used))
    q = {k: v[used] for k, v in m.items() if k != "i"}
    n = q["n"] / (np.abs(q["n"]).sum(1, keepdims=True) + 1e-9)
    oct_ = np.where(n[:, 1:2] < 0, (1 - np.abs(n[:, [2, 0]])) * np.where(n[:, [0, 2]] >= 0, 1, -1), n[:, [0, 2]])
    i = remap[m["i"]]
    wide = len(used) > 65535
    head = dict(
        count=len(used), index=len(i), wide=wide, lo=lo.round(4).tolist(), span=span.round(5).tolist(), pieces=int(q["piece"].max()) + 1,
        p=put(np.round((q["p"] - lo) / span * 65535).astype("<u2")), n=put(np.round(oct_ * 127).astype("i1")),
        c=put(np.c_[np.sqrt(np.clip(q["c"], 0, 1)) * 255, q["ao"] * 255].round().clip(0, 255).astype("u1")),
        uv=put(np.round(np.clip(q["uv"], -120, 120) * 256).astype("<i2")), k=put(np.c_[q["kind"], np.zeros(len(used), int)].astype("u1")),
        piece=put(q["piece"].astype("<u2")), i=put(i.astype("<u4" if wide else "<u2")))
    print(f"{name:11} {len(used):6} vertices {len(i) // 3:6} triangles")
    text = json.dumps(head, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    data = gzip.compress(struct.pack("<I", len(text)) + text + bytes(blob), 9, mtime=0)
    (OUT / "kit").mkdir(exist_ok=True)
    (OUT / "kit" / f"{name}.bin").write_bytes(data)
    return len(data)


if __name__ == "__main__":
    total = 0
    reach = {"castle": 5, "pagoda": 3, "farmhouse": 3, "hall": 3, "gate": 3, "watchtower": 2, "eagle": .14, "swallow": .14, "koi": .12, "origami": .25}
    for name in sys.argv[1:] or MODELS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        k = Kit()
        MODELS[name](k)
        total += pack(name, bake(name, k, reach.get(name, .9)))
    print("kit", total)
