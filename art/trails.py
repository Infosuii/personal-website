"""Three places on the lake. Pass arena, riders or pass to reprint just one."""
from math import atan2, cos, pi, sin
from random import choice, gauss, randint, random, uniform
from sys import argv

import numpy as np
from scipy.interpolate import CubicSpline

import gorge
import ink
from ink import (
    H, RED, RICE, S, W, atmosphere, bristle, bush, cedar, col, dab, drop, line,
    mixpoint, poly, spur, sweep,
)
from paint import brush, clamp, image, pixels, start
from village import bands, black_pine, jetty

TIDE = 646


def sheet():
    return brush((W, H), S)


def print_shore(name, painting):
    # Let the last rocks disappear in mist before either edge of the register.
    painting = ink.give_grain(painting, 1.01, 1.42)
    x = np.arange(W*S, dtype='f') / S
    fade = clamp(np.minimum((x-627)/209, (1579-x)/190))
    painting.putalpha(pixels(np.asarray(painting.getchannel("A")) * fade**2 * (3-2*fade)))
    ink.save_plate(name, ink.reflect(painting, TIDE))


def pennon(c, x, y, pole, length, width):
    """A fork of silk. The seam stays taut; the two ends whip away separately."""
    tip = x + gauss(0, 1.4), y-pole
    line(c, [(x, y), tip], 15, max(1, .019*pole))
    dab(c, *tip, .017*pole, .023*pole, 18)
    sway = uniform(-.23, .18)

    def fold(t, v):
        air = .15*sin(7*t) - sway*t + .12*t*sin(t*11+v)
        return tip[0]-length*t, tip[1]+width*(air+.21+v*(1-.26*t))

    ts = np.linspace(0, 1, 32)
    hem = [fold(t, 1) for t in ts]
    poly(c, [fold(t, 0) for t in ts] + [fold(.69, .42)] + hem[::-1], RED)
    line(c, hem, (92, 23, 16), .76, .82)
    poly(c, [fold(.21, 0), fold(.34, .24), fold(.35, .91), fold(.25, 1)], 15, .28)
    line(c, [fold(t, .09) for t in ts[:15]], RICE, .73, .71)


def copse(c, x, y, spread, height, tone):
    for _ in range(round(spread*.26)):
        u = uniform(-1, 1)
        h = height * (1-.48*u*u) * uniform(.31, 1.1)
        cedar(c, x+spread*u*.5, y+gauss(0, 7), h, uniform(tone*.44, tone))


def rubble(c, coast, beds):
    """Broken toes of rock, rambling brush and a few roots in the water."""
    for x, y, w, h in beds:
        for _ in range(round(w*.31)):
            u = uniform(-.55, .55)
            bush(c, x+u*w, y-h*uniform(.29, 1.12)*(1-2*u*u),
                 uniform(3, min(h*.52, 19)), uniform(14, 93))
        gorge.stone(c, x, y, w, h*.64, uniform(32, 85))
        for _ in range(16):
            u = uniform(-.58, .58)
            gorge.stone(c, x+w*u, y+gauss(0, 2.7), w*uniform(.075, .44),
                        h*uniform(.075, .52), uniform(16, 108))
    for lo, hi in coast:
        for _ in range(round((hi-lo)*.18)):
            w = uniform(3, 35)
            gorge.stone(c, uniform(lo, hi), gauss(TIDE-2, 1.7), w,
                        w*uniform(.1, .52), uniform(19, 91))
        for _ in range(round((hi-lo)*1.4)):
            dab(c, uniform(lo, hi), gauss(TIDE-1, 3.1), uniform(1, 22),
                uniform(.14, 1.27), choice([12, 32, 67, 129, 213, RICE]),
                uniform(.18, .8), gauss(0, .013))


def masonry(c, boundary, unit, shade):
    """Fit broken, light-edged courses inside an irregular outline."""
    c.save()
    for p in boundary:
        c.line_to(*p)
    c.close_path()
    col(c, 22)
    c.fill_preserve()
    c.clip()
    xs, ys = zip(*boundary)
    y = min(ys)
    while y < max(ys):
        h = unit * uniform(.72, 1.28)
        x = min(xs) - unit*random()
        while x < max(xs):
            w = h*uniform(1.12, 2.86)
            z = uniform(.05, .24)*h
            face = [(x+.4, y+z), (x+z, y+.5), (x+w-1, y+.2), (x+w, y+h-z),
                    (x+w-z, y+h-.4), (x+z, y+h), (x+.5, y+h-z)]
            tone = max(32, gauss(shade, 23))
            poly(c, gorge.split(face, .054), tone)
            line(c, face[:3], 220, uniform(.38, 1.3), .65)
            poly(c, [face[3], face[4], face[5], (x+w*.72, y+h*.57)], 17, .34)
            for _ in range(round(w)):
                u, v = x+w*random(), y+h*random()
                dab(c, u, v, uniform(.2, .48)*h, uniform(.14, 1.74),
                    choice([20, 33, 59, 198, 226]), uniform(.07, .45), gauss(-.3, .38))
            x += w
        y += h
    c.restore()


# The grandstand ---------------------------------------------------------------

def pavilion(c, x, y, breadth, angle, main=False):
    """Open timber bays and deep, upturned eaves above the spectators."""
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(breadth/300, abs(breadth)/300)
    a, b, d = (-128, -7), (84, 0), (134, -17)
    for p, q, tint in [(a, b, 207), (b, d, 116)]:
        # Trusses under the projecting galleries.
        poly(c, [p, q, drop(q, 44), drop(p, 44)], tint*.44)
        for k in range(11):
            s = mixpoint(p, q, k/10)
            line(c, [s, drop(s, 44)], 23, 5)
            line(c, [s, (s[0]-9, s[1]+18)], 179, 1.88)
        bands(c, [p, q], [(8, 192, 2), (12, 16, 4), (20, 14, 3)])
        poly(c, [p, q, drop(q, -49), drop(p, -49)], tint)
        n = round((q[0]-p[0])/21)
        for j in range(n):
            u, v = [mixpoint(p, q, (j+t)/n) for t in (.17, .83)]
            poly(c, [drop(u, -8), drop(v, -8), drop(v, -36), drop(u, -36)], 19)
            for k in range(6):
                o = mixpoint(u, v, k/5)
                if j % 3:
                    line(c, [drop(o, -9), drop(o, -32)], tint, 1.81)
                else:
                    dab(c, *drop(o, -uniform(10, 15)), 2, 2.4, choice([18, 148, 196]))
            line(c, [u, drop(u, -48)], 16, 4)
            up = drop(u, -25)
            for side in (-1, 1):
                line(c, [up, (up[0]+side*11, up[1]-14)], 19, 3.1)
        for i in range(n*4+1):
            foot = mixpoint(p, q, i/(n*4))
            line(c, [foot, drop(foot, -12)], 23, 1.92)
        bands(c, [p, q], [(0, 14, 6), (-3, 145, 1.1), (-11, 21, 4),
                          (-29, 27, 2), (-37, 19, 8), (-39, 156, 1.4)])
    ridge = (-83, -97), (89, -93)
    ink.roof(c, (-151, -65), (89, -50), (152, -73), *ridge, 45)
    if main:
        ink.gable(c, -20, -52, 90, 39, .033, True)
        ink.gable(c, 115, -64, 42, 20, -.25, False)
    for (u, v), sign in zip(ridge, (-1, 1)):
        bristle(c, [(u, v, 3.7), (u+sign*5, v-8, 2.4),
                    (u+sign*4, v-16, 1.4), (u, v-20, .02)], 14)
        line(c, [(u, v), (u-sign*8, v-9), (u+sign*5, v-8)], 12, 2.5)
    c.restore()


def grandstand(c):
    # The aisles fan out towards the eaves. Interpolate around both corners,
    # not just along the sideline, so the last banks wrap around the goals.
    crown = [(663, 469), (688, 395), (749, 349), (834, 318), (954, 302), (1059, 296),
             (1174, 301), (1296, 319), (1415, 349), (1491, 390), (1532, 456), (1511, 518)]
    foot = [(713, 508), (750, 464), (802, 429), (883, 400), (968, 386), (1061, 394),
            (1166, 407), (1264, 420), (1388, 431), (1459, 444), (1475, 476), (1452, 509)]
    stations = np.linspace(0, len(crown)-1, 221)
    top, base = [CubicSpline(range(len(row)), row)(stations) for row in (crown, foot)]

    def edge(t):
        return top + t*(base-top)

    for x, y, h in [(802, 349, 76), (990, 306, 111), (1368, 350, 164), (1442, 373, 84)]:
        pennon(c, x, y, h, h*uniform(.42, .48), h*.15)
    pavilion(c, 786, 346, 112, -.32)
    pavilion(c, 934, 309, 193, -.15)
    pavilion(c, 1385, 355, -171, .31)
    pavilion(c, 1171, 294, 298, .042, True)

    poly(c, list(top) + [(1511, 608), (663, 608)], 86)
    bands(c, top, [(-1, 19, 7), (-3, 201, 1.65)])
    for a, b in [(.02, .43), (.58, 1)]:
        for j in range(6):
            t = a+(b-a)*j/6
            back, step = edge(t), edge(t+(b-a)/6)
            poly(c, [*back, *step[::-1]], choice([98, 117, 153]))
            bands(c, step, [(1, 16, 3.2), (-1.4, 206, 1.3)])
            for i in range(1, len(step)):
                if i % 16 < 2 or random() < .14:
                    continue
                x, y = mixpoint(step[i-1], step[i], random())
                y -= uniform(3.2, 6.4)
                shade = choice([15, 22, 31, 46, 78, 184, 219])
                dab(c, x, y+2.6, 2.98, 3.28, shade, .94, gauss(0, .26))
                dab(c, x+gauss(0, .4), y-1.3, 1.98, 2.13, 17)
                if random() < .21:
                    line(c, [(x, y+4), (x-uniform(-4, 4), y-uniform(3, 6))], shade, 1.2)
                if random() < .31:
                    dab(c, x-.8, y-2, 1.33, .76, 233)
        for i in range(16, 220, 16):
            p, q = edge(a)[i], edge(b)[i]
            line(c, [p, q], 171, 8.8)
            for j in range(11):
                u, v = mixpoint(p, q, j/11)
                line(c, [(u-4, v), (u+4, v)], 28, 1.6)
            line(c, [(x+5, y) for x, y in (p, q)], 23, 1.84)
    # Open concourse, handrail, occasional small signal pennants.
    for h in (.56, 1.05):
        path = edge(h)
        bands(c, path, [(-3, 29, 9), (-9, 17, 5), (-10, 198, 1.92),
                        (1, 14, 3.5), (2.4, 223, 1.54)])
        for i, p in enumerate(path):
            line(c, [p, drop(p, -7)], choice([122, 178, 215]), 2 if i % 4 else 4.4)
            if h < 1 and i in (36, 78, 108, 147, 188):
                pennon(c, *p, uniform(25, 42), 19, 7.7)


def turf(u, v):
    """Length, then depth, of the field between the pavilions and the water."""
    far = mixpoint((981, 399), (1431, 453), u)
    near = mixpoint((754, 492), (1218, 610), u)
    return mixpoint(far, near, v)


def field(c):
    # Packed earth and a group of attendants on the end walk.
    for _ in range(1900):
        u, v = uniform(-.19, 1.19), uniform(.05, 1.06)
        dab(c, *turf(u, v), uniform(1.6, 14), uniform(.18, 1.46), choice([12, 24, 136, 201]),
            uniform(.09, .36), gauss(0, .13))
    for offset, shade, w in [(.071, 58, 6), (.067, 210, 1.8), (.083, 23, 1.4)]:
        line(c, [turf(1+offset, .02), turf(1+offset, 1)], shade, w)
    for v in (.24, .29, .64, .71, .78, .88):
        x, y = turf(1.094, v)
        dab(c, x, y, 6, 1.5, 14, .57)
        dab(c, x, y-20, 2.67, 3, 16)
        poly(c, [(x-3, y), (x-4, y-15), (x-2, y-18), (x+3, y-17), (x+5, y)], 17)
        line(c, [(x-2, y-13), (x+3, y-10)], 176, 1.12)
    for pad, shade in [(.063, 126), (.043, 193), (.02, 132), (0, 175)]:
        poly(c, [turf(-pad*.54, -pad), turf(1+pad*.54, -pad),
                 turf(1+pad*.54, 1+pad), turf(-pad*.54, 1+pad)], shade)
    for i in range(12):
        shade = 79 if i in (0, 11) else 170 + (i % 2)*16
        poly(c, [turf(i/12, 0), turf((i+1)/12, 0),
                 turf((i+1)/12, 1), turf(i/12, 1)], shade)
    for _ in range(2600):
        u, v = random(), random()
        dab(c, *turf(u, v), uniform(1, 16), uniform(.14, 2),
            choice([16, 61, 149, 216, RICE]), uniform(.06, .32), gauss(.14, .09))
    for i in range(13):
        line(c, [turf(i/12, 0), turf(i/12, 1)], RICE, 2.76 if i in (1, 6, 11) else 1.73)
    for v in (0, 1):
        line(c, [turf(0, v), turf(1, v)], RICE, 3.4)
        for i in range(10, 111):
            for inset in (.03, .42):
                t = v+(1-2*v)*inset
                line(c, [turf(i/120, t), turf(i/120, t+(1-2*v)*.019)], RICE, 1.36)


def upright(c, x, y, scale, slope):
    """A padded gooseneck, crossbar and two tall standards with wind ribbons."""
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    for _ in range(23):
        r = uniform(0, 42)
        dab(c, r, r*.28+gauss(0, 1.5), uniform(1, 9), uniform(.18, 1.2),
            12, .24*(1-r/43), .21)
    ends = (-37, -48+37*slope), (37, -48-37*slope)
    frame = [drop(ends[0], -81), *ends, drop(ends[1], -81)]
    stem = [(0, 0), (0, -33), (2, -41), (6, -45), (8, -48-8*slope)]
    for tint, w in [(RICE, 8.1), (13, 5.1)]:
        line(c, frame, tint, w)
        line(c, stem, tint, w+1.6)
    for a in ends:
        u, v = a
        line(c, [(u-1.8, v-81), (u-1.8, v-1)], 163, .85)
        bristle(c, [(u, v-80, 2.36), (u-7, v-81, 2.1),
                    (u-16, v-78, 1.4), (u-24, v-80, .05)], RED)
    line(c, [(0, -1), (0, -23)], 14, 11)
    line(c, [(-3, -3), (-3, -21)], 191, 1.55)
    line(c, [(-4, -17), (4, -16)], RED, 4)
    c.restore()


def player(c, x, y, scale, pose, home):
    c.save()
    c.translate(x, y)
    c.scale(scale, abs(scale))
    dab(c, -3, 0, 12, 2.1, 18, .45)
    for _ in range(9):
        dab(c, gauss(-7, 7), gauss(0, 1.3), uniform(.6, 6.4), .47, 26, .55)
    throwing = pose == "pass"
    rushing = pose == "rush"
    jersey = RED if home else 15
    if throwing:
        legs = [((-8, -11), (-14, -1)), ((9, -13), (12, -1))]
        arms = [((12, -31), (15, -38)), ((-12, -33), (-11, -43))]
        dx, dy = 0, -32
        dab(c, -12, -44, 6.7, 3.8, 16, 1, -.42)
        line(c, [(-15, -43), (-11, -45)], 195, 1.12)
    elif rushing:
        legs = [((-8, -9), (-19, -2)), ((10, -12), (7, -1))]
        arms = [((13, -28), (19, -31)), ((12, -19), (22, -23))]
        dx, dy = 7, -26
    else:
        legs = [((-6, -9), (-19, -15)), ((11, -13), (15, -1))]
        arms = [((10, -21), (18, -28)), ((-9, -25), (-14, -15))]
        if pose == "spring":
            legs = [((13, -19), (11, -7)), ((-8, -9), (-17, -1))]
            arms.reverse()
        dx, dy = 4, -31
    for knee, heel in legs:
        line(c, [(0, -18), knee], 19, 6.6)
        line(c, [knee, heel], 17, 4)
        line(c, [heel, (heel[0]+4, heel[1]+.2)], 12, 3)
        line(c, [knee, mixpoint(knee, heel, .38)], 215, 2.95)
    for i, (elbow, wrist) in enumerate(arms):
        shoulder = dx+3-i*7, dy
        line(c, [shoulder, elbow, wrist], 15, 3.68)
        line(c, [shoulder, mixpoint(shoulder, elbow, .62)], jersey, 5)
        dab(c, *wrist, 2.23, 2.48, 17)
    poly(c, [(-5, -17), (dx-7, dy), (dx-4, dy-3), (dx+6, dy-2),
             (dx+7, dy+4), (4, -16)], jersey)
    line(c, [(-4, -19), (4, -18)], RICE, 1.48)
    dab(c, dx+4, dy-6, 5.4, 5, 13)
    line(c, [(dx+1, dy-8), (dx+5, dy-9)], 198, 1.46)
    line(c, [(dx+7, dy-6), (dx+11, dy-5), (dx+10, dy-2), (dx+6, dy-2)], 21, 1.23)
    c.restore()


def rush(c):
    # The pocket collapses on the passer; two receivers break into the open.
    for u, v, side, pose, home in [
        (.24, .14, -1, "run", True), (.31, .16, -1, "spring", False),
        (.61, .17, 1, "run", False), (.71, .21, -1, "rush", True),
        (.43, .28, 1, "spring", False), (.52, .31, -1, "run", True),
        (.19, .42, -1, "spring", False), (.27, .48, -1, "run", True),
        (.58, .48, -1, "rush", True), (.51, .51, 1, "rush", False),
        (.73, .51, -1, "pass", True), (.39, .61, 1, "run", False),
        (.55, .71, 1, "spring", False), (.64, .74, -1, "run", True),
        (.82, .77, 1, "run", False), (.32, .86, -1, "spring", True),
        (.21, .89, -1, "run", False),
    ]:
        player(c, *turf(u, v), side*(.53+.24*u+.33*v), pose, home)
    upright(c, *turf(0, .5), .83, .31)
    upright(c, *turf(1, .5), 1.08, .46)


def parapet(c):
    lip = [(704, 491), (764, 515), (853, 542), (1015, 581), (1159, 612),
           (1220, 621), (1280, 619), (1363, 597), (1487, 524)]
    path = CubicSpline(range(len(lip)), lip)(np.linspace(0, len(lip)-1, 281))
    masonry(c, [*path, (1487, 642), (704, 642)], 7.2, 94)
    bands(c, path, [(3, 17, 8), (6, 156, 1.5), (-2, 21, 2.6), (-9, 28, 2.4)])
    for i, p in enumerate(path):
        line(c, [p, drop(p, -10)], 16, 2.7 if i % 5 == 0 else 1.29)
    for x, y, w in [(860, 584, 84), (1372, 601, 74)]:
        ink.keep(c, x, y, w, 1)
    copse(c, 734, 618, 123, 185, 81)
    copse(c, 1468, 626, 132, 193, 62)
    gorge.pine(c, 793, 562, 1.14, 1.84, 15)
    gorge.pine(c, 1425, 578, -1.14, 2.16, 12)


def landing(c):
    # A wicket in the quay wall, with stone steps down to the lake.
    jetty(c, 949, 1067, 632)
    poly(c, [(964, 621), (1001, 623), (1031, 630), (980, 629)], 146)
    for i in range(6):
        line(c, [(966+i*3, 615+i*2.6), (1001+i*5, 617+i*2.6)], 20, 1.78)
    poly(c, [(964, 617), (964, 591), (1006, 591), (1006, 619)], 19)
    for x in (966, 971, 998, 1003):
        line(c, [(x, 617), (x, 592)], 201, 2)
    ink.keep(c, 985, 600, 86, 1)
    for x in (771, 911, 1065, 1354, 1492):
        for _ in range(68):
            u = gauss(x, 13)
            gorge.blade(c, u, 641, gauss(-1.82, .53), uniform(6, 37), uniform(.4, 3.3),
                        gauss(-2, 3), uniform(11, 62), uniform(.42, .92))


def arena():
    start(3162)
    c = sheet()
    spur(c, [(639, 622), (730, 395), (842, 363), (1130, 392), (1410, 369),
             (1510, 507), (1560, 627)], 636, 119, 12, 2)
    for x, y, w, h in [(727, 498, 134, 190), (821, 391, 144, 117),
                       (995, 355, 133, 103), (1331, 391, 176, 142), (1456, 437, 174, 168)]:
        copse(c, x, y, w, h, 119)
    scene = atmosphere(image(c), 368, 102, .59)
    scene.putalpha(scene.getchannel("A").point(lambda p: p*.76))

    c = sheet()
    grandstand(c)
    scene.alpha_composite(atmosphere(image(c), 434, 64, .42))
    gorge.spray(scene, [(855, 379, 106, 47, .44), (1371, 435, 172, 53, .42)])
    start(1131)
    c = sheet()
    field(c)
    rush(c)
    parapet(c)
    scene.alpha_composite(atmosphere(image(c), 582, 36, .23))
    gorge.spray(scene, [(771, 534, 104, 21, .45), (1413, 566, 139, 26, .54)])
    start(404)
    c = sheet()
    rubble(c, [(638, 1557)], [(712, 641, 83, 65), (792, 637, 148, 99),
           (903, 639, 104, 47), (1104, 642, 72, 28), (1281, 641, 113, 23),
           (1370, 641, 112, 41), (1464, 638, 171, 103)])
    landing(c)
    scene.alpha_composite(image(c))
    return scene


# The old stone crossing ------------------------------------------------------

def deck(x):
    d = x-1122
    return 381 + .00104*d*d + 1.14e-9*d**4 + .023*d


def arc(c, x, y, r, tint, weight, begin=0, end=2*pi, opacity=1):
    col(c, tint, opacity)
    c.set_line_width(weight)
    c.arc(x, y, r, begin, end)
    c.stroke()


def cycle_wheel(c, x):
    y, r = -27, 27
    for i in range(22):
        a = pi*i/11
        line(c, [(x, y), (x+r*cos(a), y+r*sin(a))], 14, uniform(.42, .83), .69)
    arc(c, x, y, r-3.6, 19, 1.26)
    arc(c, x, y, r-1, 9, 3.47)
    for _ in range(16):
        a = uniform(0, 2*pi)
        arc(c, x, y, r-uniform(.1, 2.2), 206, .62, a, a+uniform(.08, .57), .76)
    dab(c, x, y, 3.65, 3.65, 11)


def cyclist(c, x, scale, lead):
    # Set the bicycle on the chord between the wheel contacts, not the tangent.
    left, right = deck(x-40*scale), deck(x+40*scale)
    c.save()
    c.translate(x, (left+right)*.5)
    c.rotate(atan2(right-left, 80*scale))
    c.scale(scale, scale)
    for _ in range(97):
        u = uniform(-59, 54)
        dab(c, u, gauss(.8, .96), random()*11+.1, uniform(.14, 1.42), 18, uniform(.11, .61))
    for u in (-40, 40):
        cycle_wheel(c, u)

    pedal = -7, -23
    seat = -16, -57
    bars = 26, -59
    rear = -40, -27
    for path, w in [([seat, rear, pedal], 2.41), ([bars, seat], 3.18),
                    ([(-19, -68), pedal, (29, -50)], 3.84),
                    ([(40, -27), (35, -34), (29, -50), (25, -64), (36, -66)], 3.28),
                    ([(36, -66), (40, -62), (40, -57), (35, -55)], 2.63),
                    ([(-27, -67), (-9, -68)], 4.2)]:
        line(c, path, 12, w)
    arc(c, *pedal, 7.1, 18, 1.97)
    line(c, [(-41, -30), (-7, -30), (-7, -16), (-41, -23)], 17, 1.15)
    line(c, [(-15, -56), (24, -58)], 171, .85)
    line(c, [(-5, -24), (29, -49)], 174, .79)
    if lead:
        # A little camera just ahead of the drops.
        line(c, [(35, -67), (43, -72)], 17, 2.2)
        poly(c, [(39, -76), (48, -76), (48, -69), (39, -69)], 15)
        line(c, [(46, -75), (46, -72)], 189, 1)
    else:
        # Roll of cloth strapped to the rear rack.
        line(c, [rear, (-50, -58), (-29, -58), rear], 15, 1.63)
        dab(c, -41, -62, 12.5, 4.7, RED)
        for u in (-46, -37):
            line(c, [(u, -57), (u, -66)], 17, 2)

    # One knee is at the top of the stroke, the other drives the crank down.
    knees = [((-6, -43), (-14, -13)), ((11, -61), (0, -33))]
    for i, ((u, v), (px, py)) in enumerate(knees if lead else reversed(knees)):
        shade = 31 if not i else 10
        line(c, [pedal, (px, py)], 16, 2.52)
        bristle(c, [(-18, -71, 7.47), ((u-18)*.5, (v-71)*.5, 6.6), (u, v, 4.45)],
                shade, dry=.069)
        dab(c, u, v, 4, 4.43, shade)
        bristle(c, [(u, v, 3.94), (u*.57+px*.43, v*.57+py*.43, 3.86),
                    (px-3, py-3, 2.16)], shade, dry=.08)
        line(c, [(px-6, py-5), (px-3, py-2), (px+4, py)], shade, 5.26)
        line(c, [(px-5, py-1), (px+5, py+1)], 194, .97)
        if i:
            line(c, [(u-3, v+2), (u+2, v+4)], 157, 1.14)
    dab(c, -17, -72, 10, 8.48, 11)

    # Rounded back, low helmet, elbows bent into the wind.
    sx, sy = (14, -94) if lead else (6, -100)
    bristle(c, [(-21, -69, 6.72), (-11, -83, 10.36),
                (sx-5, sy, 10.12), (sx+6, sy, 4.3)], 12, dry=.078)
    dab(c, sx, sy, 8.49, 9.12, 12)
    line(c, [(sx, sy), (sx+11, sy-6)], 13, 9)
    for u, v, w in [(27, -82, 37), (13, -76, 34)]:
        line(c, [(sx, sy), (u, v), (w, -66)], 13, 5.78)
        line(c, [(sx, sy), mixpoint((sx, sy), (u, v), .61)], 12, 9.52)
        dab(c, w, -65, 4.64, 3.66, 11)
    line(c, [(sx-5, sy+2), (11, -76), (28, -67)], 139, 1.16)
    hx, hy = sx+14, sy-10
    dab(c, hx, hy, 8.71, 10.02, 13, 1, .4)
    poly(c, [(hx+6, hy-1), (hx+11, hy+6), (hx+7, hy+6), (hx+5, hy+11), (hx, hy+8)], 12)
    dab(c, hx, hy-4, 12.3, 8.6, 8, 1, .31)
    line(c, [(hx-10, hy-5), (hx+3, hy-2), (hx+13, hy+2)], 10, 3.42)
    for d in (-1, 3):
        line(c, sweep((hx-8+d, hy-10+d), (hx+6, hy-6+d), -1.54), 165, 1.32)
    if lead:
        line(c, [(-22, -76), (-16, -84), (-6, -91), (1, -93)], 91, 1.55)
        bristle(c, [(-16, -76, 2.91), (-25, -78, 1.53), (-35, -74, .01)], 16)
        bristle(c, [(hx-4, hy+6, 3.65), (hx-19, hy, 3.74), (hx-42, hy-8, 3.12),
                    (hx-64, hy-2, 2.37), (hx-78, hy-6, .01)], RED)
        bristle(c, [(hx-25, hy-4, 1.92), (hx-44, hy+2, 1.43), (hx-65, hy, .05)], RED)
        line(c, [(hx-6, hy+5), (hx-20, hy-1), (hx-27, hy-5)], (104, 22, 13), 1.6)
    else:
        poly(c, [(-25, -81), (-18, -99), (-8, -107), (-3, -103), (-13, -87)], 15)
        line(c, [(-20, -86), (-14, -98), (-4, -103)], 136, 1.35)
    c.restore()


def vault(span, t, d=0):
    x, y, rx, ry, _ = span
    return x-(rx+d)*cos(pi*t), y-(ry+d)*sin(pi*t)


def voussoirs(c, span):
    # Cut a ring of tapering stones perpendicular to the soffit.
    thickness = span[4]
    n = round(3.8*span[2]/thickness)
    ts = np.linspace(0, 1, 111)
    for d, value, w in [(thickness, 13, 4), (thickness+2, 184, 1.72), (0, 15, 5.4)]:
        line(c, [vault(span, t, d) for t in ts], value, w)
    for i in range(n):
        a = vault(span, i/n)
        b = vault(span, (i+1)/n)
        u = vault(span, i/n, thickness)
        v = vault(span, (i+1)/n, thickness)
        poly(c, [a, u, v, b], uniform(60, 151))
        line(c, [a, u, v], 21, uniform(1.35, 2.41))
        for _ in range(69):
            p = random()
            q = random()
            foot = mixpoint(a, b, p)
            head = mixpoint(u, v, p)
            line(c, [mixpoint(foot, head, q), mixpoint(foot, head, q*random())],
                 choice([11, 23, 55, 212, 224]), uniform(.33, 2.75), uniform(.05, .47))
        line(c, [mixpoint(a, b, .09), mixpoint(u, v, .09)], 187, 1.3, .88)
        line(c, [a, b], 195, uniform(.47, 2.2), .72)
    for i in range(90):
        x, y = vault(span, random(), thickness+3)
        if random() < .16:
            bush(c, x, y, uniform(1, 5), uniform(13, 47))
        else:
            dab(c, x, y, uniform(.7, 3.33), uniform(.3, 1.37), 12, uniform(.41, .82))


def ivy(c, x, y, length):
    for i in range(12):
        u = gauss(x, 12)
        n = randint(4, 17)
        thread = [(u+gauss(-j*.72, 2), y+j*length/17) for j in range(n)]
        line(c, thread, 16, uniform(.49, 1.35))
        for j, p in enumerate(thread):
            r = 1.5+4*(1-j/n)
            dab(c, *p, r, r*.54, uniform(13, 65), .94, uniform(-1, 1))
    bush(c, x, y, 16, 21)


def crossing(c):
    spans = [(839, 642, 62, 106, 14), (1123, 644, 173, 208, 26), (1391, 640, 46, 103, 13)]
    rim = [(x, deck(x)) for x in range(717, 1502, 2)]
    inner = [(712, 642)]
    for span in spans:
        inner.extend(vault(span, t) for t in np.linspace(0, 1, 161))
    inner.append((1510, 641))
    # The width of the underside shows at the left spring of each arch.
    back = [(x+15, min(646, y+16)) for x, y in inner]
    poly(c, rim+back[::-1], 15)
    for p, q in zip(inner, back):
        line(c, [p, q], choice([13, 18, 46, 82]), uniform(.38, 2.66), .68)
    line(c, back, 14, 3)
    masonry(c, rim+inner[::-1], 11.24, 118)
    for span in spans:
        voussoirs(c, span)

    c.save()
    for p in rim+inner[::-1]:
        c.line_to(*p)
    c.close_path()
    c.clip()
    for _ in range(355):
        x = uniform(742, 1490)
        h = uniform(6, min(77, 631-deck(x)))
        gorge.axe(c, x, deck(x)+6, uniform(1.42, 11), h, -.07, 11, uniform(.09, .37))
    c.restore()
    bands(c, rim, [(10, 16, 8), (11, 170, 1.2), (3, 154, 6), (0, 20, 2.83),
                   (-2, RICE, 2.1), (-4, 26, 1.2)])
    for i, p in enumerate(rim[::6]):
        line(c, [p, drop(p, 9)], 18, 1.79)
        if i % 2:
            line(c, [p, drop(p, -3)], 83, 2.23)
    for lo, hi in [(748, 904), (1377, 1487)]:
        rail = [(x, deck(x)) for x in range(lo, hi, 2)]
        for p in rail[::4]:
            line(c, [p, drop(p, -21)], 47, 4.74)
        bands(c, rail, [(-20, 21, 6.2), (-22, 198, 1.8), (-10, 21, 3.18)])
        for p in rail[::16]:
            line(c, [p, drop(p, -27)], 16, 8)
            line(c, [p, drop(p, -27)], 122, 5)
            dab(c, *drop(p, -30), 5, 5.5, 21)
    for x, h in [(791, 45), (881, 59), (954, 92), (1005, 22), (1284, 104), (1411, 44)]:
        ivy(c, x, deck(x)+12, h)


def lantern(c, x, y, scale):
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    poly(c, [(-17, 1), (-12, -7), (-6, -10), (-5, -32), (-14, -40),
             (14, -40), (6, -32), (6, -9), (14, -5), (18, 1)], 17)
    line(c, [(-3, -9), (-2, -31)], 137, 3.6)
    poly(c, [(-11, -38), (-10, -56), (10, -56), (11, -38)], 14)
    for u in (-5, 3):
        line(c, [(u, -42), (u, -51)], RICE, 4.6)
    poly(c, [(-20, -54), (-7, -61), (0, -68), (10, -60), (20, -54)], 29)
    bands(c, sweep((-19, -55), (19, -55), 1.7), [(0, 13, 4.2), (-2, 196, 1.34)])
    dab(c, 0, -68, 4, 6, 16)
    c.restore()


def watch_pine(c):
    # Branches stretch across the empty sky above the riders.
    black_pine(c, [
        ([(747, 558, 21), (788, 481, 15), (781, 426, 12), (820, 378, 11),
          (804, 338, 8), (848, 301, 6), (848, 265, 5), (898, 228, 3), (943, 218, .3)], (61, 29, -.09)),
        ([(897, 229, 3), (936, 242, 2), (968, 232, 1.3), (1003, 234, .2)], (45, 19, .07)),
        ([(850, 266, 5), (829, 242, 4), (806, 237, 2), (790, 220, .1)], (50, 20, .09)),
        ([(805, 237, 3), (825, 217, 1.8), (861, 208, .1)], (48, 23, -.03)),
        ([(806, 339, 6), (776, 296, 4.2), (746, 298, 2), (705, 284, .2)], (52, 22, -.11)),
        ([(775, 296, 4), (787, 276, 3), (775, 263, .3)], (47, 18, .12)),
        ([(845, 305, 5.7), (862, 291, 3), (897, 299, 2), (923, 284, .2)], (41, 23, .04)),
        ([(862, 293, 3), (881, 261, 2), (911, 262, .2)], (31, 14, -.15)),
        ([(816, 386, 6), (848, 381, 3.3), (855, 348, 1.62), (876, 334, .1)], (44, 18, -.14)),
        ([(796, 408, 8), (755, 397, 6), (734, 361, 4), (705, 367, 2), (660, 357, .1)], (60, 21, .12)),
        ([(737, 368, 4), (744, 341, 3), (762, 329, .2)], (34, 18, -.19)),
        ([(763, 398, 3), (740, 402, 2), (712, 401, .1)], (36, 13, .04)),
        ([(790, 479, 5.3), (824, 466, 4.2), (835, 420, 2), (815, 398, .1)], (40, 15, .07)),
    ])
    for shoot in [
        [(790, 472, 3), (805, 451, 2.3), (803, 427, 1.2), (795, 420, .06)],
        [(797, 408, 4), (795, 390, 2.9), (799, 378, .99), (791, 362, .07)],
        [(821, 379, 3), (830, 361, 1.4), (830, 344, .12)],
        [(847, 293, 3), (838, 264, 1.82), (825, 260, .32)],
        [(740, 364, 4), (717, 373, 1.18), (699, 381, .18)],
    ]:
        bristle(c, shoot, 21, dry=.29)
        line(c, [(x+2, y) for x, y, _ in shoot], 160, 1.15, .68)


def shrine(c):
    spur(c, [(1280, 582), (1305, 476), (1351, 453), (1409, 418), (1491, 445),
             (1541, 531), (1562, 606)], 633, 93, 11, 2)
    for x, y, w, h in [(1342, 442, 83, 108), (1451, 432, 127, 158), (1510, 495, 98, 157)]:
        copse(c, x, y, w, h, 96)
    black_pine(c, [
        ([(1495, 414, 12), (1457, 341, 9), (1394, 327, 7), (1378, 285, 5),
          (1336, 279, 3.4), (1325, 273, 1.8), (1309, 263, .2)], (32, 14, -.12)),
        ([(1336, 279, 4), (1331, 247, 3), (1351, 233, .1)], (59, 25, .09)),
        ([(1394, 337, 5), (1424, 298, 3), (1418, 271, .2)], (42, 19, .14)),
        ([(1381, 320, 4), (1352, 329, 3), (1332, 308, .2)], (39, 17, -.04)),
        ([(1378, 287, 4), (1405, 269, 3), (1403, 242, .1)], (38, 20, .16)),
    ])
    ink.face(c, (1359, 441), (1440, 447), 47, True, 1, False)
    ink.face(c, (1440, 447), (1478, 437), 47, False, 1, False)
    pavilion(c, 1421, 394, 147, .028, True)
    ink.keep(c, 1479, 474, 104, 1, True)
    ink.keep(c, 1379, 457, 74, 1)


def warning(c):
    # A rockfall at the broken balustrade. Silk tied across the missing stones.
    for _ in range(22):
        x = gauss(1326, 13)
        gorge.stone(c, x, deck(x)-1, uniform(5, 18), uniform(5, 18), uniform(43, 105))
    gorge.stone(c, 1332, deck(1332)-1, 27, 29, 73)
    pennon(c, 935, deck(935), 71, 33, 14)
    a, b = 1317, 1363
    pennon(c, a, deck(a), 88, 34, 16)
    pennon(c, b, deck(b), 64, 27, 11)
    tie = sweep((a, deck(a)-40), (b, deck(b)-34), 8)
    line(c, tie, 26, 1.4)
    for x, y in tie[4::6]:
        poly(c, [(x-4, y-3), (x, y-2), (x-4, y+9), (x-10, y+7)], RED)
    crack = gorge.split([(1326, 436), (1321, 458), (1338, 468), (1329, 512), (1311, 531)])
    line(c, [(x-2, y) for x, y in crack], 189, 1.4)
    line(c, crack, 15, 2.11)


def riders():
    start(8104)
    c = sheet()
    for x, y, w, h in [(756, 549, 162, 190), (837, 527, 179, 165),
                       (1453, 482, 233, 231), (1496, 572, 149, 185)]:
        copse(c, x, y, w, h, 119)
    spur(c, [(638, 579), (757, 436), (897, 544), (1004, 638)], 640, 85, 13, 2)
    scene = atmosphere(image(c), 494, 76, .72)
    scene.putalpha(scene.getchannel("A").point(lambda p: p*.54))
    c = sheet()
    shrine(c)
    scene.alpha_composite(atmosphere(image(c), 420, 60, .43))

    start(5011)
    c = sheet()
    watch_pine(c)
    crossing(c)
    lantern(c, 789, deck(789), .88)
    lantern(c, 1429, deck(1429), 1.1)
    warning(c)
    cyclist(c, 1037, 1.01, False)
    cyclist(c, 1192, 1.12, True)
    scene.alpha_composite(atmosphere(image(c), 576, 47, .29))
    gorge.spray(scene, [(818, 544, 147, 21, .29), (1336, 572, 161, 27, .41)])

    start(880)
    c = sheet()
    copse(c, 749, 624, 136, 149, 75)
    gorge.pine(c, 1468, 604, 1.31, 1.34, 21)
    for x, y, h in [(978, 509, 46), (1238, 466, 32), (1278, 534, 58)]:
        ivy(c, x, y, h)
    rubble(c, [(642, 1036), (1203, 1554)], [(729, 641, 143, 81), (783, 640, 80, 91),
           (923, 638, 95, 66), (980, 640, 61, 29), (1315, 638, 146, 65),
           (1437, 637, 119, 77), (1502, 640, 110, 73)])
    for x in (776, 917, 937, 1265, 1314, 1450):
        for _ in range(50):
            gorge.blade(c, gauss(x, 8), 639, gauss(-1.89, .36), uniform(6, 43), uniform(.6, 2),
                        gauss(-3, 4), uniform(12, 58), uniform(.48, .96))
    scene.alpha_composite(image(c))
    return scene


# The mountain road ----------------------------------------------------------

def headwall(c):
    gorge.cliff(c, [(741, 620), (822, 433), (864, 391), (877, 331), (915, 305),
                    (943, 315), (958, 267), (989, 251), (1005, 215), (1036, 198),
                    (1054, 202), (1072, 218), (1090, 207), (1118, 219), (1143, 268),
                    (1207, 379), (1162, 615)], 104, [
        (-30, [(1031, 201), (1013, 246), (985, 264), (970, 319), (928, 372)]),
        (25, [(1038, 209), (1022, 249), (1016, 290), (993, 338)]),
        (16, [(1079, 227), (1040, 276), (1035, 315), (1009, 356)]),
        (-32, [(977, 258), (943, 341), (927, 378)]),
        (21, [(919, 305), (906, 334), (885, 367), (870, 427)]),
        (33, [(1122, 250), (1092, 296), (1100, 318), (1074, 396)]),
    ], -.37)
    gorge.moss(c, [(877, 336), (915, 303), (947, 312), (964, 265), (992, 250)], 9, 58)
    gorge.moss(c, [(996, 238), (1009, 215), (1036, 198), (1081, 218), (1115, 218)], 6, 48)
    gorge.pine(c, 978, 260, 1.06, 1.12, 19)
    gorge.grove(c, 921, 330, 67, 97, 15, -.12, 33)
    gorge.cliff(c, [(1052, 618), (1050, 419), (1121, 310), (1146, 245), (1173, 236),
                    (1198, 211), (1222, 220), (1239, 247), (1261, 247), (1283, 267),
                    (1312, 282), (1359, 314), (1377, 398), (1413, 435), (1411, 483),
                    (1465, 574), (1529, 627)], 84, [
        (-26, [(1202, 216), (1178, 267), (1175, 332), (1143, 407)]),
        (33, [(1213, 220), (1192, 302), (1201, 328), (1171, 373), (1159, 443)]),
        (-18, [(1272, 261), (1247, 318), (1228, 385), (1190, 427)]),
        (31, [(1313, 299), (1306, 368), (1267, 434), (1277, 476)]),
        (-23, [(1359, 339), (1338, 404), (1311, 430), (1296, 485)]),
        (25, [(1386, 427), (1363, 473), (1354, 517)]),
    ])
    gorge.moss(c, [(1139, 264), (1151, 241), (1198, 211), (1227, 230), (1260, 247)], 6, 43)
    gorge.moss(c, [(1351, 331), (1369, 371), (1397, 423)], 9, 55)
    gorge.pine(c, 1191, 222, -1.29, .71, 16)
    copse(c, 1144, 264, 62, 53, 65)
    copse(c, 1272, 276, 77, 47, 61)

    # A short gallery cut into the living rock at the head of the trail.
    mouth = [(1067+15*cos(a), 254+20*sin(a)) for a in np.linspace(pi, 2*pi, 31)]
    poly(c, [(1050, 275), *mouth, (1082, 264)], 16)
    line(c, mouth, 18, 7)
    line(c, [drop(p, -3) for p in mouth], 162, 2)
    for p in mouth[::3]:
        line(c, [p, mixpoint((1067, 254), p, 1.27)], 12, 2.1)
    lantern(c, 1097, 265, .38)


def switchbacks(c):
    # Survey the two verges separately. At the turns the inside line pivots
    # almost in place while the outside sweeps out over the precipice.
    inside = [(1077, 264), (1140, 275), (1221, 272), (1290, 278), (1332, 291),
              (1350, 313), (1323, 338), (1259, 352), (1160, 375), (1058, 403),
              (960, 416), (912, 430), (895, 443), (927, 457), (995, 468),
              (1110, 479), (1227, 497), (1347, 526), (1456, 587)]
    outside = [(1054, 274), (1124, 288), (1198, 289), (1254, 296), (1284, 304),
               (1293, 314), (1278, 322), (1229, 328), (1129, 339), (1021, 364),
               (914, 380), (833, 405), (800, 442), (840, 489), (916, 521),
               (1044, 550), (1173, 585), (1288, 616), (1350, 634)]
    stations = np.arange(len(inside))
    ts = np.linspace(0, stations[-1], 721)
    a, b = [CubicSpline(stations, edge)(ts) for edge in (inside, outside)]
    n = len(ts)

    def road(j, u):
        return mixpoint(a[j], b[j], u)

    # Dark cut-stone courses beneath the exposed edge of each turn.
    for edge, lo, hi in ((b, 0, 195), (a, 200, 478), (b, 477, n-1)):
        depth = hi*.038
        lip = list(edge[lo:hi])
        wall = lip + [(x, min(640, y+depth)) for x, y in lip[::-1]]
        masonry(c, wall, depth*.36, 88)
        bands(c, lip, [(depth*.84, 14, 2.6), (3, 12, 5), (1, 202, 1.44)])

    boundary = list(a)+list(b[::-1])
    poly(c, boundary, 146)
    # Each slab is a little different; leave scattered reserves of pale stone.
    i = 0
    while i < n-1:
        j = min(n-1, i+randint(3, 9))
        s = 0
        while s < 1:
            t = min(1, s+uniform(.12, .36))
            p, q, r, z = road(i, s), road(j, s), road(j, t), road(i, t)
            poly(c, gorge.split([p, q, r, z, p], .036), uniform(169, 219))
            line(c, [p, z], choice([16, 32, 134]), uniform(.35, 1.62), uniform(.24, .49))
            line(c, [z, r], 219, uniform(.39, 1.86), .83)
            s = t
        i = j
    # Abraded, differentially worn tracks with a broken edge of scree.
    for _ in range(6800):
        j = randint(0, n-1)
        u = random()
        w = .4 + (j/n)**1.64
        val = choice([28, 63, 134, 212, RICE, RICE])
        if min(u, 1-u) < .13:
            val = choice([13, 44, 62, 128, 174])
        dab(c, *road(j, u), w*uniform(.3, 8), w*uniform(.14, 1.82), val,
            uniform(.09, .39), gauss(0, .21))
    for _ in range(235):
        i = randint(0, n-21)
        j = min(n, i+randint(16, 119))
        u = gauss(choice([.25, .73]), .06)
        line(c, [road(k, u) for k in range(i, j)], choice([RICE, 103, 144, RICE]),
             uniform(.37, 3), uniform(.06, .29))

    for edge in (a, b):
        line(c, edge, 15, 1.4, .86)
        for i in range(0, n-6, 5):
            x, y = edge[i]
            if random() < .22:
                continue
            stone = edge[i:i+4]
            bands(c, stone, [(0, 21, 1.7+i*.003), (-1.4, 124, 1.64)])
            if random() < .38:
                dab(c, x, y, uniform(.8, 5), uniform(.41, 2.74), 24, uniform(.39, .98))

    # Short, uneven posts on the exposed stretches. Gaps open up for the view.
    for edge, posts in [
        (a, [140, 161, 189, 205, 226, 247, 259]),
        (a, [310, 331, 344, 361]),
        (b, [428, 446, 467, 479, 499, 521, 538]),
    ]:
        last = None
        for i, j in enumerate(posts):
            x, y = edge[j]
            h = uniform(.79, 1.2)*(5+j*.03)
            lean = gauss(0, 1.65)
            line(c, [(x, y), (x+lean, y-h)], 13, h*.29)
            line(c, [(x-h*.1, y), (x+lean-h*.1, y-h)], 162, h*.08)
            tie = x+lean, y-h*.75
            if last:
                line(c, sweep(last, tie, h*.25), 23, h*.082)
            if i in (0, 5):
                bristle(c, [(x+lean+3, y-h*.72, h*.14), (x-3, y-h*.75, h*.16),
                            (x-.8*h, y-h*.47, .1)], RED)
            last = tie


def ledges(c):
    # Rock and roots overtake the uphill side of each bend.
    gorge.cliff(c, [(843, 407), (870, 355), (898, 328), (910, 288), (939, 271),
                    (949, 294), (976, 301), (985, 327), (1020, 359), (962, 366),
                    (917, 386)], 87, [
        (24, [(941, 279), (917, 341), (882, 362), (868, 392)]),
        (-18, [(961, 297), (942, 330), (936, 366)]),
        (17, [(972, 309), (956, 348), (950, 368)]),
    ])
    gorge.moss(c, [(885, 337), (913, 290), (939, 274), (967, 297)], 8, 35)
    gorge.moss(c, [(858, 399), (902, 389), (964, 368), (1008, 360)], 7, 67)
    gorge.moss(c, [(1053, 271), (1081, 288), (1103, 290)], 4, 51)
    gorge.moss(c, [(1185, 333), (1243, 326), (1268, 316)], 4, 63)
    copse(c, 1208, 326, 71, 26, 68)
    copse(c, 1130, 271, 41, 38, 68)
    gorge.cliff(c, [(916, 451), (936, 436), (980, 418), (1012, 428), (1034, 458),
                    (1081, 473), (996, 468)], 86, [
        (-16, [(976, 419), (960, 443), (954, 457)]),
        (16, [(1010, 431), (994, 445), (992, 462)]),
    ])
    gorge.pine(c, 1017, 454, .94, .57, 15)
    gorge.moss(c, [(910, 450), (960, 458), (991, 469), (1050, 471)], 8, 71)
    for x, y, size in [(897, 388, 9), (1047, 362, 5), (1278, 326, 5),
                       (902, 450, 6), (1052, 478, 11), (1292, 512, 14)]:
        for _ in range(22):
            r = size*uniform(.14, 1)
            gorge.stone(c, gauss(x, 15), gauss(y, 2.3), 1.6*r, r, uniform(34, 154))


def tyre(c, x, y, near):
    c.save()
    c.translate(x, y)
    c.scale(1 if near else .92, 1 if near else .93)
    for k in (9, 4, 0):
        dab(c, k, -.38*k, 16, 21, 12)
    for i in range(19):
        a = 2*pi*i/19
        u, v = 16*cos(a), 20*sin(a)
        line(c, [(u, v), (u+6, v-1), (u+10, v-4)], 9, uniform(3.74, 5.23))
        if sin(a) < .24 or cos(a) > .51:
            line(c, [(u+1, v), (u+9, v-4)], uniform(64, 156), uniform(.81, 2.23))
    c.scale(.74, 1)
    arc(c, 0, 0, 15, 81, 1.62)
    dab(c, 0, 0, 10, 10, 178 if near else 102)
    for i in range(6):
        a = pi*i/3
        dab(c, 6*cos(a), 6*sin(a), 2.2, 2.66, 16, 1, a)
    dab(c, 0, 0, 3.25, 3.25, 22)
    dab(c, 0, 0, 1.45, 1.45, 196)
    for _ in range(80):
        a = uniform(0, 2*pi)
        r = uniform(7, 22)
        dab(c, r*cos(a), r*sin(a), uniform(.31, 1.51), uniform(.17, 1.35),
            choice([16, 57, 184, 214]), uniform(.24, .72))
    c.restore()


def rover(c):
    # Facing downhill, with all four independent tyres staggered in perspective.
    c.save()
    c.translate(1169, 551)
    c.rotate(.21)
    # Tracks break up behind the axle, into little fans of loose grit.
    for _ in range(520):
        t = random()
        u = -74-168*t
        v = choice([0, -22])+8*t*t
        tint = choice([16, 36, 92, 139, RICE])
        dab(c, u, v+gauss(0, 2.7), uniform(.62, 6), uniform(.29, 1.74), tint, .43*(1-t))
        if random() < .32:
            dab(c, u, v-uniform(4, 32), uniform(.24, 1.91), uniform(.18, 1.73), tint, .82*(1-t))
    for _ in range(540):
        x = uniform(-98, 81)
        y = gauss(-10-x*.11, 5.1)
        dab(c, x, y, uniform(1, 19), uniform(.26, 2.66), choice([14, 27, 53]),
            uniform(.09, .46), -.09)
    for x in (-24, 66):
        tyre(c, x, -40, False)
        line(c, [(x, -40), (x-44, -22)], 12, 6.3)
        line(c, [(x-15, -46), (x-44, -22)], 18, 4)

    # Double-deck chassis with open suspension, wiring, and a ribbed battery.
    a, b, d, e = (-72, -36), (33, -36), (76, -55), (-25, -55)
    for z in (0, -18):
        board = [drop(p, z) for p in (a, b, d, e)]
        poly(c, board, 19)
        bands(c, board[:3], [(1, 13, 5), (-.5, 150, 1.4)])
    for x in (-65, -48, -8, 28):
        line(c, [(x, -36), (x, -55)], 15, 6.35)
        line(c, [(x-2, -37), (x-2, -55)], 158, 1.46)
    poly(c, [(-69, -55), (-52, -73), (14, -73), (33, -55)], 37)
    poly(c, [(-51, -71), (-24, -82), (34, -82), (12, -71)], 112)
    poly(c, [(12, -71), (34, -82), (62, -68), (33, -55)], 68)
    line(c, [(-49, -72), (12, -72), (33, -55)], 16, 3.48)
    for i in range(8):
        x = i*6-43
        line(c, [(x, -68), (x-3, -60)], 146, 2.19)
    for z in (-6, -13):
        line(c, [drop(b, z), drop(d, z)], 18, 7)
    for x in (40, 65):
        y = -.43*(x-33)-46
        dab(c, x, y, 5, 6.42, RICE)
        dab(c, x+1, y, 3, 4, 21)
    line(c, [(34, -33), (80, -53)], 14, 6.11)
    line(c, [(36, -34), (79, -53)], 196, 1.62)
    for _ in range(150):
        u = uniform(-51, 40)
        v = uniform(-67, -55)
        line(c, [(u, v), (u+uniform(1, 5), v+2)], choice([13, 22, 64, 179]),
             uniform(.34, 1.52), uniform(.12, .48))
    for x in (-38, -32, -7, 3, 8):
        dab(c, x, -50, 1.36, 1.24, RICE)
    bristle(c, [(-42, -59, 1.62), (-17, -58, 1.41), (-5, -43, 1.18), (8, -55, .88)], RED)
    for x in (-70, 20):
        tyre(c, x, -22, True)
        arch = [(x-21, -32), (x-13, -46), (x+13, -46), (x+23, -35)]
        line(c, arch, 14, 5.12)
        line(c, [drop(p, -2) for p in arch], 206, 1.26)

    # A pan head and lens on the top deck, whip aerial behind.
    line(c, [(10, -77), (10, -89)], 16, 9)
    poly(c, [(-4, -87), (-5, -103), (12, -109), (32, -105), (32, -90),
             (15, -84)], 14)
    poly(c, [(-4, -102), (12, -109), (32, -105), (15, -99)], 69)
    for u in (1, 5, 9):
        line(c, [(u, -97), (u+1, -91)], 111, 1.19)
    line(c, [(15, -84), (15, -100), (32, -105)], 185, 1.5)
    dab(c, 25, -96, 6, 7.6, 198)
    dab(c, 26, -96, 4.1, 5.56, 12)
    dab(c, 27, -98, 1.5, 1.76, RICE)
    pennon(c, -45, -70, 46, 34, 10)
    c.restore()


def culms(c):
    # A close clump of jointed stems standing in front of the open road.
    gorge.cane(c, [(1397, 627, 5), (1376, 565, 4), (1362, 508, 3),
                   (1335, 457, 1.9), (1307, 426, .46)], 13, .97)
    gorge.cane(c, [(1348, 621, 4), (1362, 552, 3.7), (1361, 491, 3),
                   (1375, 438, 2), (1391, 388, .57)], 19, .89)
    gorge.fans(c, 12, .99, [
        (1.2, [(1362, 508), (1336, 501), (1314, 481)], [(1264, 488), (1286, 516), (1261, 459)]),
        (1.2, [(1335, 457), (1332, 420), (1319, 397)], [(1290, 377), (1276, 406), (1306, 360)]),
        (1, [(1335, 457), (1307, 426), (1290, 424)], [(1257, 451), (1243, 419), (1259, 403)]),
        (1.5, [(1376, 565), (1406, 532), (1440, 536)], [(1481, 538), (1473, 574), (1465, 591)]),
        (1.3, [(1361, 491), (1375, 477), (1400, 466)], [(1441, 496), (1434, 466), (1434, 438)]),
        (1.1, [(1375, 438), (1391, 388), (1411, 377)], [(1456, 365), (1444, 395), (1447, 417)]),
        (1, [(1391, 388), (1385, 362), (1367, 346)], [(1338, 328), (1344, 364), (1370, 304)]),
        (1.4, [(1362, 552), (1342, 541), (1316, 553)], [(1292, 594), (1267, 549), (1287, 530)]),
    ])


def mountain_pass():
    start(7174)
    c = sheet()
    for x, y, w, h in [(765, 560, 174, 166), (906, 517, 169, 202),
                       (1356, 476, 204, 201), (1482, 606, 113, 139)]:
        copse(c, x, y, w, h, 107)
    gorge.grove(c, 829, 521, 116, 220, 24, -.24, 64)
    gorge.grove(c, 1390, 508, 109, 241, 20, .15, 42)
    scene = atmosphere(image(c), 433, 75, .72)
    scene.putalpha(scene.getchannel("A").point(lambda p: p*.67))

    start(4425)
    c = sheet()
    c.rectangle(600, 0, W-600, TIDE-5)
    c.clip()
    headwall(c)
    gorge.cliff(c, [(747, 624), (773, 493), (807, 415), (908, 396), (1075, 351),
                    (1093, 372), (1156, 374), (1264, 347), (1314, 401),
                    (1346, 505), (1454, 595), (1394, 629), (782, 640)], 82, [
        (25, [(901, 417), (888, 493), (854, 554), (821, 626)]),
        (-32, [(988, 402), (955, 463), (942, 530), (891, 605)]),
        (35, [(1044, 407), (1002, 455), (993, 561), (949, 613)]),
        (31, [(1122, 374), (1096, 448), (1046, 498), (1040, 593)]),
        (-24, [(1185, 373), (1147, 457), (1131, 534), (1111, 603)]),
        (39, [(1264, 356), (1240, 422), (1190, 472), (1164, 616)]),
    ])
    gorge.moss(c, [(796, 420), (903, 385), (1011, 369), (1074, 360)], 9, 47)
    gorge.grove(c, 777, 551, 86, 203, 22, -.17, 24)
    gorge.grove(c, 1393, 542, 127, 221, 24, .19, 31)
    scene.alpha_composite(atmosphere(image(c), 379, 60, .51))
    gorge.spray(scene, [(1092, 361, 135, 13, .44), (794, 481, 93, 31, .45)])

    c = sheet()
    c.rectangle(600, 0, W-600, TIDE-5)
    c.clip()
    switchbacks(c)
    ledges(c)
    gorge.grove(c, 779, 567, 83, 160, 13, -.13, 19)
    scene.alpha_composite(atmosphere(image(c), 350, 48, .32))
    gorge.spray(scene, [(1177, 461, 115, 40, .68), (1076, 507, 98, 21, .53)])
    c = sheet()
    start(320)
    rover(c)
    culms(c)
    gorge.grove(c, 1432, 625, 111, 164, 21, -.06, 17)
    gorge.grove(c, 863, 608, 117, 115, 17, -.17, 21)
    gorge.pine(c, 958, 586, .94, .9, 18)
    ivy(c, 993, 541, 52)
    ivy(c, 1232, 606, 25)
    rubble(c, [(642, 1556)], [(739, 641, 153, 93), (854, 643, 184, 102),
           (927, 638, 118, 71), (1012, 642, 111, 41), (1145, 642, 139, 35),
           (1279, 642, 96, 29), (1391, 637, 175, 73), (1480, 640, 115, 89)])
    scene.alpha_composite(atmosphere(image(c), 593, 21, .24))
    return scene


if __name__ == "__main__":
    plates = {"arena": arena, "riders": riders, "pass": mountain_pass}
    for name in argv[1:] or plates:
        print_shore(name, plates[name]())
