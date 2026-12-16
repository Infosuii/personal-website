"""Two shores of the lake: the college and the keeper of the hours."""
from argparse import ArgumentParser
from math import cos, pi, sin
from random import choice, gauss, randint, random, uniform

import cairo
import numpy as np

import ink
from gorge import axe, blade, split, stone
from gorge import grove as bamboo
from ink import (
    H, RED, RICE, S, W, atmosphere, bristle, bush, cedar, col, dab, drop, line,
    mixpoint, poly, spur, sweep,
)
from paint import brush, clamp, image, pixels, start
from village import bands, black_pine, lantern, traveller

TIDE = 646
# Master coordinates, before the 600-unit crop. The hands belong to the live scroll.
DIAL_X, DIAL_Y, DIAL_R = 1150, 350, 62.5


def wash(c, rim, tint, tilt=0):
    """Lay in a shape, then drag a drier flat brush through the wet pigment."""
    poly(c, rim, tint)
    c.save()
    for p in rim:
        c.line_to(*p)
    c.close_path()
    c.clip()
    xs, ys = zip(*rim)
    w, h = max(xs)-min(xs), max(ys)-min(ys)
    for length, density in ((47, 235), (14, 61)):
        for _ in range(round(w*h/density)):
            x, y = uniform(min(xs), max(xs)), uniform(min(ys)-length*.6, max(ys))
            axe(c, x, y, uniform(.045, .37)*length, length*uniform(.36, 1.6),
                tilt+gauss(0, .062), choice((15, 28, 73, 218, RICE)), uniform(.03, .22))
    c.restore()


def masonry(c, a, b, depth, rows, tone, batter=0):
    """A battered quay of fitted, chipped stones with a wet foot."""
    def point(f, t):
        x, y = mixpoint(a, b, f)
        return x + (2*f-1)*batter*t**1.5, y+depth*t

    poly(c, [a, b, point(1, 1), point(0, 1)], 22)
    size = depth/rows
    for i in range(rows):
        f = 0
        while f < 1:
            g = min(1, f+size*uniform(1.16, 2.95)/(b[0]-a[0]))
            p, q = point(f, i/rows), point(g, i/rows)
            r, s = point(g, (i+1)/rows), point(f, (i+1)/rows)
            corners = [mixpoint(p, q, .08), mixpoint(p, q, .87), mixpoint(q, r, .18),
                       mixpoint(q, r, .81), mixpoint(r, s, .17), mixpoint(r, s, .92),
                       mixpoint(s, p, .18), mixpoint(s, p, .77)]
            v = tone*uniform(.49, 1.39)*(1-.37*i/rows)
            poly(c, split(corners, .061), v)
            line(c, [corners[6], corners[7], *corners[:2]], v+68, size*.11, .71)
            for _ in range(10):
                x, y = mixpoint(p, q, random())
                axe(c, x, y, uniform(.4, .35*size), uniform(.1, .96)*size, -.24,
                    choice((16, 19, 41, 164, 224)), uniform(.13, .52))
            f = g
    bands(c, [a, b], [(3, 14, 3), (1, 91, 3), (0, 202, 1.4), (-1, 27, 1)])


def grove(c, x, y, span, height, shade):
    for _ in range(round(span*.57)):
        t = uniform(-1, 1)
        u = x+span*.5*t
        v = y+uniform(-4, 22)
        h = height*(1-.78*t*t)*uniform(.17, 1.13)
        cedar(c, u, v, h, uniform(.54, 1.36)*shade)
        bush(c, u, v-h*.13, h*uniform(.045, .24), uniform(27, shade))


def strand(c, rocks):
    """Wind-torn reeds, roots and the bright edges of the last wet rocks."""
    for x, w, h in rocks:
        for _ in range(23):
            t = uniform(-.48, .48)
            u, v = x+w*t, TIDE-h*(1-2*t*t)*uniform(.35, 1.17)
            bush(c, u, v, uniform(.11, .31)*h, uniform(11, 91))
            for _ in range(11):
                blade(c, u+gauss(0, 3), v, uniform(-2.63, -1.05),
                      h*uniform(.18, .74), uniform(.51, 2.25), uniform(-4, 5),
                      choice((15, 22, 45, 130)), uniform(.36, .94))
        stone(c, x, TIDE, w*.95, h*.74, uniform(32, 68))
        for _ in range(19):
            stone(c, x+uniform(-.6, .6)*w, TIDE-uniform(0, 3), uniform(.09, .44)*w,
                  uniform(.08, .56)*h, uniform(19, 94))
    for _ in range(860):
        x = uniform(651, 1562)
        dab(c, x, TIDE-abs(gauss(1, 2.9)), uniform(1, 23), uniform(.12, 1.03),
            choice((12, 16, 43, 133, 213, RICE)), uniform(.13, .82), gauss(0, .013))


def toro(c, x, y, scale):
    """Carved stone lantern on a slim stem."""
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    poly(c, [(-12, 0), (-11, -4), (-5, -7), (-3, -30), (3, -30), (5, -7),
             (11, -4), (12, 0)], 25)
    line(c, [(-9, -4), (-3, -7), (-2, -30)], 176, 2)
    for dy, w in [(-8, 6), (-21, 5), (-28, 7), (-31, 11)]:
        bands(c, [(-w, dy), (w, dy)], [(0, 16, 3.6), (-1, 156, 1)])
    poly(c, [(-7, -32), (-7, -46), (7, -46), (7, -32)], 21)
    poly(c, [(-5, -34), (-5, -43), (2, -43), (2, -34)], RICE)
    poly(c, [(-16, -45), (-9, -48), (0, -56), (9, -48), (16, -45)], 29)
    bands(c, sweep((-16, -46), (16, -46), 1), [(0, 11, 3.7), (-2, 151, 1)])
    line(c, [(-10, -48), (-1, -55)], 206, 1.6)
    dab(c, 0, -56, 3.8, 4.3, 12)
    line(c, [(0, -57), (0, -62)], 12, 2)
    c.restore()


def print_plate(name, scene):
    scene = ink.give_grain(scene, 1.09, 1.4)
    # Cut the wet edge *after* the ink has bled. Only the mirror is below it.
    scene.paste((0, 0, 0, 0), (0, TIDE*S, W*S, H*S))
    plate = ink.reflect(scene, TIDE)
    x = np.arange(W*S, dtype='f')/S
    fade = clamp(np.minimum((x-631)/161, (1575-x)/142))
    plate.putalpha(pixels(np.asarray(plate.getchannel("A"))*fade*fade*(3-2*fade)))
    ink.save_plate(name, plate)


# Wilkins Building ---------------------------------------------------------

def cupola(c):
    """Lead gores converge on a small lantern above the Portland stone drum."""
    c.save()
    c.translate(-21, 0)
    foot = sweep((-96, 268), (96, 268), 5)
    wash(c, foot+[(96, 332), (-96, 332)], 172)
    for i in range(-5, 6):
        a = i*pi/11
        x, y, w = 93*sin(a), 288+5*cos(a), 7*cos(a)
        arch = [(x+w*cos(t*pi/14), y-8*sin(t*pi/14)) for t in range(15)]
        poly(c, arch+[(x-w, y+26), (x+w, y+26)], 17)
        line(c, arch, 225, 2)
        line(c, [(x, y-7), (x, y+26)], 123, 1)
        for u in (y+1, y+7, y+17):
            line(c, [(x-w, u), (x+w, u)], 107, 1)
        x += w*1.68
        line(c, [(x, y-10), (x, y+26)], 51, w*.95)
        line(c, [(x-w*.3, y-10), (x-w*.3, y+26)], 215, w*.65)
    bands(c, foot, [(6, 22, 6), (4, 169, 2), (1, 25, 5), (-1, 216, 1.4)])

    def rib(a):
        return [(96*sin(a)*sin(t), 267-72*cos(t)+5*cos(a)*sin(t))
                for t in np.linspace(.07, pi/2, 28)]

    seams = np.linspace(-pi/2, pi/2, 15)
    for a, b in zip(seams, seams[1:]):
        left, right = rib(a), rib(b)
        value = 42+90*max(0, cos(a+.86))**4
        poly(c, left+right[::-1], value)
        for _ in range(64):
            t = random()
            start_at = randint(0, 23)
            path = [mixpoint(p, q, t) for p, q in zip(left, right)]
            line(c, path[start_at:start_at+randint(2, 20)], choice((14, 23, 56, 184, 231)),
                 uniform(.19, 1.6), uniform(.09, .52))
        for j in (8, 13, 17, 21, 24, 26):
            line(c, [left[j], right[j]], 16, .81, .66)
    for a in seams:
        path = rib(a)
        line(c, path, 14, 3.6)
        line(c, [(x-1, y) for x, y in path], 201, 1.09, .84)
    bands(c, foot, [(-3, 17, 4), (-4.7, 160, .92)])
    dab(c, 0, 195, 24, 4, 16)
    dab(c, 0, 193, 16, 5, 68)
    line(c, [(-22, 194), (19, 194)], 169, 1.1)
    for x in range(-12, 13, 4):
        line(c, [(x, 192), (x, 184)], 19, 2.1)
    dab(c, 0, 184, 16, 2.2, 16)
    dab(c, 0, 182, 10, 3.6, 33)
    line(c, [(0, 181), (0, 161)], 24, 1.65)
    dab(c, 0, 162, 2.1, 2.2, 14)
    c.restore()


def wing(c, left, bays):
    """Sash windows and a long receding wing, seen through the pine branches."""
    w = bays*34
    a, b = (left, 349), (left+w, 349)
    wash(c, [a, b, drop(b, 262), drop(a, 262)], 132)
    wash(c, [a, b, drop(b, 215), drop(a, 215)], 184)
    for y in range(361, 547, 9):
        line(c, [(left, y), (left+w, y)], 45, .63, .58)
    for i in range(bays):
        x = left+i*34+17
        for y, h in [(383, 37), (448, 57), (524, 24)]:
            bands(c, [(x-10, y), (x+10, y)], [(-3, 39, 6), (-5, 235, 2),
                  (h+1, 42, 5), (h, 241, 1.6)])
            poly(c, [(x-8, y), (x+8, y), (x+8, y+h), (x-8, y+h)], uniform(14, 45))
            for dx in (-9, -2, 3, 9):
                line(c, [(x+dx, y), (x+dx, y+h)], 181, 1.3)
            for u in range(y+6, y+h, 8):
                line(c, [(x-8, u), (x+8, u)], 139, 1)
        x -= 17
        line(c, [(x+3, 368), (x+3, 512)], 69, 6)
        line(c, [(x, 368), (x, 512)], 223, 6)
        line(c, [(x+6, 343), (x+6, 354)], 48, 2)
    bands(c, [a, b], [(-2, 21, 3), (8, 48, 4), (11, 228, 3), (17, 33, 8),
                      (20, 165, 1), (80, 94, 4), (78, 229, 2), (165, 48, 7),
                      (163, 233, 2), (199, 33, 6)])
    for i in range(0, w, 5):
        x = left+i
        line(c, [(x, 363), (x, 366)], 157, 2)


def pillar(c, x, shade=1):
    """A fluted shaft, leaning acanthus leaves and the paired volutes."""
    def flute(t, f):
        return x+(7.6+1.46*t+.5*sin(t*pi))*f, 380+142*t

    poly(c, [flute(0, -1), flute(0, 1), flute(1, 1), flute(1, -1)], 86*shade)
    for i, v in enumerate((127, 196, 223, 242, 219, 193, 137, 82, 46, 84)):
        u, w = i/5-1, (i+1)/5-1
        poly(c, [flute(0, u), flute(0, w), flute(1, w), flute(1, u)], v*shade)
        line(c, [flute(0, u), flute(1, u)], 25, uniform(.34, .83), .8)
    for _ in range(49):
        t, f = random(), uniform(-1, 1)
        line(c, [flute(t, f), flute(min(1, t+random()*.52), f+gauss(0, .032))],
             choice((17, 77, 237)), uniform(.25, 1.95), uniform(.05, .39))
    for side in (-1, 1):
        line(c, [flute(0, side), flute(1, side)], 13, 1.5)
    for y, cap in [(522, 11), (528, 13)]:
        bands(c, [(x-cap, y), (x+cap, y)],
              [(2, 19, 6), (0, 201*shade, 2), (1, 121*shade, 1)])
    poly(c, [(x-14, 365), (x+14, 365), (x+7, 382), (x-7, 382)], 60)
    for side in (-1, 1):
        u = x+11*side
        dab(c, u, 369, 3.7, 3.1, 214*shade)
        dab(c, u, 369, 1.6, 1.35, 18)
        for i in (0, 1, 2):
            a, b = x+i*3.1*side, 380-i*1.6
            line(c, [(a, b), (a+side, b-6), (a+side*3.5, b-8)], 223*shade, 1.9)
    bands(c, [(x-14, 365), (x+14, 365)], [(-1, 21, 5), (0, 220*shade, 1.9)])
    bands(c, [(x-8, 381), (x+8, 381)], [(0, 17, 4), (-.7, 199*shade, 1.5)])


def tympanum(c):
    # A carved assembly in a deep, triangular shadow; the faces catch the light.
    left, peak, right = (-205, 335), (0, 278), (205, 335)
    wash(c, [left, peak, right], 97, -.27)
    # Standing, seated and reclining figures, turned towards the centre.
    for x, h, lean, reach in [(-114, 13, 12, 8), (-89, 19, -6, 9), (-68, 23, 4, -5),
                             (-39, 30, 8, 6), (-20, 20, -8, -3), (0, 41, -2, 15),
                             (26, 30, 4, -15), (48, 19, 9, 6), (67, 25, 2, -9),
                             (95, 16, -9, 4), (127, 11, -11, -9)]:
        u, v = x+lean, 330-h
        knee = x-9 if x < 0 else x+9
        drape = [(x-17, 330), (x-6, v+h*.63), (u-5, v+7), (u+4, v+6),
                 (x+3, v+h*.61), (x+11, 321), (x+18, 330)]
        poly(c, drape, uniform(152, 204))
        line(c, drape, 41, 1.5)
        line(c, [(u-4, v+8), (x, v+h*.63), (knee, 324), (knee+1, 329)], 242, 2.6)
        line(c, [(u, v+8), (u+reach*.6, v+h*.39), (u+reach, v+h*random())], 216, 3.5)
        for j in range(4):
            line(c, [(x+uniform(-11, 11), 329), (x+gauss(0, 2), v+h*.65)], 62, 1, .76)
        dab(c, u, v+4, 3.4, 4.6, 21)
        dab(c, u-1, v+3.8, 2.9, 3.7, 214)
        dab(c, u, v+1, 3.5, 1.5, 124)
    line(c, [(12, 327), (16, 297)], 206, 1.5)
    for side in (-1, 1):
        for i in range(14):
            x = side*(104+i*3)
            dab(c, x, 326+i*.36, uniform(2, 7), 1.4, uniform(62, 219), .82, side*.71)
    bands(c, [left, peak, right], [(7, 19, 6), (5, 209, 2), (1, 38, 7),
           (-1, 232, 3.5), (-4, 15, 3.1), (-5, 185, 1)])
    for end in (left, right):
        for i in range(35):
            p = mixpoint(peak, end, i/35)
            line(c, [drop(p, 1), drop(p, 4)], 207, 2.7)
    a, b = (-197, 334), (197, 334)
    wash(c, [a, b, drop(b, 29), drop(a, 29)], 192)
    bands(c, [left, right], [(0, 25, 6), (-1, 229, 2), (6, 25, 7), (9, 74, 2)])
    bands(c, [a, b], [(13, 228, 2), (21, 77, 2), (24, 231, 2), (28, 31, 4)])
    for x in range(-194, 197, 5):
        line(c, [(x, 338), (x, 342)], 202, 2.1)
    for x in range(-183, 193, 29):
        line(c, [(x, 347), (x, 355)], 82, .73)


def silk(c, x, length):
    """Vermilion nobori. The free hems pull out in the lake breeze."""
    y = 370
    line(c, [(x-15, y), (x+15, y)], 19, 3)
    line(c, [(x-14, y-1), (x+14, y-1)], 208, .8)

    def cloth(f, t):
        return (x+10*f-8*t**3+1.43*sin(t*8+f),
                y+length*t+1.52*sin(f*3+t*5)*t+f*5*t*t)

    for i, v in enumerate(((120, 21, 13), RED, (201, 46, 20), (179, 27, 12),
                           (150, 23, 15), (205, 41, 17), (194, 37, 17), RED)):
        u = [cloth(i*.25-1, j/25) for j in range(26)]
        w = [cloth(i*.25-.75, j/25) for j in range(26)]
        poly(c, u+w[::-1], v)
    for i in range(48):
        f, a = uniform(-1, 1), random()
        line(c, [cloth(f, a), cloth(f, min(1, a+random()*.21))],
             choice((RICE, 32)), .74, uniform(.05, .24))
    for t in (.87, .92):
        line(c, [cloth(i/8, t) for i in range(-8, 9)], RICE, 1.2, .94)
    col(c, RICE, .96)
    c.arc(*cloth(0, .24), 5.6, 0, pi*2)
    c.set_line_width(1.9)
    c.stroke()


def stairs(c):
    # The stair runs forward from under the columns. The side walls diverge.
    def at(t, u):
        return 18*t+(192+23*t)*u, 533+64*t

    wash(c, [at(0, -1), at(0, 1), at(1, 1), at(1, -1)], 162)
    for i in range(13):
        t = i/13
        a, b = at(t, -1), at(t, 1)
        bands(c, [a, b], [(2.2, uniform(44, 102), 2.5), (.4, 217, 1.7)])
        for _ in range(40):
            u = uniform(-1, .97)
            y = uniform(.6, 4.7)
            line(c, [drop(at(t, u), y), drop(at(t, min(1, u+random()*.23)), y)],
                 choice((14, 35, RICE)), uniform(.5, 2.4), uniform(.13, .46))
        for j in range(-4, 4):
            p = at(t, (j+i%2*.5)/4.6)
            line(c, [p, drop(p, 4)], 31, 1)
    for i in range(10):
        x = (i-4.5)*39
        poly(c, [(x-12, 533), (x+10, 533), (x+41, 554), (x+21, 554)], 22, .29)
    for _ in range(74):
        t, f = random(), choice((-1, 1))*uniform(.64, 1)
        x, y = at(t, f)
        dab(c, x, y, uniform(3, 24), uniform(.8, 4), 17, uniform(.04, .27), .29)
    for side in (-1, 1):
        a, b = at(0, side), at(1, side)
        wash(c, [drop(a, -14), drop(b, -14), b, (a[0], b[1])], 69)
        bands(c, [a, b], [(-10, 21, 11), (-12, 151, 7), (-15, 232, 2)])
        for x, y in (a, b):
            poly(c, [(x-12, y-22), (x+12, y-22), (x+12, y), (x-12, y)], 91)
            line(c, [(x-7, y), (x-7, y-21)], 183, 9)
            bands(c, [(x-14, y-23), (x+14, y-23)], [(0, 13, 4), (-2, 216, 1.6)])


def portico(c):
    c.save()
    c.translate(1136, 0)
    c.transform(cairo.Matrix(1, .022, 0, 1, 0, 0))
    wash(c, [(-235, 344), (-21, 296), (196, 340), (196, 548), (-235, 546)], 72)
    line(c, [(-235, 344), (-206, 334)], 22, 7)
    pillar(c, -215, .64)
    wash(c, [(-193, 358), (195, 358), (195, 532), (-193, 532)], 48)
    for i in range(-4, 5):
        x = i*39-3
        for y, h in ((402, 36), (462, 66)):
            a, b = (x-14, y), (x+14, y)
            poly(c, [a, b, drop(b, h), drop(a, h)], 12)
            bands(c, [a, b], [(-3, 19, 7), (-6, 94, 2), (7, 72, 2)])
            for dx in (-13, 0, 13):
                line(c, [(x+dx, y), (x+dx, y+h)], 78, 1.91)
    bands(c, [(-192, 451), (193, 451)], [(-3, 19, 7), (-6, 112, 2)])
    for i in range(10):
        pillar(c, (i-4.5)*39, uniform(.92, 1.03))
    tympanum(c)
    silk(c, -156, 98)
    silk(c, 156, 104)
    stairs(c)
    c.restore()


def quadrangle(c):
    wash(c, [(844, 576), (1408, 581), (1423, 621), (845, 615)], 162, -.67)
    for _ in range(340):
        x, y = uniform(852, 1394), uniform(582, 618)
        dab(c, x, y, uniform(3, 43), uniform(.21, 1.58), choice((14, 51, 227)),
            uniform(.09, .53), .021)
    masonry(c, (871, 608), (1386, 618), 40, 4, 107, 7)
    for i in range(6):
        x, y, w = 1102+i*3, 612+6*i, 52+i*2
        bands(c, [(x-w, y), (x+w, y)], [(3, 23, 7), (1, 114, 3), (0, 199, 1.2)])


def promenade(c):
    for x, y, size, parasol in [(1030, 597, .69, False), (1050, 599, .74, True),
                                 (1155, 552, .56, False), (1220, 607, .77, False),
                                 (1197, 606, .72, False)]:
        dab(c, x+7, y, 18, 1.8, 29, .82)
        traveller(c, x, y, size, parasol, staff=False)
    toro(c, 953, 604, 1.04)
    toro(c, 1347, 611, .93)


def college_pines(c):
    black_pine(c, [
        ([(872, 609, 16), (840, 558, 14), (844, 516, 10), (810, 467, 9),
          (821, 419, 7), (856, 393, 6), (860, 358, 5), (896, 338, 3),
          (934, 337, 1.6), (951, 318, .3)], (51, 17, -.09)),
        ([(819, 482, 7), (795, 466, 5), (765, 468, 4), (745, 447, 2), (717, 445, .2)], (48, 17, -.03)),
        ([(768, 468, 3), (742, 469, 2), (729, 487, .2)], (28, 12, -.23)),
        ([(811, 447, 6), (791, 422, 4), (797, 384, 3), (781, 372, 1.4), (759, 372, .2)], (42, 17, .17)),
        ([(795, 403, 3), (810, 378, 1.8), (807, 357, .3)], (29, 12, -.2)),
        ([(823, 420, 6), (852, 426, 5), (897, 411, 3), (930, 417, .3)], (54, 19, -.08)),
        ([(876, 417, 3), (902, 393, 1.3), (925, 389, .1)], (31, 13, .12)),
        ([(858, 377, 4), (871, 349, 3), (860, 321, 2), (884, 299, .2)], (46, 22, -.03)),
        ([(862, 321, 2), (841, 326, 1.4), (821, 311, .2)], (33, 14, .09)),
        ([(861, 360, 4), (892, 369, 3), (912, 361, .2)], (34, 12, .13)),
        ([(842, 531, 9), (869, 500, 5), (904, 492, 4), (916, 470, .2)], (37, 14, .07)),
        ([(864, 507, 4), (909, 510, 2), (943, 501, .3)], (44, 13, -.08)),
    ])
    black_pine(c, [
        ([(1372, 620, 13), (1419, 577, 11), (1414, 529, 8), (1383, 493, 7),
          (1388, 461, 5), (1354, 423, 4), (1355, 398, 2), (1327, 389, .2)], (41, 18, .09)),
        ([(1417, 549, 6), (1451, 529, 5), (1465, 506, 4), (1493, 503, .4)], (44, 17, .06)),
        ([(1383, 485, 5), (1357, 512, 4), (1321, 518, 3), (1304, 505, .4)], (37, 13, -.15)),
        ([(1389, 461, 5), (1413, 427, 4), (1445, 421, 2), (1460, 407, .2)], (39, 13, -.02)),
        ([(1417, 430, 3), (1405, 405, 2), (1411, 379, .3)], (38, 17, -.22)),
        ([(1356, 420, 3), (1378, 388, 2), (1365, 357, .3)], (39, 18, .24)),
        ([(1422, 563, 5), (1442, 552, 3), (1469, 556, .2)], (27, 15, .15)),
    ])


def college():
    start(1841)
    c = brush((W, H), S)
    spur(c, [(654, 627), (784, 521), (942, 542), (1250, 562),
             (1412, 476), (1567, 628)], 638, 114, 8, 2)
    for x, y, span, h in [(767, 561, 162, 167), (869, 523, 125, 204),
                          (1374, 502, 104, 204), (1454, 541, 159, 163)]:
        grove(c, x, y, span, h, 79)
    scene = atmosphere(image(c), 517, 99, .68)
    scene.putalpha(scene.getchannel("A").point(lambda p: p*.69))

    start(1826)
    c = brush((W, H), S)
    c.save()
    c.translate(1136, 0)
    c.transform(cairo.Matrix(1, .022, 0, 1, 0, 0))
    cupola(c)
    wing(c, -354, 6)
    wing(c, 160, 5)
    c.restore()
    scene.alpha_composite(atmosphere(image(c), 474, 104, .45))

    c = brush((W, H), S)
    quadrangle(c)
    portico(c)
    scene.alpha_composite(atmosphere(image(c), 553, 37, .22))

    start(1878)
    c = brush((W, H), S)
    for x, y, span, h in [(777, 609, 181, 93), (889, 597, 92, 78),
                          (1405, 598, 71, 86), (1481, 610, 117, 116)]:
        grove(c, x, y, span, h, 51)
    scene.alpha_composite(atmosphere(image(c), 564, 24, .57))
    c = brush((W, H), S)
    promenade(c)
    college_pines(c)
    strand(c, [(732, 142, 37), (831, 127, 68), (903, 113, 41), (994, 64, 17),
               (1280, 83, 23), (1382, 104, 51), (1465, 118, 42), (1510, 74, 17)])
    scene.alpha_composite(atmosphere(image(c), 599, 26, .28))
    print_plate("college", scene)


# The timekeeper ------------------------------------------------------------

def timber(c, a, b, width):
    """Riven cedar with one pale edge and long skips in the grain."""
    x, y = a
    u, v = b
    d = ((u-x)**2+(v-y)**2)**.5
    dx, dy = (y-v)*width/d, (u-x)*width/d

    def point(t, f):
        return x+(u-x)*t+dx*f, y+(v-y)*t+dy*f

    poly(c, [point(0, -.5), point(0, .5), point(1, .5), point(1, -.5)], 17)
    line(c, [point(0, .32), point(1, .32)], 116, width*.18)
    for _ in range(round(width*2)):
        f, t = uniform(-.42, .44), random()
        line(c, [point(t, f), point(min(1, t+random()*.61), f+gauss(0, .036))],
             choice((7, 12, 42, 96, 156)), uniform(.34, 1.5), uniform(.26, .79))


def dial(c):
    """Recessed porcelain and a turned lacquer case. Leave the middle bare."""
    c.save()
    c.translate(DIAL_X, DIAL_Y)
    r = DIAL_R
    for radius, tone in [(r+11, 13), (r+9, 156), (r+7.6, 28), (r+4, 85),
                         (r+3, 195), (r+2, 14), (r, RICE)]:
        dab(c, 0, 0, radius, radius, tone)
    for _ in range(157):
        t, radius = uniform(-pi, pi), r+uniform(3, 10)
        col(c, choice((13, 17, 33, 158, RICE)), uniform(.08, .42))
        c.arc(0, 0, radius, t, t+uniform(.025, .31))
        c.set_line_width(uniform(.15, 1.67))
        c.stroke()
    for i in range(12):
        t = i*pi/6
        x, y = (r+6)*cos(t), (r+6)*sin(t)
        dab(c, x, y, 2.1, 2.1, 16)
        dab(c, x-.4, y-.3, 1.28, 1.23, 214)
    # Irregular shadow of the lip across the top of the white enamel.
    for _ in range(201):
        t = uniform(-pi-.5, .6)
        col(c, 38, uniform(.02, .071))
        c.arc(0, 0, r-random()**2*7, t, t+uniform(.05, .42))
        c.set_line_width(uniform(.65, 2.7))
        c.stroke()
    for i in range(60):
        c.save()
        c.rotate(i*pi/30)
        if i % 5:
            line(c, [(0, -r+2), (0, -r+6)], 17, 1.23)
        elif i % 15:
            poly(c, [(-2, -r+2), (2, -r+2), (1.3, -r+12),
                     (0, -r+14), (-1.3, -r+12)], 11)
        else:
            poly(c, [(-3.1, -r+2), (3.1, -r+2), (2.4, -r+11),
                     (0, -r+16), (-2.4, -r+11)], 9)
            dab(c, 0, -r+6, 1.46, 2.26, RED)
        c.restore()
    c.restore()


def brackets(c, x, y, direction):
    """Successive steps of a projecting bracket set under the eaves."""
    for i in range(3):
        u = x+i*6*direction
        v = y-i*7
        poly(c, [(u-9, v-5), (u+10, v-5), (u+6, v+4), (u-5, v+4)], 24)
        line(c, [(u-7, v-4), (u+7, v-4)], 152, 1.9)
        line(c, [(u-2, v+1), (u+2, v+1)], 211, 2.8)


def roof(c, upper):
    """Hipped roofs. Tile courses follow the fan between ridge and lifted brim."""
    if upper:
        l, k, r = (-149, 227), (135, 231), (193, 213)
        a, b = (-40, 190), (59, 187)
        rise, bow = 66, 25
    else:
        l, k, r = (-163, 459), (148, 462), (210, 439)
        a, b = (-96, 441), (103, 440)
        rise, bow = 40, 20
    for p, q, u, v, curve, shade in [(l, k, a, b, bow, 40), (k, r, b, b, 14, 22)]:
        n = round((q[0]-p[0])/4)
        foot = sweep(p, q, curve, n)
        head = sweep(u, v, 3, n)
        inside = [drop(point, 11) for point in foot]
        if p == k:
            poly(c, foot+[drop(q, 5), drop(p, 47), (p[0]*.68, p[1]+53)], 13)
        else:
            poly(c, foot+[drop(q, 5), drop(mixpoint(p, q, .75), curve+36),
                          drop(mixpoint(p, q, .22), curve+35), drop(p, 7)], 15)
        for point in inside:
            x, y = point
            line(c, [(x, y), (x*.77, y+18)], choice((28, 51, 97, 161)),
                 uniform(.74, 2.37), uniform(.41, 1))
        poly(c, head+foot[::-1], shade)
        for i, (start, stop) in enumerate(zip(head, foot)):
            path = sweep(start, stop, rise*.15, 15)
            line(c, path, choice((8, 13, 15, 44)), uniform(2.4, 4.8), .91)
            line(c, [(x-1, y) for x, y in path], choice((39, 76, 89, 193, 213)),
                 uniform(.63, 1.86), uniform(.42, .96))
            for _ in range(7):
                j = randint(1, 14)
                f = uniform(-2.2, 2.2)
                line(c, [(x+f, y) for x, y in path[j:j+randint(2, 7)]],
                     choice((9, 13, 143, 208)), uniform(.24, 1.19), uniform(.11, .68))
            if i % 2:
                for j in range(3, 14, 3):
                    line(c, [path[j], (path[j][0]+3.6, path[j][1])], 15, 1, .72)
        bands(c, foot, [(7, 14, 11), (8, 141, 1.4), (4, 65, 3), (2, 204, 1.6),
                        (-1, 17, 5), (-3, 158, 1.2)])
        for point in foot:
            dab(c, *point, 2.35, 2.55, 17)
            dab(c, *drop(point, -.52), 1.12, 1.08, choice((84, 139, 204)))
    for p, q in ((a, l), (b, k), (b, r), (a, b)):
        path = sweep(p, q, 3 if q == b else rise*.15)
        bands(c, path, [(0, 12, 9.2), (-2, 153, 1.5), (-4, 18, 2)])
    for sign, (x, y) in ((-1, l), (1, k), (1, r)):
        bristle(c, [(x-27*sign, y+3, 4), (x-4*sign, y, 6),
                    (x+11*sign, y-13, .25)], 13)
        line(c, [(x-11*sign, y-6), (x-2*sign, y-10), (x+3*sign, y-5)], 13, 2.4)
        dab(c, x, y, 5.3, 4.8, 22)
        dab(c, x-1, y-1, 2.6, 2.4, 121)
    if upper:
        for sign, (x, y) in ((-1, a), (1, b)):
            bristle(c, [(x-sign*3, y+1, 4), (x+sign*3, y-7, 3.6),
                        (x-sign*2, y-17, .37)], 12)
            line(c, [(x-12*sign, y-2), (x-4*sign, y-11), (x, y)], 29, 3)
        # Gable in front of the ridge, with a timber fan and a small finial.
        peak = (0, 198)
        edge = sweep((-72, 249), peak, 11)+sweep(peak, (72, 250), 11)
        poly(c, edge, 25)
        for i in range(-7, 8):
            x = i*6
            h = 35*(1-abs(i/8))**1.5
            line(c, [(x, 244), (x, 244-h)], 213, 3.36)
        bands(c, [(-49, 245), (49, 245)], [(0, 13, 4), (2, 176, 1.6)])
        bands(c, edge, [(4, 15, 9), (2, 207, 2.6), (-3, 13, 7), (-5, 133, 1.5)])
        line(c, [(0, 199), (0, 162)], 13, 2.3)
        for i, size in enumerate((10, 7, 6, 4, 3)):
            dab(c, 0, 194-6*i, size, 2.35, 15)
            dab(c, -size*.38, 193-6*i, size*.48, .51, 183)
        dab(c, 0, 199, 6, 6, 20)
        dab(c, 0, 198, 3.2, 3.2, 137)


def gallery(c, a, b, count):
    """A thin line of red lacquer around the upper gallery."""
    dark = (82, 21, 13)
    bands(c, [a, b], [(4, 13, 11), (6, 168, 1.3), (0, 64, 4)])
    for i in range(count+1):
        p = mixpoint(a, b, i/count)
        if i % 3:
            line(c, [p, drop(p, -22)], RED, 1.82)
        else:
            line(c, [p, drop(p, -26)], dark, 5.4)
            line(c, [p, drop(p, -26)], RED, 3.7)
            dab(c, *drop(p, -28), 3.3, 4, 16)
            dab(c, *drop(p, -29), 1.4, 1, 169)
    bands(c, [a, b], [(-4, dark, 5), (-5, RED, 2), (-13, RED, 2.6), (-20, 17, 6),
                      (-21, RED, 3.9), (-22, (235, 113, 68), .95)])


def clockroom(c):
    wash(c, [(-89, 251), (89, 251), (89, 448), (-89, 448)], 58)
    wash(c, [(89, 252), (140, 237), (140, 423), (89, 448)], 117)
    for i in range(14):
        dx = i*3.8
        line(c, [(89+dx, 258-dx*.26), (89+dx, 442-dx*.42)], 19, 2.6)
    for y in (285, 330, 376, 423):
        bands(c, [(89, y), (140, y-17)], [(0, 14, 9), (-1, 152, 1.51)])
    timber(c, (140, 248), (140, 429), 10)
    for sign in (-1, 1):
        x = 89*sign
        timber(c, (x, 258), (x, 449), 14)
        timber(c, (x*.86, 259), (x*.86, 445), 6)
        for y, up in ((276, 1), (426, -1)):
            rim = [(x*.86, y), (x*.24, y), (x*.86, y+up*52)]
            poly(c, rim, 157)
            for i in range(1, 9):
                p, q = [mixpoint(rim[j], rim[2], i/9) for j in (0, 1)]
                line(c, [p, q], 21, 3)
                line(c, [mixpoint(rim[0], rim[1], i/9), q], 33, 1.53)
            timber(c, rim[1], rim[2], 8)
    for y in (267, 435):
        bands(c, [(-101, y), (105, y)], [(0, 12, 14), (-4, 119, 2), (2, 63, 2)])
    roof(c, True)
    for x in (-91, -64, 64, 91, 140):
        brackets(c, x, 285-abs(x)*.087, 1 if x > 0 else -1)
    for x, y in ((-132, 242), (178, 241)):
        # Bronze bells and their narrow vermilion wind-catchers.
        line(c, [(x, y-3), (x, y+29)], 12, 1.6)
        dab(c, x, y+20, 5.7, 8, 23)
        bands(c, [(x-7, y+25), (x+7, y+25)], [(0, 14, 3.8), (-1, 191, 1)])
        bristle(c, [(x, y+29, 1), (x-3, y+39, 2.8), (x-9, y+49, .4)], RED)


def gatehouse(c):
    wash(c, [(-96, 452), (103, 454), (153, 433), (160, 564),
             (106, 591), (-103, 586)], 67)
    for left, right, tone in [((-99, 588), (-39, 588), 196),
                              ((39, 588), (104, 588), 169),
                              ((104, 588), (157, 565), 109)]:
        a, b = drop(left, -79), drop(right, -79)
        poly(c, [a, b, right, left], tone)
        for i in range(1, 12):
            p = mixpoint(a, b, i/12)
            line(c, [p, drop(p, 80)], 17, 3.5 if i % 3 == 0 else 2)
        for y in (0, 17, 31, 58, 74):
            line(c, [drop(a, y), drop(b, y)], 18, 4 if y % 2 == 0 else 2)
        timber(c, drop(a, 77), drop(b, 8), 7)
    timber(c, (148, 451), (159, 569), 14)
    for x in (-104, -40, 40, 104):
        timber(c, (x*.87, 465), (x, 587), 16)
        for y in (513, 568, 577):
            u = x*(1-(587-y)*.0011)
            bands(c, [(u-9, y), (u+9, y)], [(0, 12, 5), (-1, 114, 1)])
        poly(c, [(x-10, 579), (x+10, 579), (x+13, 588), (x-13, 588)], 31)
    wash(c, [(-33, 510), (33, 510), (33, 585), (-33, 585)], 22)
    for x in range(-30, 35, 6):
        line(c, [(x, 514), (x, 583)], 79, uniform(.57, 2.2))
    for y in (538, 568):
        bands(c, [(-33, y), (33, y)], [(0, 9, 6), (2, 83, 1)])
        for x in range(-30, 31, 6):
            dab(c, x, y, 1.16, 1.16, 149)
    for x in (-5, 5):
        dab(c, x, 554, 2.26, 3.1, 157)
    bands(c, [(-118, 508), (115, 508)], [(0, 19, 15), (6, 139, 2), (9, 15, 4)])
    # Twisted rope with folded paper slips over the entrance.
    path = sweep((-41, 509), (41, 509), 13)
    line(c, path, 174, 3.5)
    for i, p in enumerate(path):
        x, y = p
        line(c, [(x-1, y-1.5), (x+1, y+1.5)], 52, 1.6)
        if i in (4, 10, 16):
            line(c, [p, (x+1, y+5), (x-3, y+5), (x-1, y+11)], 231, 2.7)
    roof(c, False)
    for x in (-103, -40, 40, 103, 151):
        brackets(c, x, 510-abs(x)*.091, 1 if x > 0 else -1)
    for x in (-110, 110):
        c.save()
        c.translate(x, 491)
        c.scale(1.72, 1.72)
        lantern(c, 0, 0)
        c.restore()


def timekeeper(c):
    c.save()
    c.translate(DIAL_X, 0)
    gatehouse(c)
    clockroom(c)
    c.restore()
    dial(c)
    gallery(c, (1261, 446), (1312, 423), 9)
    gallery(c, (1039, 444), (1261, 446), 30)


def seawall(c):
    masonry(c, (1269, 590), (1331, 562), 84, 6, 79, 17)
    masonry(c, (1030, 584), (1269, 590), 62, 5, 134, 27)
    bands(c, [(1027, 582), (1272, 588)], [(0, 14, 5.4), (-2, 183, 2)])
    # Stone stair descending obliquely to a landing at water level.
    for i in range(10):
        x, y = 1146-i*3, 585+i*6.2
        w = 39+i*2
        a, b = (x-w, y), (x+w, y+2)
        bands(c, [a, b], [(3, 19, 7), (2, 103, 4), (0, 220, 1.9)])
        for j in range(16):
            p = mixpoint(a, b, random())
            dab(c, *drop(p, uniform(0, 6)), uniform(1, 11), uniform(.22, 1.4),
                choice((23, 45, 210)), uniform(.13, .53))
        for u, v in (a, b):
            bands(c, [(u-6, v), (u+6, v)], [(0, 19, 13), (-2, 116, 7), (-6, 191, 2)])


def causeway(c):
    # A timber walk rising above the shallows to meet the left corner post.
    a, b = (768, 618), (1041, 581)
    for i in range(14):
        x, y = mixpoint(a, b, i/13)
        timber(c, (x, y), (x+3, TIDE), 6)
        timber(c, (x+1, y+29), (x+27, y-1), 3.8)
        bands(c, [(x-5, y+11), (x+6, y+10)], [(1, 14, 3), (0, 83, 1)])
    bands(c, [a, b], [(3, 16, 10), (4, 172, 1.5), (-2, 209, 2)])
    for x, y, h in [(932, 595, .82), (971, 590, .85)]:
        traveller(c, x, y, h)
        line(c, [(x-8, y-30), (x, y-35), (x+7, y-31)], 149, 1.32)
    for i in range(40):
        x, y = mixpoint(a, b, i/39)
        height = 25 if i % 3 == 0 else 18
        line(c, [(x, y), (x, y-height)], 12, 4.2 if i % 3 == 0 else 1.5)
        if height > 20:
            dab(c, x, y-height, 3.3, 3, 16)
    bands(c, [a, b], [(-9, 18, 2.91), (-19, 12, 4.1), (-20, 158, 1.23)])


def willow(c):
    """Long, uneven curtains of leaf strokes sweep away from the clock."""
    limbs = [
        [(871, 634, 17), (853, 586, 15), (818, 533, 13), (817, 491, 10),
         (857, 436, 9), (862, 386, 7), (892, 349, 4), (937, 342, .22)],
        [(824, 541, 10), (790, 491, 8), (790, 444, 5), (770, 413, 4), (726, 413, .3)],
        [(796, 498, 5), (762, 471, 3), (732, 472, 1), (694, 452, .1)],
        [(817, 506, 8), (863, 469, 7), (918, 464, 5), (941, 442, 3), (980, 451, .2)],
        [(848, 447, 6), (840, 402, 4), (806, 371, 3), (766, 375, .23)],
        [(856, 427, 6), (884, 415, 5), (918, 385, 3), (972, 391, .4)],
        [(863, 390, 4), (839, 351, 3), (856, 327, 1), (896, 317, .2)],
        [(915, 385, 2), (962, 357, 1.4), (985, 368, .2)],
        [(814, 526, 6), (780, 520, 4), (755, 503, 1.6), (714, 524, .2)],
        [(848, 460, 4), (873, 434, 2), (913, 446, 1.4), (951, 415, .21)],
    ]
    for limb in limbs:
        bristle(c, limb, uniform(13, 37), 1, .2)
        for a, b in zip(limb, limb[1:]):
            for _ in range(round(a[2]*2)):
                x, y = mixpoint(a, b, random())
                x += uniform(-.9, .42)*a[2]
                line(c, [(x, y), (x+(b[0]-a[0])*.26, y+(b[1]-a[1])*.24)],
                     choice((7, 26, 105, 182)), uniform(.81, 2.1), uniform(.16, .72))
    # Each twig arches first, then separates into fine hanging sprays.
    for limb in limbs:
        for _ in range(9):
            j = choice((-3, -2, -2))
            u, v = mixpoint(limb[j], limb[j+1], random())
            dx = uniform(9, 54)*(1 if limb[-1][0] > 855 else -1)
            dy = uniform(9, 28)
            if u+dx > 998:
                dx *= -.63
            tone = uniform(9, 64)
            arch = [(u+dx*sin(t*pi/2), v+dy*((2*t-1)**2-1))
                    for t in np.linspace(0, 1, 17)]
            line(c, arch, tone, uniform(.58, 1.65), .9)
            for i in range(3):
                k = 5+i*4
                x, y = arch[k]
                length = uniform(60, 171)*(1-max(0, y-436)/172)
                length *= 1-.24*min(1, max(0, (x-869)/80))
                drift, kink = uniform(-32, 6), gauss(0, 4)
                opacity = uniform(.48, .98)
                path = [(x+t*drift+kink*sin(pi*t)+dx*.28*(1-(1-t)**12),
                         y+t*length) for t in np.linspace(0, 1, 24)]
                line(c, path, tone, uniform(.46, 1.27), opacity)
                for j, (px, py) in enumerate(path):
                    if random() > .74-j*.011:
                        continue
                    angle = uniform(.76, 1.51) if (i+j) % 2 else uniform(1.92, 2.42)
                    blade(c, px, py, angle, uniform(9, 23), uniform(1.2, 3.4),
                          gauss(0, 2), tone, opacity)


def garden(c):
    # Plaster garden wall behind the terrace.
    a, b = (1289, 492), (1506, 554)
    wash(c, [a, b, drop(b, 71), drop(a, 93)], 174)
    for i in range(9):
        p = mixpoint(a, b, i/8)
        line(c, [p, drop(p, 87)], 42, 4.3)
    bands(c, [a, b], [(3, 18, 17), (6, 156, 1.36), (-7, 69, 4), (65, 28, 4)])
    for i in range(62):
        x, y = mixpoint(a, b, i/61)
        line(c, [(x, y-9), (x-5, y+3)], 168, uniform(.4, 1.2))
    masonry(c, (1296, 559), (1508, 620), 84, 7, 103, 11)
    bamboo(c, 1468, 617, 78, 155, 13, .19, 24)
    black_pine(c, [
        ([(1370, 625, 14), (1409, 571, 10), (1395, 528, 9), (1419, 480, 7),
          (1383, 431, 6), (1378, 400, 4), (1346, 370, 3), (1310, 369, .1)], (48, 16, .07)),
        ([(1405, 570, 7), (1378, 555, 5), (1335, 563, 4), (1318, 549, .1)], (39, 11, .11)),
        ([(1399, 511, 6), (1431, 488, 5), (1446, 455, 4), (1492, 450, .4)], (38, 14, .04)),
        ([(1407, 474, 6), (1423, 432, 5), (1411, 381, 4), (1433, 358, .3)], (46, 19, -.12)),
        ([(1421, 434, 4), (1444, 422, 3), (1448, 401, 1.6), (1485, 396, .14)], (34, 12, -.12)),
        ([(1388, 437, 5), (1370, 441, 3), (1355, 425, .15)], (29, 11, .13)),
        ([(1372, 414, 4), (1342, 414, 2), (1325, 403, .1)], (28, 12, .04)),
        ([(1379, 410, 4), (1395, 369, 3), (1373, 338, 2), (1337, 329, .18)], (48, 19, .12)),
    ])


def clocktower():
    start(1867)
    c = brush((W, H), S)
    spur(c, [(668, 626), (787, 531), (883, 517), (1020, 548), (1146, 540),
             (1320, 473), (1428, 525), (1569, 624)], 638, 105, 9, 2.2)
    for x, y, w, h in [(751, 567, 168, 92), (878, 512, 181, 149), (1014, 561, 97, 197),
                       (1333, 513, 117, 219), (1415, 541, 162, 153), (1517, 596, 86, 99)]:
        grove(c, x, y, w, h, 82)
    scene = atmosphere(image(c), 536, 83, .74)
    scene.putalpha(scene.getchannel("A").point(lambda p: p*.76))
    start(1887)
    c = brush((W, H), S)
    garden(c)
    scene.alpha_composite(atmosphere(image(c), 542, 38, .53))
    c = brush((W, H), S)
    seawall(c)
    timekeeper(c)
    causeway(c)
    toro(c, 1076, 587, .81)
    toro(c, 1237, 591, .81)
    scene.alpha_composite(atmosphere(image(c), 565, 31, .19))
    start(1912)
    c = brush((W, H), S)
    c.translate(-21, 0)
    willow(c)
    scene.alpha_composite(atmosphere(image(c), 502, 53, .45))
    c = brush((W, H), S)
    strand(c, [(726, 98, 33), (828, 135, 53), (919, 70, 20), (1004, 72, 19),
               (1242, 103, 28), (1356, 124, 62), (1448, 118, 44), (1517, 91, 19)])
    scene.alpha_composite(atmosphere(image(c), 611, 19, .24))
    print_plate("clocktower", scene)


if __name__ == "__main__":
    plates = {"college": college, "clocktower": clocktower}
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("plate", nargs="?", choices=plates, help="default: both, in sequence")
    name = parser.parse_args().plate
    for draw in [plates[name]] if name else plates.values():
        draw()
