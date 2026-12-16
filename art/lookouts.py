"""Two high places along the handscroll: the signal road and the snows.

With no arguments paint both plates, one at a time. Pass the name of a
plate to re-ink just that shore. Coordinates are on the uncropped scroll.
"""
from math import cos, hypot, pi, sin
from random import choice, gauss, random, uniform
from sys import argv

import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import map_coordinates

import ink
from gorge import axe, cliff, moss, pine, split, spray, stone
from ink import (
    H, RED, RICE, S, W, atmosphere, bristle, bush, cedar, col, dab, drop,
    line, mixpoint, poly, sweep,
)
from paint import brush, clamp, image, noise, pixels, start


TIDE = 646


def finish(name, scene):
    """Keep a common wet edge, but let the rocks go pale at the two joins."""
    scene = ink.give_grain(scene, 1.08, 1.36)
    x = np.arange(W*S, dtype="f") / S
    fade = clamp(np.minimum((x-626)/183, (1578-x)/181))
    alpha = np.array(scene.getchannel("A"))
    alpha[TIDE*S:] = 0
    scene.putalpha(pixels(alpha * fade*fade*(3-2*fade)))
    ink.save_plate(name, ink.reflect(scene, TIDE))


def waterstones(c, rocks):
    for x, w, h in rocks:
        stone(c, x, TIDE, w, h, uniform(22, 68))
        for _ in range(round(w*.19)):
            u = x+uniform(-.7, .7)*w
            size = uniform(.08, .49)*w
            stone(c, u, TIDE-uniform(0, 4), size, min(h, size)*uniform(.08, .73),
                  uniform(14, 87))
        for _ in range(round(w*.94)):
            u = gauss(x, .57*w)
            dab(c, u, TIDE-abs(gauss(0, 3.4)), uniform(1, 24), uniform(.1, 1.14),
                choice([11, 19, 39, 101, RICE, RICE]), uniform(.19, .88), gauss(0, .014))


def masonry(c, at, rows, columns, shade):
    """Irregular courses laid between the lip and toe of a battered wall."""
    edge = [at(i/columns, v) for v in (0, 1)
            for i in (range(columns+1) if v == 0 else range(columns, -1, -1))]
    poly(c, edge, shade*.5)
    for j in range(rows):
        v = j/rows
        u = 0
        while u < 1:
            q = min(1, u+uniform(.54, 1.44)/columns)
            a, b = at(u, v), at(q, v)
            e, d = at(u, v+1/rows), at(q, v+1/rows)
            tint = max(14, gauss(shade, 24))
            poly(c, [mixpoint(a, b, .03), mixpoint(a, b, .98), mixpoint(b, d, .88),
                     mixpoint(e, d, .8), mixpoint(a, e, .91)], tint, uniform(.61, 1))
            line(c, [a, mixpoint(a, b, uniform(.2, 1))], 223, uniform(.28, 1.21), uniform(.15, .79))
            for _ in range(3):
                t = random()
                k = uniform(.16, .97)
                p = mixpoint(mixpoint(a, b, t), mixpoint(e, d, t), k)
                dab(c, *p, uniform(.45, 2.4), uniform(.2, 1.1),
                    choice([11, 28, 216]), uniform(.08, .61), uniform(-.71, .51))
            u = q


def road(c, course, shade, height=45):
    """Walkway in perspective. The steps and both rows of merlons follow
    distance along the crest, not horizontal distance on the sheet.
    """
    chord = np.diff(course, axis=0)
    s = np.r_[0., np.cumsum(np.hypot(chord[:, 0], chord[:, 1]) / np.array(course[1:])[:, 2])]
    trace = CubicSpline(s/s[-1], course)
    n = round(s[-1]/15)

    def at(t, offset):
        x, y, scale = trace(t)
        return x, y+scale*offset

    def seam(dy, tint, weight, alpha=1):
        line(c, [at(t, dy) for t in steps], tint, weight, alpha)

    steps = np.linspace(0, 1, 4*n+1)
    masonry(c, lambda u, v: at(u, v*height), round(height/5), n*2, shade)
    seam(height, 18, 2)
    seam(height-4, 29, 4, .38)
    seam(5, 12, 2.6, .73)
    for j in range(n*6):
        t = random()
        p = at(t, uniform(2, height))
        axe(c, *p, uniform(.41, 6.4), uniform(1, 16), -.12,
            choice([13, 18, 36, 213]), uniform(.08, .43))

    for back in (True, False):
        y = -14 if back else -2
        seam(y, 15, 5.5)
        for i in range(n):
            t, u = (i+.08)/n, (i+.75)/n
            h = uniform(7.1, 9.5)
            a, b = at(t, y-h), at(u, y-h)
            p, q = at(t, y+1), at(u, y+1)
            poly(c, [p, a, b, q], 26 if back else shade)
            line(c, [p, a, b, q], 15, 1.52)
            line(c, [a, b], 224, 1.37)
            line(c, [a, p], 178, .89, .78)
            if not back:
                line(c, [at((t+u)*.5, y-5), at((t+u)*.5, y-2)], 14, 1.49)
        if back:
            top = [at(t, -13) for t in steps]
            poly(c, top+[at(t, 0) for t in steps[::-1]], 207)
            for t in steps:
                line(c, [at(t, -13), at(min(1, t+.006), -1)], 24, uniform(.5, 1.7), .82)
            seam(-10, 54, 1.2, .65)
        else:
            seam(-1, 209, 1.43)
            seam(1, 23, 1.86)


def gallery(c, a, b, h, lit, upper):
    """Lime plaster, open bays and cedar beams seen through the gallery rail."""
    n = round((b[0]-a[0])/14)
    poly(c, [a, b, drop(b, -h), drop(a, -h)], (225 if lit else 135) if not upper else 25)
    for i in range(n):
        p, q = mixpoint(a, b, i/n), mixpoint(a, b, (i+1)/n)
        l, r = mixpoint(p, q, .14), mixpoint(p, q, .86)
        lo, hi = (-8, -h+8) if upper else (-17, -h+12)
        color = (222 if lit else 111) if upper and i != n-2 else 12
        poly(c, [drop(l, lo), drop(r, lo), drop(r, hi), drop(l, hi)], color)
        if upper and i != n-2:
            line(c, [drop(l, hi+2), drop(r, hi+2)], 33, .91)
            for k in range(6):
                post = mixpoint(l, r, k/5)
                line(c, [drop(post, lo), drop(post, hi)], 36, .78, .41)
        elif not upper and i%2 == 0:
            poly(c, [drop(l, lo), drop(r, lo), drop(r, hi), drop(l, hi)], 211 if lit else 113)
            for k in range(2):
                post = mixpoint(l, r, (k+1)/3)
                line(c, [drop(post, hi+4), drop(post, lo-3)], 15, 1.74)
        else:
            for k in range(1, 5):
                post = mixpoint(l, r, k/5)
                line(c, [drop(post, lo), drop(post, hi)], 178, .86, .79)
        for post in (p, q):
            line(c, [post, drop(post, -h)], 16, 3.5)
            line(c, [drop(post, 1), drop(post, -h)], 106, .76, .78)
        line(c, [drop(p, -h+14), drop(mixpoint(p, q, .4), -h+6)], 19, 3)
        line(c, [drop(q, -h+14), drop(mixpoint(q, p, .4), -h+6)], 19, 3)
        for x in (p, mixpoint(p, q, .48)):
            line(c, [x, drop(x, -10.5)], 15, 1.87)
            dab(c, *drop(x, -11), 1.26, 1.44, 19)
    for v, w, d in [(12, 9, -h+2), (16, 6, 1), (182, 1, 2),
                    (15, 2, -5), (17, 2.5, -10), (195, .77, -11)]:
        line(c, [drop(a, d), drop(b, d)], v, w)


def lookout(c, x, y, scale, reverse=False, outpost=False):
    """A projecting, open watch floor on a narrow stone footing."""
    c.save()
    c.translate(x, y)
    c.scale(-scale if reverse else scale, scale)
    c.rotate(uniform(-.014, .014))
    foot = [(-63, -9), (11, 0), (59, -13)]
    lip = [(-49, -56), (11, -49), (48, -59)]
    for j in (0, 1):
        a, b = lip[j:j+2]
        p, q = foot[j:j+2]
        masonry(c, lambda u, v: mixpoint(mixpoint(a, b, u), mixpoint(p, q, u), v),
                9, 7-j*2, 140 if j == reverse else 61)
        line(c, [p, a, b, q], 18, 2)
        for i in range(7):
            r = mixpoint(a, b, i/6)
            line(c, [drop(r, 16), (r[0]+(r[0]-7)*.15, r[1]-3)], 12, 3.7)
    for sign in (-1, 1):
        line(c, [(sign*53, -29), (sign*68, -59)], 14, 5)
        line(c, [(sign*52, -47), (sign*64, -52)], 18, 3)
        line(c, [(sign*44, -55), (sign*71, -60)], 17, 6)
        line(c, [(sign*45, -57), (sign*71, -62)], 185, .89)
    if not outpost:
        gallery(c, (-53, -58), (12, -49), 51, not reverse, False)
        gallery(c, (12, -49), (53, -61), 51, reverse, False)
        ink.roof(c, (-75, -110), (15, -94), (72, -112), (-32, -128), (24, -123), 27)
        if reverse:
            ink.gable(c, -22, -98, 68, 26, .1, False)
        else:
            ink.gable(c, 40, -101, 42, 24, -.21, False)
    else:
        c.translate(0, 61)
    gallery(c, (-46, -120), (11, -111), 39, not reverse, True)
    gallery(c, (11, -111), (46, -123), 39, reverse, True)
    for p, q in [((-47, -154), (11, -146)), ((11, -146), (47, -156))]:
        for i in range(7):
            u, v = mixpoint(p, q, i/6)
            line(c, [(u, v+5), (u*1.35, v-7)], 16, 3.3)
    ink.roof(c, (-81, -169), (17, -145), (82, -169), (-25, -190), (24, -186), 39)
    if reverse and not outpost:
        ink.gable(c, 48, -156, 41, 22, -.14, True)
    elif not outpost:
        ink.gable(c, -17, -150, 57, 30, .13, not reverse)
    for i, (u, v) in [(-1, (-25, -190)), (1, (24, -186))]:
        bristle(c, [(u-i*5, v, 2.6), (u+i*3, v-2, 2.8), (u+i*8, v-12, .15)], 12)
    c.restore()


def standard(c, x, y, scale, pale=False):
    """Nobori: the ink lozenges of the west and an open circle in vermilion."""
    c.save()
    c.translate(x, y)
    c.scale(-scale if pale else scale, scale)
    line(c, [(0, 0), (2, -81), (5, -151)], 16, 2.72)
    line(c, [(1, 0), (6, -144)], 165, .64)
    line(c, [(-1, -144), (42, -147)], 14, 2.24)
    dab(c, 5, -152, 2.5, 3, 13)
    for v in (-139, -118, -88, -68):
        line(c, [(4, v), (11, v-1)], 17, 2.3)
    a = [(9, -142), (8, -114), (7, -83), (10, -62), (8, -52)]
    b = [(37, -144), (40, -126), (35, -100), (39, -74), (52, -59)]
    tail = [(13, -56), (19, -50), (21, -59), (24, -53), (29, -56),
            (35, -55), (33, -61), (43, -56)]
    flag = a+tail+b[::-1]
    poly(c, flag, RICE if pale else RED)
    line(c, flag, 31 if pale else (96, 20, 13), 1.27, .86)
    for _ in range(54):
        t = random()
        path = [mixpoint(p, q, t) for p, q in zip(a, b)]
        line(c, path, choice([18, RICE]), uniform(.34, 1.4), uniform(.02, .11))
    if pale:
        for u, v in [(17, -106), (29, -106), (23, -116), (23, -96)]:
            poly(c, [(u-5.5, v), (u, v-7), (u+5.5, v), (u, v+7)], 18)
    else:
        col(c, RICE)
        c.arc(22, -107, 9.3, 0, 2*pi)
        c.set_line_width(3)
        c.stroke()
        dab(c, 22, -107, 3.8, 3.8, RICE)
    for v, w in [(-135, 3), (-76, 5), (-70, 2.4)]:
        line(c, [(8, v), (20, v+.77), (36, v-2)], RED if pale else RICE, w)
    bristle(c, [(38, -65, 1), (47, -58, 1.61), (58, -58, .02)], 24 if pale else RED)
    c.restore()


def cauldron(c, x, y, scale):
    """The rim of the iron bowl is also the origin of the rising wash."""
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    for u in (-1, 1):
        line(c, [(u*16, 28), (-u*9, 9)], 13, 3.8)
        line(c, [(u*11, 28), (u*7, 7)], 28, 2.3)
        line(c, [(u*14, 2), (u*20, -3), (u*19, 4), (u*11, 7)], 12, 2.3)
    poly(c, [(-17, 0), (-13, 9), (-7, 13), (7, 13), (13, 9), (17, 0)], 12)
    for i in (-12, -6, 0, 6, 12):
        line(c, [(i, 3), (i*.61, 10)], 178, .93)
    dab(c, 0, 0, 18.7, 3.8, 17)
    dab(c, 0, -.6, 15, 2.3, RED)
    for _ in range(16):
        u, h = uniform(-12, 12), uniform(6, 25)
        bristle(c, [(u, 0, uniform(1, 3)), (u*.8+2, -.43*h, 2),
                    (u*.92-4, -h, .03)], choice([RED, (208, 56, 23), (140, 29, 16)]), .85)
    for u, h in [(-8, 8), (-5, 18), (2, 11), (9, 16)]:
        bristle(c, [(u, -2, 1.42), (u+2, -h*.53, 1.09), (u-2, -h, .02)], RICE, .89)
    for _ in range(17):
        dab(c, gauss(0, 7), -uniform(4, 39), uniform(.31, .89), uniform(.54, 1.53), RED)
    c.restore()


def smoke(scene, course):
    """Drag a narrow pool of lampblack upwards, breaking into two wisps."""
    xs, ys, rs = zip(*course)
    left, top = min(xs)-90, min(ys)
    size = (max(xs)-left+90)*S, (max(ys)-top)*S
    x = left+np.arange(size[0], dtype="f")/S
    y = top+np.arange(size[1], dtype="f")[:, None]/S
    t = (y-top)/(ys[-1]-top)
    center, radius = PchipInterpolator(ys, list(zip(xs, rs)))(y[:, 0]).T
    cloud = noise(size, 22*S, 6, .61, 1.18)
    curl = noise(size, 12*S, 5, .66, .69)
    d = (x-center[:, None])/radius[:, None]+.32*cloud+.14*curl
    a = np.exp(-d*d)*(.79+.23*curl)+.36*np.exp(-((d-1.16-.4*cloud)/.43)**2)
    a = clamp(a*(.45+.41*t+.11*cloud))*clamp(2.24*t)*clamp((1-t)*11)
    plume = Image.new("RGBA", size, (25, 30, 29))
    plume.putalpha(pixels(255*a))
    scene.alpha_composite(plume, (left*S, top*S))


def outer_passes(c):
    for skyline in (
        [(645, 585), (689, 486), (729, 458), (774, 459), (838, 384), (899, 482), (980, 589)],
        [(1209, 458), (1295, 401), (1379, 454), (1437, 414), (1481, 469), (1556, 587)],
    ):
        ink.spur(c, skyline, 626, 92, 10, 2)
        for a, b in zip(skyline, skyline[1:]):
            for _ in range(30):
                x, y = mixpoint(a, b, random())
                cedar(c, x, y+uniform(10, 52), uniform(18, 67), uniform(33, 112))
    road(c, [(651, 541, .29), (717, 447, .44), (768, 442, .46), (833, 397, .61)], 159)
    road(c, [(1269, 373, .52), (1369, 441, .46), (1438, 415, .5),
             (1472, 436, .38), (1542, 544, .31)], 128)
    lookout(c, 717, 458, .45, True, True)
    lookout(c, 1433, 423, .52)
    standard(c, 1480, 411, .44)
    standard(c, 679, 458, .37, True)


def signal_pass(c):
    # Pale shale on the west headland, and a darker, near-vertical eastern face.
    cliff(c, [(697, 625), (779, 518), (786, 476), (803, 407), (885, 387),
              (930, 407), (958, 473), (983, 546), (968, 624)], 124, [
        (-34, [(830, 404), (813, 466), (778, 520), (755, 603)]),
        (26, [(856, 406), (838, 483), (843, 514), (814, 573)]),
        (-29, [(878, 395), (867, 457), (848, 492)]),
        (46, [(890, 402), (885, 475), (912, 522), (890, 586)]),
        (25, [(925, 434), (914, 512), (924, 550)]),
    ], -.36)
    cliff(c, [(888, 568), (906, 406), (949, 431), (1011, 465), (1108, 338),
              (1220, 440), (1145, 618), (941, 610)], 87, [
        (-24, [(948, 444), (940, 498), (911, 560)]),
        (29, [(987, 463), (985, 493), (961, 545)]),
        (-31, [(1043, 439), (1034, 505), (997, 549)]),
        (31, [(1073, 413), (1079, 460), (1058, 531)]),
    ])
    cliff(c, [(1005, 603), (1088, 455), (1099, 395), (1123, 343), (1224, 328),
              (1269, 358), (1288, 392), (1323, 422), (1353, 478), (1449, 619)], 63, [
        (-25, [(1149, 347), (1124, 413), (1127, 457), (1107, 492)]),
        (22, [(1143, 366), (1147, 431), (1128, 462), (1125, 502)]),
        (-39, [(1184, 352), (1171, 407), (1174, 459), (1139, 538)]),
        (38, [(1196, 367), (1188, 427), (1194, 440), (1178, 517)]),
        (32, [(1245, 344), (1231, 411), (1265, 487)]),
        (-19, [(1267, 391), (1283, 425), (1280, 512)]),
    ], -.12)
    moss(c, [(788, 457), (808, 407), (861, 408)], 9, 47)
    moss(c, [(877, 497), (901, 522), (971, 510), (1029, 496)], 11, 53)
    moss(c, [(1093, 498), (1126, 481), (1163, 461)], 9, 46)
    for x, y, h in [(792, 456, 62), (908, 523, 86), (1078, 472, 63),
                    (1272, 414, 88), (1351, 495, 102)]:
        for _ in range(12):
            cedar(c, gauss(x, 14), gauss(y, 6), uniform(.21, 1.1)*h, uniform(15, 61))
    road(c, [(879, 394, .86), (933, 406, .69), (971, 435, .72), (1000, 439, .89),
             (1059, 417, .93), (1098, 379, .76), (1160, 341, 1.02)], 166, 55)
    moss(c, [(900, 433), (938, 463), (966, 474)], 6, 42)
    moss(c, [(984, 488), (1010, 492), (1053, 473), (1074, 460)], 5, 52)
    road(c, [(1228, 335, .83), (1298, 363, .68), (1331, 404, .65),
             (1382, 419, .75), (1430, 452, .79)], 121)
    # Timber galleries jut out from under the towers towards one another.
    for x, y, s in [(947, 358, .82), (1081, 302, -1)]:
        c.save()
        c.translate(x, y)
        c.scale(s, abs(s))
        for i in (0, 18, 36):
            line(c, [(13-i, 30), (-45-i, 65)], 16, 4.9)
            line(c, [(13-i, 28), (-45-i, 63)], 161, 1.04)
        for i in range(6):
            u = -72+17*i
            line(c, [(u, 28), (u, 53)], 15, 3.4)
            line(c, [(u, 28), (u+12, 51)], 27, 1.6)
        for v, w, value in [(29, 7, 16), (26, 1.5, 219), (50, 3, 16)]:
            line(c, [(-75, v), (26, v)], value, w)
        line(c, [(-36, 65), (-85, 65)], 16, 5)
        c.restore()
    for a, b, p in [((757, 426), (824, 403), (802, 453)),
                    ((1308, 357), (1250, 351), (1260, 394))]:
        line(c, [a, b], 14, 5)
        line(c, [drop(a, -2), drop(b, -2)], 189, 1.2)
        line(c, [a, p], 13, 4)
    lookout(c, 846, 414, .82, True)
    lookout(c, 1192, 365, 1)
    standard(c, 765, 424, .86, True)
    standard(c, 1289, 355, 1)
    pine(c, 805, 462, .85, .64, 17)
    pine(c, 1159, 477, .85, .68, 12)
    moss(c, [(1158, 371), (1201, 366), (1249, 359)], 6, 47)


def postern(c):
    """An arched passage and a fan of worn steps at the foot of the pass."""
    def arch(r):
        return [(1206-r*cos(a), 568-r*sin(a)) for a in np.linspace(0, pi, 23)]

    for r, value in [(22, 19), (20, 183), (15, 13), (12, 53), (9.8, 12)]:
        poly(c, [(1206-r, 590)]+arch(r)+[(1206+r, 591)], value)
    for a, b in zip(arch(21)[::2], arch(14)[::2]):
        line(c, [a, b], 45, 1.39)
    for v in range(568, 590, 5):
        for d in (1, -1):
            line(c, [(1206+20*d, v), (1206+14*d, v)], 38, .94)
    for i in range(20):
        x, y = 1206-.151*i*i, 586+3.04*i
        r = 13+1.09*i
        line(c, [(x-r, y), (x+r, y+.03*r)], 23, 4.2)
        line(c, [(x-r, y-1), (x+r, y-1+.035*r)], 199, 1.38)
        if i%2:
            bush(c, x+r+1, y, uniform(2, 8), uniform(25, 63))


def lower_turn(c):
    # The near leg doubles back beneath the eastern tower.
    cliff(c, [(1022, 643), (1068, 608), (1176, 551), (1257, 541), (1324, 500),
              (1367, 458), (1399, 513), (1493, 644)], 77, [
        (-35, [(1134, 567), (1119, 604), (1065, 644)]),
        (22, [(1198, 553), (1183, 602), (1162, 638)]),
        (-21, [(1308, 529), (1278, 589), (1281, 617)]),
        (37, [(1334, 508), (1316, 584), (1334, 638)]),
        (42, [(1376, 497), (1384, 564), (1362, 623)]),
    ])
    for x, y, h in [(1165, 561, 71), (1215, 543, 115), (1269, 539, 80),
                    (1408, 598, 132), (1440, 602, 84)]:
        for _ in range(19):
            cedar(c, gauss(x, 15), gauss(y, 7), h*uniform(.38, 1), uniform(16, 65))
    road(c, [(1319, 523, .87), (1360, 491, .83), (1416, 463, .71), (1430, 452, .79)], 101)
    road(c, [(1036, 612, 1.21), (1112, 557, 1.13), (1191, 536, 1.03),
             (1254, 542, .88), (1343, 519, .78)], 139, 48)
    moss(c, [(1099, 618), (1162, 594), (1218, 584), (1294, 592)], 15, 56)
    moss(c, [(1312, 616), (1366, 566), (1395, 538)], 14, 38)
    postern(c)
    lookout(c, 1310, 546, .76, False, True)
    standard(c, 1376, 551, .61)
    pine(c, 1129, 613, .87, .87, 14)


def beacons():
    start(501)
    c = brush((W, H), S)
    outer_passes(c)
    scene = atmosphere(image(c), 546, 94, .84)
    scene.putalpha(scene.getchannel("A").point(lambda p: p*.63))
    start(617)
    c = brush((W, H), S)
    signal_pass(c)
    scene.alpha_composite(atmosphere(image(c), 561, 61, .86))
    spray(scene, [(899, 535, 163, 17, .67), (1014, 570, 144, 36, .67),
                  (1122, 504, 96, 11, .59), (1351, 439, 94, 20, .34)])
    smoke(scene, [(914, 199, 24), (953, 243, 16), (942, 278, 14),
                  (952, 310, 11), (941, 337, 8), (947, 358, 4)])
    smoke(scene, [(1012, 122, 23), (1065, 174, 19), (1053, 205, 15),
                  (1082, 238, 14), (1073, 267, 10), (1081, 302, 5)])
    c = brush((W, H), S)
    cauldron(c, 947, 358, .82)
    cauldron(c, 1081, 302, 1)
    scene.alpha_composite(image(c))
    start(803)
    c = brush((W, H), S)
    lower_turn(c)
    scene.alpha_composite(atmosphere(image(c), 605, 21, .31))
    spray(scene, [(1301, 599, 139, 12, .38), (828, 589, 135, 13, .52)])
    c = brush((W, H), S)
    for x, h, w in [(732, 84, 65), (805, 145, 87), (891, 76, 89),
                    (991, 32, 36), (1117, 47, 54), (1381, 75, 81), (1448, 95, 68)]:
        for _ in range(32):
            u = gauss(x, w*.4)
            v = uniform(620, TIDE)
            cedar(c, u, v, h*uniform(.23, 1.12), uniform(14, 67))
            bush(c, u, v-15, h*uniform(.081, .26), uniform(17, 58))
    pine(c, 833, 582, 1.33, 1.14, 13)
    pine(c, 1412, 593, -1.22, .88, 15)
    waterstones(c, [(719, 107, 24), (803, 138, 57), (887, 127, 81), (955, 51, 22),
                    (1021, 42, 8), (1108, 85, 24), (1158, 77, 20), (1246, 72, 43),
                    (1347, 117, 38), (1422, 131, 61), (1499, 85, 21)])
    scene.alpha_composite(image(c))
    finish("beacons", scene)


SNOW = (251, 251, 246)


def fault(c, joints, w):
    """A fine forked crevasse. Leave a lip of unpainted snow on the uphill side."""
    path = split(joints, .16)
    line(c, [drop(p, -1.3*w) for p in path], SNOW, w*1.9, .9)
    line(c, path, 17, w*.62, .82)
    for a, b in zip(path, path[1:]):
        if random() < .41:
            x, y = a
            branch = split([a, (x+gauss(-2, 4)*w, y+uniform(1, 6)*w)], .21)
            line(c, branch, 18, uniform(.36, .84)*w, .72)
        line(c, [a, b], 16, w*uniform(.3, 1.81), uniform(.24, .94))


def arete(c, value, ribs):
    """Break off long plates of shale or hard snow. The signed pressure at
    each joint controls which side of the spine the brush falls away on.
    """
    edge = split([(x, y) for x, y, w in ribs], .115)
    far = split([(x+w, y) for x, y, w in ribs], .17)
    poly(c, edge+far[::-1], value)
    for (x, y, w), (u, v, r) in zip(ribs, ribs[1:]):
        tilt = (u-x)/(v-y)
        for _ in range(int((v-y)*1.26)):
            t = random()
            width = w+t*(r-w)
            a = x+t*(u-x)+width*uniform(-.24, 1.38)
            b = y+t*(v-y)
            size = min(33, max(5, abs(width)))
            color = choice([value, value, value, 194, 43, 15, SNOW])
            axe(c, a, b, uniform(.018, .34)*size, uniform(.08, .91)*size,
                tilt+gauss(0, .22), color, uniform(.14, .83))
    if value != SNOW and value < 120:
        line(c, edge, 13, 1.4, .93)
        for x, y in edge[::3]:
            dab(c, x, y, uniform(.88, 4.6), uniform(.32, 1.17), 16, uniform(.26, .89), -.43)


def screefall(c, spurs):
    """Little white snowdrifts and dark scree tucked up against a bedding plane."""
    for start, end, pitch, snow in spurs:
        track = split([start, end], .085)
        for x, y in track:
            for _ in range(7):
                u, v = gauss(x, 2), y+gauss(0, 2.1)
                tint = choice([SNOW, 235, 198, 106, 36] if snow else [14, 26, 33, 91, SNOW])
                dx, dy = uniform(.48, 4.9), uniform(.91, 7.8)
                poly(c, [(u, v), (u+dx, v-.5*dx), (u+dx*.63+dy*pitch, v+dy)],
                     tint, uniform(.42, .93))
                dab(c, u, v, dx*1.22, uniform(.11, .87), tint, uniform(.34, .86), -.32)


def massif(c, skyline, shadows, ridges, cracks):
    """Reserve the white sides of the peaks; cut each return into the wash."""
    edge = split(skyline, .097)
    c.save()
    for x, y in edge+[(skyline[-1][0], 571), (skyline[0][0], 571)]:
        c.line_to(x, y)
    c.close_path()
    c.clip()
    col(c, SNOW)
    c.paint()
    for shade, contour in shadows:
        poly(c, split(contour, .123), shade)
    for value, rib in ridges:
        arete(c, value, rib)
    for thickness, path in cracks:
        fault(c, path, thickness)
    c.restore()
    line(c, edge, 22, 1.78, .91)
    for a, b in zip(edge, edge[1:]):
        if random() < .31:
            line(c, [a, b], 15, uniform(.82, 4.38), uniform(.3, .79))


def ice_wash(c, opacity=1):
    """Wet ink catches in alternating seams of rock and wind-scoured snow.
    Two crossing combs of broken pigment run along and across the fall line.
    Work only over the mountain's bounding box, not the sky or reflection.
    """
    plate = image(c)
    box = plate.getbbox()
    tile = plate.crop(box)
    w, h = tile.size
    y, x = np.mgrid[:h, :w].astype("f")
    bulk = noise(tile.size, 44*S, 6, .61, .81)
    grit = noise(tile.size, 8*S, 5, .7)
    slate = noise(tile.size, 18*S, 5, .64, 5.6)
    ice = noise(tile.size, 7*S, 5, .65, .23)
    slate = map_coordinates(slate, [y+.29*x+S*(5*bulk+grit), x], order=1, mode="reflect")
    ice = map_coordinates(ice, [y, x+.43*y+S*(5*bulk+.88*grit)], order=1, mode="reflect")
    tone = np.asarray(tile.getchannel("R"), dtype="f")
    tooth = .08+.92*np.sin(pi*clamp((tone-6)/244))
    tone = np.clip(127+(tone-127)*1.08+tooth*(38*ice+28*slate+21*bulk), 11, 251)
    tile = Image.merge("RGBA", [pixels(tone), pixels(tone+2), pixels(tone+1),
                                tile.getchannel("A")])
    haze = noise(tile.size, 82*S, 6, .57, 6)
    depth = clamp((505-(y+box[1])/S+13*haze)/125)
    tile.putalpha(pixels(np.asarray(tile.getchannel("A"))*opacity*depth))
    plate.paste(tile, box)
    return plate


def outliers(c):
    # A knife-edge to the west, a double horn rising out of the eastern mist.
    massif(c, [
        (636, 554), (721, 407), (753, 372), (765, 336), (781, 329), (793, 288),
        (823, 246), (836, 281), (849, 294), (855, 315), (882, 338), (892, 357),
        (911, 350), (1004, 474),
    ], [
        (59, [(823, 243), (813, 285), (818, 316), (779, 406), (767, 471),
              (1027, 496), (953, 169)]),
        (174, [(754, 365), (786, 338), (769, 394), (684, 477)]),
        (199, [(842, 297), (858, 335), (850, 377), (869, 422), (915, 461),
               (943, 407), (872, 300)]),
    ], [
        (48, [(814, 265, 0), (793, 323, 9), (788, 325, 9), (765, 399, 1)]),
        (159, [(823, 242, 3), (823, 298, 12), (830, 324, 14), (802, 384, 0)]),
        (27, [(836, 311, 1), (838, 345, 19), (830, 372, 11), (853, 425, 26)]),
        (230, [(818, 332, -2), (794, 397, -21), (754, 435, -7), (732, 470, 0)]),
        (44, [(876, 340, 0), (875, 377, 12), (877, 391, 27), (905, 441, 5)]),
    ], [(1.6, [(798, 283), (808, 293), (827, 282), (835, 294)])])

    massif(c, [
        (1082, 497), (1291, 320), (1319, 273), (1339, 266), (1364, 218),
        (1373, 230), (1386, 263), (1408, 293), (1423, 278), (1442, 319),
        (1459, 335), (1468, 359), (1493, 389), (1548, 514),
    ], [
        (71, [(1366, 210), (1363, 256), (1320, 347), (1329, 385), (1293, 445),
              (1266, 498), (1558, 536), (1499, 201)]),
        (142, [(1306, 306), (1318, 300), (1307, 349), (1257, 395), (1251, 376)]),
        (235, [(1426, 269), (1365, 346), (1347, 410), (1389, 342),
               (1411, 309), (1407, 349), (1434, 306)]),
        (199, [(1456, 314), (1443, 376), (1464, 398), (1467, 429),
               (1568, 517), (1547, 315)]),
    ], [
        (46, [(1363, 227, 0), (1340, 280, 10), (1326, 310, 0)]),
        (39, [(1337, 270, 0), (1308, 327, 14), (1281, 360, 2), (1262, 423, 14)]),
        (21, [(1367, 246, 1), (1365, 300, 19), (1340, 355, 2), (1337, 372, 14)]),
        (187, [(1369, 228, 0), (1377, 271, 13), (1378, 301, 7), (1371, 322, 0)]),
        (36, [(1427, 287, 0), (1413, 348, 17), (1394, 375, 11), (1378, 426, 5)]),
        (167, [(1429, 293, 2), (1446, 353, -7), (1431, 393, -23), (1435, 442, -15)]),
    ], [(1.8, [(1311, 291), (1329, 295), (1357, 282), (1378, 286)])])
    screefall(c, [
        ((786, 323), (814, 308), -.59, False), ((809, 326), (846, 320), -.13, True),
        ((795, 354), (847, 341), -.36, True), ((1348, 285), (1372, 278), -.32, False),
        ((1354, 311), (1387, 290), -.37, True), ((1391, 366), (1433, 347), -.44, False),
        ((1425, 386), (1450, 371), -.63, True),
    ])


def high_country(c):
    # The great north face. The snow line catches on the steps in the strata,
    # tilting up to the right, against the descending line of the buttresses.
    massif(c, [
        (798, 511), (892, 379), (951, 323), (970, 311), (984, 287), (1001, 284),
        (1026, 243), (1039, 238), (1071, 201), (1085, 196), (1109, 170),
        (1123, 165), (1143, 142), (1152, 142), (1161, 132), (1177, 143), (1195, 166),
        (1223, 192), (1229, 219), (1246, 228), (1262, 224), (1279, 264),
        (1320, 294), (1342, 339), (1430, 459),
    ], [
        (69, [(1161, 126), (1152, 159), (1139, 171), (1133, 192), (1112, 226),
              (1093, 244), (1085, 285), (1023, 364), (988, 456), (1445, 527), (1375, 93)]),
        (164, [(1145, 128), (1141, 151), (1110, 192), (1096, 233),
               (1066, 260), (1072, 220), (1119, 161)]),
        (202, [(1156, 128), (1146, 176), (1163, 154), (1188, 177), (1183, 198),
               (1240, 266), (1239, 238), (1274, 259), (1258, 205)]),
        (24, [(1157, 167), (1150, 201), (1134, 227), (1154, 221), (1193, 176)]),
        (193, [(1031, 233), (1040, 260), (1008, 323), (1012, 291),
               (961, 357), (976, 288)]),
        (157, [(1112, 251), (1109, 308), (1091, 346), (1048, 428),
               (1133, 371), (1152, 348), (1130, 338)]),
        (201, [(1190, 232), (1170, 281), (1153, 298), (1144, 338),
               (1177, 306), (1196, 265), (1203, 243)]),
        (208, [(1229, 254), (1245, 300), (1224, 333), (1264, 332),
               (1286, 305), (1270, 293)]),
        (235, [(1358, 301), (1285, 334), (1244, 391), (1156, 446),
               (1071, 461), (1058, 436), (963, 397), (959, 544), (1466, 553)]),
    ], [
        (25, [(1123, 170, 0), (1090, 209, 6), (1078, 214, 11), (1058, 251, 4),
              (1021, 293, 1)]),
        (27, [(1054, 222, 1), (1047, 242, 5), (1010, 276, 2)]),
        (56, [(1031, 247, 0), (1009, 291, 12), (976, 313, 3), (946, 362, 11)]),
        (193, [(1114, 202, -3), (1069, 282, -28), (1024, 309, -4), (989, 383, -35)]),
        (40, [(1106, 209, 1), (1073, 265, 7), (1035, 308, 10), (1005, 353, 2)]),
        (22, [(1155, 153, 0), (1123, 213, 22), (1085, 249, 30),
              (1071, 293, 21), (1013, 371, 19), (982, 416, 0)]),
        (SNOW, [(1161, 133, -3), (1147, 179, -6), (1101, 246, -19), (1091, 274, -20),
                (1052, 313, -8), (1034, 364, -29), (998, 403, -32)]),
        (150, [(1167, 182, 3), (1143, 233, 12), (1128, 276, 7), (1132, 352, 1)]),
        (22, [(1166, 201, 0), (1146, 257, 27), (1133, 283, 14), (1123, 330, 2)]),
        (SNOW, [(1187, 195, 1), (1189, 211, 10), (1229, 252, 0)]),
        (28, [(1203, 220, 1), (1195, 253, 25), (1168, 298, 37), (1173, 347, 8)]),
        (129, [(1233, 221, 0), (1261, 275, 19), (1272, 310, 0)]),
        (30, [(1281, 275, 1), (1287, 308, 23), (1326, 343, 16), (1351, 429, 10)]),
        (212, [(1084, 297, 0), (1048, 366, 13), (1036, 404, 5)]),
    ], [
        (1.77, [(1083, 201), (1093, 202), (1113, 187), (1139, 179), (1156, 168), (1188, 161)]),
        (1.46, [(1021, 268), (1036, 259), (1041, 251), (1062, 244), (1084, 227)]),
        (2.16, [(1072, 264), (1085, 255), (1092, 257), (1120, 241), (1130, 240)]),
        (1.28, [(1108, 212), (1128, 211), (1144, 198), (1166, 197), (1189, 182)]),
        (1.72, [(970, 329), (1003, 310), (1004, 298), (1020, 299), (1028, 290)]),
        (2.41, [(1036, 317), (1049, 303), (1079, 296), (1106, 279), (1147, 272)]),
    ])
    for x, y, end, lift in [(1125, 212, 1198, 30), (1099, 253, 1220, 47),
                            (1091, 296, 1229, 53), (1213, 290, 1256, 34)]:
        for _ in range(14):
            t = random()*.83
            j = uniform(0, 15)
            points = split([(x+f*(end-x), y-lift*f+j) for f in (t, t+uniform(.04, .28))])
            line(c, points, choice([16, 23, SNOW, 143, 230]), uniform(.31, 2.9), .78)
    screefall(c, [
        ((1138, 170), (1179, 159), -.54, False), ((1144, 194), (1180, 177), -.56, True),
        ((1134, 225), (1211, 193), -.5, False), ((1136, 234), (1190, 214), -.51, True),
        ((1100, 285), (1230, 238), -.63, True), ((1211, 296), (1251, 259), -.44, True),
        ((1086, 227), (1127, 184), -.7, False), ((1029, 269), (1073, 245), -.86, False),
        ((1047, 327), (1112, 283), -.87, True), ((1072, 354), (1097, 328), -.67, False),
        ((1002, 333), (1061, 287), -.67, False), ((981, 348), (1010, 336), -.47, False),
        ((1292, 303), (1312, 296), -.5, True),
    ])

    # A foreshortened icefall in front of the great face.
    massif(c, [
        (914, 491), (977, 404), (1001, 387), (1053, 336), (1068, 344),
        (1099, 318), (1110, 332), (1126, 326), (1142, 345), (1157, 343),
        (1199, 314), (1226, 276), (1241, 301), (1252, 298), (1281, 334),
        (1316, 316), (1346, 358), (1407, 469),
    ], [
        (61, [(1054, 329), (1053, 364), (1026, 411), (1002, 456),
              (1073, 411), (1109, 338), (1123, 301)]),
        (89, [(1097, 315), (1085, 380), (1058, 427), (1094, 415),
              (1164, 353), (1141, 301)]),
        (43, [(1229, 267), (1222, 326), (1193, 358), (1178, 399), (1154, 444),
              (1205, 427), (1265, 356), (1289, 372), (1337, 429), (1426, 474), (1376, 267)]),
    ], [
        (37, [(1098, 319, 0), (1093, 356, 18), (1073, 403, 7), (1078, 449, 0)]),
        (187, [(1156, 359, 2), (1113, 403, 32), (1054, 464, 0)]),
        (26, [(1212, 302, 0), (1177, 361, 12), (1136, 406, 3)]),
        (223, [(1248, 310, 0), (1244, 351, 19), (1205, 411, 0)]),
        (28, [(1284, 338, 0), (1276, 379, 31), (1249, 435, 8)]),
        (SNOW, [(1316, 317, -2), (1299, 348, -9), (1305, 390, -4)]),
    ], [
        (1.43, [(1012, 378), (1031, 373), (1040, 362), (1064, 358)]),
        (2.9, [(1112, 395), (1154, 375), (1167, 363), (1206, 338)]),
        (1.48, [(1171, 346), (1176, 349), (1213, 325), (1215, 312)]),
    ])
    screefall(c, [
        ((1026, 385), (1067, 356), -.54, False), ((1074, 407), (1119, 378), -.65, True),
        ((1120, 372), (1148, 357), -.56, False), ((1172, 399), (1259, 337), -.48, True),
        ((1250, 381), (1309, 341), -.42, False),
    ])
    # Slip a few larger white planes back over the broken faces. Their cracks
    # are still legible when the mountain is only a few hundred pixels high.
    for bank in [
        [(1103, 189), (1141, 149), (1162, 136), (1153, 160), (1124, 186), (1090, 202)],
        [(1105, 239), (1146, 185), (1134, 211), (1121, 222), (1083, 277), (1070, 281)],
        [(1056, 277), (1071, 271), (1032, 314), (1008, 356), (989, 359)],
        [(1178, 149), (1210, 184), (1216, 212), (1246, 248), (1210, 220), (1193, 191)],
        [(1225, 283), (1214, 322), (1181, 347), (1152, 383), (1165, 349), (1192, 331)],
    ]:
        poly(c, split(bank, .088), SNOW, .83)
    fault(c, [(1108, 185), (1116, 186), (1139, 163), (1149, 161), (1158, 151)], 1.46)
    fault(c, [(1002, 333), (1014, 322), (1029, 319), (1045, 300), (1062, 296)], 1.89)
    fault(c, [(1154, 358), (1171, 354), (1184, 336), (1218, 315)], 1.59)


def gompa(c, x, y, width, high, floors, red=False):
    """Inward-sloping whitewashed walls set into the rock, thick lintels,
    reed cornices and timber ends. Sun on the long side of each hall.
    """
    c.save()
    c.translate(x, y)
    c.scale(width/64, high/50)
    for a, b, light in [((-32, -5), (11, 0), True), ((11, 0), (32, -7), False)]:
        def at(u, v):
            q, z = mixpoint(a, b, u)
            return q*(1-.15*v), z-50*v

        value = (138, 45, 25) if red else 240
        poly(c, [a, b, at(1, 1), at(0, 1)], value if light else (57 if red else 123))
        for _ in range(56):
            u, v = random(), random()
            line(c, [at(u, v), at(u, v*uniform(.49, .98))], choice([17, 42, RICE]),
                 uniform(.22, 1.52), uniform(.04, .17))
        for i in range(floors):
            v = (.25+.85*i)/floors
            for k in range(3 if light else 2):
                u = (k+.5)/(3 if light else 2)
                w = .061 if light else .106
                h = .37/floors
                poly(c, [at(u-w, v), at(u+w, v), at(u+w, v+h),
                         at(u-w, v+h)], 10)
                line(c, [at(u-w*1.41, v+h), at(u+w*1.41, v+h)], 13, 2.31)
                line(c, [at(u, v), at(u, v+h)], 147, .89)
        for v, w, color in [(.86, 3, 24), (.91, 4, (108, 39, 22)),
                            (.98, 5, 12), (1.03, 1.2, 233), (1.05, 1.7, 24)]:
            line(c, [at(-.05, v), at(1.05, v)], color, w)
        for u in np.linspace(.02, .98, 12):
            line(c, [at(u, .97), at(u, .89)], 187, 1.12)
        line(c, [at(0, 0), at(0, 1)], 21, 1.23)
    c.restore()


def monastery(c):
    for x, y, w, h, n in [(848, 438, 37, 37, 2), (876, 414, 42, 38, 2), (916, 404, 57, 53, 3),
                          (956, 429, 37, 35, 2), (985, 445, 43, 26, 1)]:
        gompa(c, x, y, w, h, n)
    gompa(c, 917, 365, 42, 24, 1, True)
    gompa(c, 917, 341, 30, 18, 1)
    for x, y, w in [(917, 342, 54), (917, 324, 39), (917, 313, 26),
                    (867, 378, 26), (961, 393, 29)]:
        roof = sweep((x-.58*w, y-3), (x+.55*w, y-3), 4)
        poly(c, roof+[(x+w*.21, y-10), (x-w*.21, y-10)], 14)
        line(c, roof, 19, 2.4)
        line(c, [drop(p, -1.65) for p in roof], 171, .91)
        for u in (-.16, .16):
            line(c, [(x+w*u, y-9), (x+w*u, y-14)], 14, 2.16)
        if y == 313:
            line(c, [(x, y-10), (x, y-24)], 15, 1.6)
            for i in range(3):
                dab(c, x, y-13-3*i, 3-i*.71, 1.64, 10)
    for x, y, w, h, n in [(882, 449, 56, 43, 2), (943, 441, 57, 45, 2),
                          (911, 431, 46, 54, 3), (957, 451, 50, 32, 1),
                          (858, 463, 45, 32, 2)]:
        gompa(c, x, y, w, h, n)
    for x, y in [(832, 432), (978, 405)]:
        line(c, [(x, y), (x+1, y-49)], 16, 1.42)
        line(c, [(x-3, y-45), (x-6, y-32), (x-4, y-19)], RED, 3.89)


def promontory(c):
    cliff(c, [(654, 655), (737, 519), (785, 475), (813, 436), (882, 395), (941, 403),
              (982, 420), (1025, 460), (1046, 523), (1125, 602), (1114, 649)], 75, [
        (-37, [(808, 453), (789, 504), (766, 514), (736, 589)]),
        (28, [(838, 451), (821, 491), (828, 515), (783, 592)]),
        (28, [(895, 443), (868, 501), (870, 521), (864, 546)]),
        (-22, [(942, 399), (921, 466), (899, 472), (893, 541)]),
        (31, [(976, 414), (948, 478), (961, 541), (912, 617)]),
    ])
    monastery(c)
    cliff(c, [(712, 616), (804, 522), (816, 474), (851, 463), (875, 437), (908, 426),
              (943, 443), (990, 450), (1003, 476), (1007, 506), (1049, 541), (1099, 630)], 62, [
        (-42, [(851, 471), (838, 507), (835, 538), (781, 598)]),
        (36, [(875, 445), (857, 487), (859, 508), (833, 561)]),
        (-38, [(924, 437), (893, 474), (880, 554), (850, 621)]),
        (42, [(913, 445), (916, 469), (902, 499), (923, 561)]),
        (26, [(988, 451), (967, 515), (996, 583)]),
    ])
    for a, b in [((875, 439), (826, 474)), ((826, 474), (845, 486)),
                 ((845, 486), (783, 532)), ((783, 532), (855, 550))]:
        line(c, [a, b], 21, 6)
        line(c, [a, b], 201, 3.4)
        for i in range(int(hypot(a[0]-b[0], a[1]-b[1])/3)):
            p = mixpoint(a, b, random())
            line(c, [drop(p, -2), drop(p, 1.4)], 31, 1.24, .77)
    moss(c, [(906, 438), (921, 440), (944, 449), (999, 454)], 6, 41)
    moss(c, [(823, 517), (848, 493), (852, 466)], 5, 54)
    for x, y, h in [(780, 526, 63), (815, 479, 76), (989, 492, 41),
                    (1039, 548, 91), (912, 527, 38)]:
        for _ in range(11):
            cedar(c, gauss(x, 11), gauss(y, 8), h*uniform(.28, 1.07), uniform(16, 75))


def scree(c):
    # A little snow remains only between the slabs, above the tree line.
    for ridge, shade in [
        ([(1008, 604), (1107, 528), (1152, 507), (1184, 489), (1222, 448),
          (1238, 451), (1257, 429), (1321, 485), (1355, 619)], 93),
        ([(1166, 621), (1216, 571), (1296, 500), (1335, 463), (1362, 422), (1396, 391),
          (1406, 406), (1437, 423), (1464, 482), (1544, 617)], 57)
    ]:
        cliff(c, ridge, shade, [
            (k, [(a, b), (a-19, b+45), (a-26, b+86), (a-66, b+152)])
            for k, (a, b) in zip((-38, 32, -33, 17, -39, 46, -19, 21), ridge[1:])
        ], -.49)
        for a, b in zip(ridge[2:], ridge[3:]):
            for k in range(8):
                x, y = mixpoint(a, b, random())
                h = uniform(7, 37)
                axe(c, x, y, uniform(1.1, 11), h, -.7, SNOW, uniform(.43, .89))
                if random() < .31:
                    cedar(c, x, y+13, uniform(12, 31), uniform(15, 69))


def flag_line(c, start, end, bow, number):
    """Let each wind horse billow and fray independently along a slack cord."""
    def cord(t):
        return drop(mixpoint(start, end, t), 4*t*(1-t)*bow)

    line(c, [cord(t) for t in np.linspace(0, 1, 121)], 17, 1.67)
    for i in range(number):
        a = cord((i+uniform(.06, .17))/number)
        b = cord((i+uniform(.79, .94))/number)
        flutter = uniform(0, 6)
        h = uniform(20, 32)
        gust = sin(i*1.32)
        drift = .39+.16*gust-.58*max(0, (a[1]-b[1])/(b[0]-a[0]))

        def silk(u, v):
            x, y = mixpoint(a, b, u)
            x -= v*(h*drift+3.4*sin(v*5+flutter)+u*1.14)
            y += v*(h+2.9*sin(u*4+flutter+v*5)-gust*u*4)
            return x, y

        cloth = [silk(0, t) for t in np.linspace(0, 1, 10)]
        cloth += [silk(t, uniform(.88, 1.08)) for t in np.linspace(0, 1, 9)]
        cloth += [silk(1, t) for t in np.linspace(1, 0, 10)]
        tint = choice([RED, RED, (189, 47, 25), (133, 28, 18), (159, 34, 23)])
        poly(c, cloth, tint, .96)
        line(c, cloth, (91, 17, 12), .84, .81)
        for k in range(18):
            u = random()
            line(c, [silk(u, v) for v in np.linspace(0, 1, 10)], choice([17, RICE, RED]),
                 uniform(.39, 1.95), uniform(.04, .17))
        line(c, [a, b], 27, 1.18)
        line(c, [silk(u, .14) for u in np.linspace(0, 1, 9)], RICE, .84, .5)
        line(c, [silk(.19, v) for v in np.linspace(0, 1, 10)], RICE, .76, .35)
        for u in (0, 1):
            dab(c, *silk(u, 0), 1.78, 1.45, 16)
        for _ in range(4):
            u = random()
            line(c, [silk(u, .96), silk(u, uniform(1.06, 1.32))], tint, uniform(.32, 1.17))


def foreground(c):
    cliff(c, [(1066, 646), (1133, 609), (1197, 601), (1233, 561), (1255, 555),
              (1271, 526), (1328, 531), (1339, 566), (1398, 570), (1529, 644)], 55, [
        (-28, [(1208, 582), (1192, 624), (1168, 643)]),
        (32, [(1236, 561), (1217, 609), (1218, 646)]),
        (-25, [(1290, 531), (1264, 583), (1250, 638)]),
        (33, [(1313, 531), (1284, 609), (1300, 643)]),
        (-37, [(1389, 563), (1385, 598), (1354, 637)]),
    ])
    cliff(c, [(910, 646), (945, 600), (977, 596), (995, 578), (1020, 583), (1053, 621),
              (1067, 647)], 69, [(26, [(1002, 583), (993, 615), (968, 634)])])
    for x, h, w in [(751, 98, 34), (841, 122, 47), (925, 73, 44), (1032, 43, 24),
                    (1121, 41, 42), (1388, 111, 37), (1456, 138, 49)]:
        for _ in range(47):
            u = gauss(x, w*.63)
            v = uniform(613, TIDE)
            cedar(c, u, v, h*uniform(.24, 1.1), uniform(12, 62))
            bush(c, u, v-13, h*uniform(.065, .17), uniform(16, 69))
    for x, y, s in [(1011, 586, .65), (1288, 535, 1.13), (1444, 580, .71)]:
        c.save()
        c.translate(x, y)
        c.scale(s, s)
        poly(c, [(-4, 0), (4, 0), (-6, -132), (-9, -132)], 17)
        line(c, [(-2, 0), (-8, -130)], 188, 1.23)
        for v in (24, 64, 101, 110, 122):
            u = -v*.052
            line(c, [(u-3.7, -v), (u+3.3, -v)], 12, 3)
            line(c, [(u-3.7, -v+2), (u+3.3, -v+2)], 119, 1.33)
        for i in range(8):
            stone(c, gauss(0, 8), uniform(-3, 4), uniform(8, 29), uniform(3, 16), uniform(17, 67))
        c.restore()
    for x, y, w in [(1270, 535, 29), (1324, 549, 17), (1251, 559, 16)]:
        for i in range(6):
            width = w*(1-i*.13)*uniform(.84, 1.08)
            depth = width*uniform(.18, .3)
            dab(c, x, y, width*.54, depth, uniform(15, 47), 1, gauss(0, .14))
            dab(c, x-.12*width, y-depth*.6, width*.38, depth*.41, 198, .77, gauss(0, .14))
            x += gauss(0, 1.3)
            y -= depth*1.31
    flag_line(c, (1007, 509), (1280, 398), 33, 13)
    flag_line(c, (1280, 398), (1440, 500), 17, 7)
    waterstones(c, [(709, 102, 18), (788, 132, 56), (868, 92, 24), (938, 115, 42),
                    (1006, 65, 17), (1092, 52, 11), (1158, 86, 22), (1210, 94, 39),
                    (1300, 97, 41), (1361, 102, 41), (1432, 134, 55), (1491, 85, 18)])


def peaks():
    start(3308)
    c = brush((W, H), S)
    outliers(c)
    scene = ice_wash(c, .88)
    start(258)
    c = brush((W, H), S)
    high_country(c)
    scene.alpha_composite(ice_wash(c))
    spray(scene, [(877, 367, 113, 18, .57), (1361, 348, 122, 13, .51),
                  (964, 373, 136, 10, .52), (1194, 413, 231, 28, .61),
                  (1279, 388, 68, 18, .52)])
    start(893)
    c = brush((W, H), S)
    scree(c)
    scene.alpha_composite(atmosphere(image(c), 520, 73, .71))
    spray(scene, [(1169, 473, 259, 37, .74), (1409, 414, 137, 16, .22)])
    start(792)
    c = brush((W, H), S)
    c.translate(-4, -10)
    promontory(c)
    scene.alpha_composite(atmosphere(image(c), 552, 48, .66))
    spray(scene, [(956, 545, 172, 28, .64), (1145, 573, 194, 19, .67),
                  (1318, 493, 123, 14, .43)])
    start(913)
    c = brush((W, H), S)
    foreground(c)
    scene.alpha_composite(image(c))
    finish("peaks", scene)


if __name__ == "__main__":
    if len(argv) == 1 or "beacons" in argv:
        beacons()
    if len(argv) == 1 or "peaks" in argv:
        peaks()
