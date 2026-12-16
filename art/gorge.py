"""The falls and the passing canes. Draw on the same register as the capital."""
from math import atan2, cos, hypot, pi, sin
from random import choice, gauss, randint, random, uniform

import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline, PchipInterpolator

from ink import (
    H, RICE, S, W, atmosphere, bristle, bush, cedar, col, dab, give_grain, line,
    mixpoint, pinepad, poly, reflect, save_plate, seedling,
)
from paint import brush, clamp, image, noise, pixels, start


def split(path, rough=.11):
    """Break a rock edge at several scales, keeping the original corners."""
    pts = [path[0]]
    for a, b in zip(path, path[1:]):
        dx, dy = b[0]-a[0], b[1]-a[1]
        if hypot(dx, dy) > 4:
            x, y = mixpoint(a, b, uniform(.35, .65))
            d = uniform(-rough, rough)
            pts.extend(split([a, (x-d*dy, y+d*dx), b], rough)[1:])
        else:
            pts.append(b)
    return pts


def axe(c, x, y, w, h, slope, ink, alpha):
    """Press the edge of the brush into a ledge, then pull it away downhill."""
    u = x + h*slope
    v = y + h
    k = uniform(.2, .66)
    p = (x + (u-x)*k + gauss(0, .18)*w, y + h*k)
    poly(c, [(x, y), (x+w, y+h*uniform(-.16, .17)),
             (p[0]+.54*w, p[1]), (u, v), (p[0]-.17*w, p[1])], ink, alpha)
    for _ in range(3):
        b = uniform(-.45, .95)*w
        t = uniform(.26, 1.24)
        line(c, [(x+b, y), (p[0]+b*.63, p[1]), (u+b*.28, v+h*(t-1)*.31)],
             ink, uniform(.15, .96), alpha*uniform(.5, 1.3))


def cliff(c, rim, value, faults, slope=-.24):
    """Overlapping washes, with light catching the left edges of the stone."""
    c.save()
    edge = split(rim, .165)
    col(c, value)
    for p in edge:
        c.line_to(*p)
    c.close_path()
    c.fill_preserve()
    c.clip()
    x, y = zip(*rim)
    area = (max(x)-min(x))*(max(y)-min(y))
    for size, density in ((69, 820), (26, 112), (9, 40)):
        for _ in range(int(area/density)):
            u, v = uniform(min(x), max(x)), uniform(min(y)-size*.5, max(y))
            tone = choice((13, 26, value*.56, value*1.24, 165, 228))
            tilt = slope + .16*sin(u*.041+v*.015) + gauss(0, .1)
            axe(c, u, v, size*uniform(.05, .52), size*uniform(.28, 1.62),
                tilt, tone, uniform(.025, .25))
    for width, trace in faults:
        path = split(trace, .18)
        flank = [(x+width*uniform(.72, 1.12), y+uniform(-5, 8)) for x, y in path]
        poly(c, path+flank[::-1], 15 if width > 0 else 218, .37)
        for x, y in path:
            w = width*uniform(.04, .54)
            axe(c, x, y, w, abs(width)*uniform(.26, 1.84), slope,
                choice([5, 12, 47] if width > 0 else [139, 222]), uniform(.13, .69))
        line(c, [(x-1.8, y) for x, y in path], 218, 1.36, .48)
        line(c, path, 12, uniform(.62, 2.14), .86)
    c.restore()
    line(c, edge, 21, 1.21, .8)
    for x, y in edge:
        if random() < .47:
            dab(c, x, y, uniform(.4, 5), uniform(.22, 1.42), 14, uniform(.21, .82), -.48)


def stone(c, x, y, w, h, ink):
    """A broken toe of cliff; y is its contact with the water."""
    a, b = x-.5*w, x+.5*w
    p = x+uniform(-.35, .13)*w, y-h
    q = p[0]+uniform(.09, .33)*w, y-h*uniform(.78, 1.06)
    left = a+uniform(0, .15)*w, y-h*uniform(.33, .74)
    right = b-uniform(-.06, .22)*w, y-h*uniform(.25, .74)
    rim = split([(a, y), left, p, q, right, (b, y)], .18)
    toe = [] if y >= 608 else split([(b, y), (x-.18*w, y+h*.38), (a, y)], .2)
    poly(c, rim+toe, ink)
    poly(c, split([(a, y), left, p, q, (x-.18*w, y-.2*h)], .16), 207, .36)
    for _ in range(int(w*.56)):
        u, v = choice(rim)
        axe(c, u, v, w*uniform(.012, .19), (y-v)*random(), -.29,
            choice([11, 16, 34, 57, 179, 219]), uniform(.16, .62))
    line(c, rim, 22, uniform(.46, 1.6), .9)
    if not toe:
        dab(c, x, y, .59*w, uniform(.48, 1.72), 21, .75)


def pine(c, x, y, breadth, height, shade):
    """A crooked crown leaning out over the precipice."""
    c.save()
    c.translate(x, y)
    c.scale(breadth, height)
    for limb in [
        [(10, 1, .6), (1, -5, 3.4), (-8, -20, 2.5), (-5, -29, 2.1),
         (-9, -37, 2.2), (-22, -44, 1.2), (-31, -55, .17)],
        [(-6, -25, 2), (-21, -20, 1.45), (-40, -30, .86), (-59, -31, .27)],
        [(-33, -28, 1.1), (-46, -21, .81), (-53, -21, .13)],
        [(-20, -20, .97), (-25, -27, .76), (-26, -35, .12)],
        [(-6, -31, 1.75), (7, -32, 1.25), (17, -40, .34)],
        [(-12, -39, 1.47), (-17, -51, .9), (-12, -61, .27)],
        [(1, -5, 1.9), (-10, -1, 1.11), (-19, 6, .17)],
    ]:
        bristle(c, limb, shade, 1, .22)
    for px, py, r, h, air in [
        (-38, -55, 22, 7, -.08), (-16, -59, 17, 10, .14), (-4, -52, 14, 6, -.06),
        (-7, -41, 12, 7, .07), (14, -39, 16, 8, .22), (-58, -31, 22, 9, -.09),
        (-38, -34, 15, 8, .13), (-55, -20, 13, 5, -.23), (-27, -34, 12, 6, -.09),
    ]:
        pinepad(c, px, py, r*uniform(.6, 1.26), h, air, shade+uniform(-5, 11))
    c.restore()


def blade(c, x, y, angle, length, width, bend, ink, alpha, detail=False):
    """Press near the root, roll onto the point, lift the brush."""
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    col(c, ink, alpha)
    c.move_to(0, 0)
    heel = uniform(.16, .36) if detail else .19
    point = uniform(.27, .65) if detail else .4
    c.curve_to(length*heel, bend-width*.83, length*point, bend-width*.54, length, 0)
    c.curve_to(length*(point+.01), bend+width*.32, length*(heel+.06), bend+width, 0, 0)
    c.fill()
    if detail:
        # A few hairs keep going as the brush runs dry.
        for _ in range(randint(4, 13)):
            offset = uniform(-.63, .48)*width
            bristle(c, [(0, 0, .11), (length*.24, bend*.72+offset, uniform(.16, .83)),
                        (length*.53, bend*.59+offset*.8, uniform(.22, .85)),
                        (length*uniform(.85, 1.08), gauss(0, .9), .012)],
                    choice([4, 6, 7, 19, 74, 136]), uniform(.09, .51)*alpha, .26)
    c.restore()


def grove(c, x, y, span, height, count, lean, ink):
    """Young canes on a ledge, with the foliage in loose tiers."""
    for j in range(count):
        u = uniform(-1, 1)
        foot = (x+.5*span*u, y+gauss(0, 7))
        h = height*(1.-.24*u*u)*uniform(.46, 1.08)
        nod = lean+.13*u+gauss(0, .093)
        tip = foot[0]+h*nod, foot[1]-h
        tone = max(9, ink+gauss(0, 15))
        w = uniform(.009, .019)*h
        bend = gauss(0, .032)*h
        path = [(foot[0]+t*h*nod+bend*t*(1-t)*4, foot[1]-t*h)
                for t in (0, .24, .46, .67, .83, .94, 1.)]
        for k, (a, b) in enumerate(zip(path, path[1:])):
            line(c, [a, b], tone, w*(1-.145*k), uniform(.76, 1.))
            dab(c, *b, w*(.94-.124*k), w*.29, tone, .9, nod)
            if k == 0 or (k < 4 and random() < .3):
                continue
            sign = (-1)**(k+j)
            tx, ty = (tip[0]+gauss(0, .04)*h, tip[1]) if k == 5 else (
                b[0]+sign*h*uniform(.053, .166), b[1]-uniform(.04, .146)*h)
            fork = mixpoint(b, (tx, ty-.04*h), .54)
            line(c, [b, fork, (tx, ty)], tone, .82, .92)
            for _ in range(randint(6, 12)):
                px, py = mixpoint(fork, (tx, ty), uniform(-.04, 1.07))
                a = uniform(-1.1, 1.52)
                l = h*uniform(.048, .119)
                blade(c, px, py, a if sign > 0 else pi-a, l, l*uniform(.1, .21),
                      -.17*l*sign, tone, uniform(.55, 1))


def moss(c, path, size, shade):
    for x, y in split(path):
        if random() < .24:
            r = uniform(.21, 1.21)*size
            bush(c, x, y, r, uniform(11, shade), 39)
            if random() < .53:
                seedling(c, x, y, uniform(1.7, 4)*r, uniform(13, shade), .91)
        else:
            for _ in range(6):
                dab(c, x+gauss(0, 2), y+gauss(0, 3), uniform(.3, 2.8), uniform(.25, 2),
                    uniform(11, shade), uniform(.3, .95), uniform(-1.2, 1.2))


def fall(c, course, density=1.):
    """Threads of reserved white. Course gives the centre, drop and half-width."""
    first, last = course[0][1], course[-1][1]
    y = np.arange(first, last+.5, .85)
    t = (y-first)/(last-first)
    xs, ys, rs = zip(*course)
    x, r = PchipInterpolator(ys, list(zip(xs, rs)))(y).T
    n = len(y)
    # Wash behind the individual hairs; veil parts over the teeth in the lip.
    bristle(c, course, 185, .76*density, .085)
    for _ in range(int(max(rs)*6)+18):
        u = uniform(-1.31, 1.34)
        a = max(0, 1.5-abs(u))
        q = noise((n, 1), 37, 5, .56).ravel()
        drift = gauss(0, .18)
        thread = x+r*(u+t*t*drift+.022*q)+q*(.48+1.4*t*t)
        begin = int(n*random()**5*.95)
        end = min(n, begin+int(n*uniform(.13, 1.31)))
        color = choice([RICE, (253, 252, 245), (244, 244, 236), 206, 227, 159])
        line(c, list(zip(thread[begin:end], y[begin:end])), color, uniform(.23, 2.48),
             min(.93, a*uniform(.18, .92))*density)
    for _ in range(int(rs[0]*.9)):
        u = uniform(-1.09, 1.1)
        end = int(n*uniform(.1, .73))
        xs = x+r*(u+gauss(0, .14)*t)
        bristle(c, [(xs[0], y[0], uniform(.16, 1.47)), (xs[end//2], y[end//2], .49),
                    (xs[end], y[end], .03)], 40, uniform(.14, .57))
    for _ in range(int(22+last-first)):
        i = randint(0, n-1)
        distance = r[i]*choice([-1, 1])*uniform(.82, 1.68)
        dab(c, x[i]+distance, y[i], uniform(.16, .94), uniform(.38, 3.7),
            RICE, uniform(.19, .93)*density, gauss(0, .084))
    for _ in range(int(max(rs)*6)):
        u = gauss(0, 1.)
        dab(c, x[-1]+u*r[-1], last-abs(gauss(0, 6)), uniform(.25, 3.1),
            uniform(.23, 1.94), RICE, uniform(.27, .98), u*.38)


def spray(plate, clouds):
    """Diffuse spray into the ink, in broken banks at each impact."""
    box = (600*S, 325*S, W*S, 690*S)
    tile = plate.crop(box)
    w, h = tile.size
    x = (np.arange(w, dtype='f')+box[0])/S
    y = (np.arange(h, dtype='f')[:, None]+box[1])/S
    billows = noise(tile.size, 27*S, 6, .72, 1.5)
    wind = noise(tile.size, 89*S, 6, .61, 7.)
    mist = np.zeros((h, w), dtype='f')
    for u, v, rx, ry, opacity in clouds:
        a = (x-u)/rx+.074*billows
        b = (y-v)/ry+.22*wind+.12*billows
        mist += opacity*np.exp(-a*a-b*b)
    fog = Image.new('RGBA', tile.size, RICE)
    fog.putalpha(pixels(255*clamp(mist*(.93+.15*billows+.14*wind))))
    plate.alpha_composite(fog, box[:2])


def headwaters(c):
    # The cleft against the sun; shadow on the right of the long white drop.
    cliff(c, [(832, 572), (925, 433), (952, 353), (970, 347), (984, 313),
              (997, 308), (1005, 288), (1028, 281), (1043, 289), (1072, 294),
              (1092, 287), (1107, 252), (1125, 247), (1143, 229), (1151, 234),
              (1165, 274), (1172, 275), (1170, 286), (1187, 298), (1197, 349),
              (1234, 411), (1224, 584)], 74, [
        (-27, [(1024, 284), (1022, 315), (1004, 348), (1006, 407)]),
        (16, [(1008, 291), (987, 354), (973, 390), (963, 441)]),
        (39, [(1041, 302), (1024, 360), (1001, 448)]),
        (55, [(1085, 297), (1079, 329), (1088, 369), (1079, 407), (1064, 467)]),
        (-26, [(1141, 237), (1138, 283), (1118, 307), (1120, 348), (1102, 371)]),
        (22, [(1150, 231), (1148, 267), (1156, 289), (1143, 289), (1130, 346)]),
        (25, [(1171, 278), (1163, 337), (1135, 381), (1122, 445)]),
        (-21, [(1184, 314), (1176, 363), (1159, 382), (1144, 454)]),
    ])
    for _ in range(50):
        x = uniform(1005, 1097)
        seedling(c, x, 295, uniform(5, 27)*(1-.57*sin(pi*(x-1005)/92)),
                 uniform(20, 73), uniform(.47, .94))
    fall(c, [(1088, 301, 2.4), (1081, 319, 2), (1077, 367, 2), (1070, 431, 6)], .72)
    fall(c, [(1059, 296, 16), (1053, 311, 20), (1047, 345, 18),
             (1046, 391, 17), (1042, 440, 25), (1033, 489, 32)])
    fall(c, [(1040, 300, 2.8), (1020, 348, 3), (1018, 388, 2),
             (1011, 447, 5), (1007, 484, 11)], .84)
    moss(c, [(975, 345), (992, 311), (1008, 283), (1026, 285), (1045, 299)], 7, 42)
    moss(c, [(1075, 298), (1096, 293), (1108, 252), (1151, 233)], 7, 37)
    moss(c, [(1151, 237), (1167, 292), (1196, 309), (1199, 343)], 9, 48)
    moss(c, [(1092, 371), (1126, 359), (1140, 318)], 6, 26)
    for x, y, h in [(1002, 298, 41), (1014, 287, 37), (1105, 269, 23),
                    (1147, 236, 15), (1162, 266, 33), (1171, 286, 31)]:
        cedar(c, x, y, h, 18)
    pine(c, 1129, 248, 1.24, .84, 12)

    start(885)
    cliff(c, [(1083, 527), (1115, 443), (1112, 417), (1143, 356), (1171, 349),
              (1184, 362), (1208, 363), (1231, 324), (1249, 317), (1263, 332),
              (1261, 364), (1277, 389), (1299, 458), (1372, 605), (1042, 609)], 92, [
        (24, [(1161, 352), (1152, 402), (1129, 432), (1124, 465), (1090, 537)]),
        (-21, [(1163, 370), (1169, 402), (1142, 456), (1137, 491)]),
        (38, [(1203, 362), (1200, 400), (1171, 486), (1145, 546)]),
        (-28, [(1254, 338), (1237, 385), (1221, 400), (1214, 439), (1170, 537)]),
        (29, [(1264, 344), (1257, 404), (1230, 451)]),
    ], -.41)
    fall(c, [(1194, 360, 8), (1185, 374, 10), (1176, 405, 8),
             (1171, 462, 6), (1155, 511, 11), (1150, 551, 18)], .93)
    fall(c, [(1206, 363, 2), (1195, 407, 3), (1191, 447, 2), (1183, 485, 7)], .7)
    moss(c, [(1119, 417), (1142, 356), (1176, 352)], 6, 36)
    moss(c, [(1202, 363), (1226, 335), (1243, 320), (1264, 341), (1280, 406)], 10, 43)
    pine(c, 1246, 319, -.43, .67, 37)


def terraces(c):
    # A shelf of rock breaks the upper stream into three unequal curtains.
    cliff(c, [(876, 615), (911, 416), (963, 413), (978, 470), (996, 486),
              (1044, 496), (1063, 478), (1082, 451), (1106, 422), (1139, 429),
              (1128, 458), (1134, 489), (1115, 517), (1127, 535), (1171, 549),
              (1185, 627), (917, 635)], 64, [
        (32, [(984, 485), (959, 532), (962, 557), (926, 601)]),
        (41, [(1032, 495), (1022, 536), (982, 608)]),
        (-16, [(1118, 430), (1086, 468), (1082, 491), (1054, 556)]),
        (26, [(1115, 460), (1107, 507), (1086, 529), (1075, 577)]),
        (-26, [(1136, 539), (1097, 594), (1094, 627)]),
    ])
    moss(c, [(1064, 479), (1081, 472), (1093, 452), (1116, 431), (1137, 428)], 8, 32)
    moss(c, [(1131, 453), (1118, 512), (1138, 541)], 5, 54)
    fall(c, [(1013, 488, 20), (998, 504, 23), (996, 535, 24), (988, 559, 32),
             (965, 591, 28), (960, 633, 43)])
    fall(c, [(1049, 493, 9), (1042, 511, 9), (1046, 541, 12),
             (1059, 565, 17), (1056, 583, 23)])
    fall(c, [(1144, 548, 5), (1122, 565, 9), (1111, 600, 7), (1103, 629, 17)], .91)
    for x, y, w, h in [(1028, 553, 38, 28), (1012, 566, 46, 16), (1034, 580, 37, 27),
                       (987, 571, 31, 8), (1076, 589, 76, 26), (1041, 588, 52, 15),
                       (961, 590, 62, 25), (1026, 608, 74, 28),
                       (1093, 611, 54, 22), (1085, 621, 61, 20), (985, 581, 34, 9)]:
        stone(c, x, y, w, h, uniform(34, 89))
    fall(c, [(1039, 567, 11), (1025, 575, 12), (1012, 594, 16), (1006, 631, 30)])
    fall(c, [(1061, 578, 4), (1052, 601, 5), (1047, 638, 14)], .78)
    fall(c, [(973, 583, 7), (948, 595, 11), (933, 632, 19)], .92)


def banks(c):
    cliff(c, [(672, 637), (749, 588), (794, 567), (816, 523), (853, 509),
              (889, 463), (904, 410), (926, 392), (955, 341), (981, 352),
              (984, 398), (1001, 424), (990, 454), (992, 488), (948, 547),
              (910, 639)], 96, [
        (-23, [(969, 352), (947, 402), (918, 434), (904, 497)]),
        (35, [(966, 350), (961, 409), (938, 458), (949, 495), (913, 597)]),
        (16, [(992, 430), (982, 484), (948, 544)]),
        (-25, [(910, 412), (904, 456), (883, 463), (863, 534)]),
    ])
    moss(c, [(854, 516), (902, 421), (935, 388), (959, 345), (981, 356)], 9, 48)
    moss(c, [(995, 437), (989, 485), (961, 494), (948, 543)], 6, 38)
    pine(c, 966, 354, .74, .52, 14)
    grove(c, 869, 563, 102, 205, 23, -.16, 24)
    grove(c, 929, 518, 53, 116, 12, .04, 23)
    grove(c, 779, 611, 71, 120, 17, -.16, 55)

    cliff(c, [(1120, 632), (1166, 546), (1193, 461), (1214, 467), (1253, 401),
              (1277, 389), (1303, 412), (1333, 424), (1349, 476), (1395, 500),
              (1421, 567), (1546, 632)], 81, [
        (-32, [(1288, 404), (1241, 447), (1226, 498), (1184, 573)]),
        (35, [(1283, 401), (1280, 457), (1270, 463), (1262, 526)]),
        (38, [(1334, 422), (1310, 486), (1271, 529), (1258, 580)]),
        (-32, [(1399, 511), (1355, 543), (1345, 595)]),
    ], -.39)
    moss(c, [(1264, 413), (1281, 394), (1329, 418), (1352, 478), (1394, 503)], 10, 51)
    grove(c, 1356, 563, 96, 194, 23, .13, 39)
    grove(c, 1251, 541, 69, 196, 17, .16, 17)
    grove(c, 1440, 607, 71, 97, 13, .16, 61)
    for x, y, h in [(742, 621, 81), (819, 572, 73), (930, 538, 71),
                    (1192, 550, 53), (1393, 588, 119), (1472, 617, 67)]:
        for _ in range(7):
            cedar(c, x+gauss(0, 14), y+gauss(0, 6), h*uniform(.35, 1.23),
                  uniform(16, 67))


def foot(c):
    for x, y, w, h in [(726, 644, 87, 22), (792, 641, 133, 53), (858, 640, 153, 93),
                       (909, 636, 105, 113), (1101, 637, 87, 32), (1180, 631, 103, 85),
                       (1251, 628, 151, 105), (1358, 640, 203, 80), (1458, 638, 113, 35)]:
        for _ in range(17):
            t = uniform(-.5, .5)
            u = x+w*t
            v = y-h*uniform(.31, .9)*(1-t*t)
            if random() < .82:
                bush(c, u, v, h*uniform(.11, .41), uniform(14, 66))
            else:
                cedar(c, u, v+h*.17, h*uniform(.33, .91), uniform(16, 53))
        stone(c, x, y, w*1.17, h*.68, uniform(31, 79))
        for _ in range(16):
            stone(c, x+uniform(-.58, .58)*w, y+gauss(0, 3),
                  uniform(.07, .48)*w, uniform(.06, .61)*h, uniform(28, 100))
    grove(c, 845, 628, 97, 174, 14, -.21, 19)
    grove(c, 1188, 618, 64, 161, 14, -.15, 21)
    for _ in range(178):
        x = uniform(675, 1538)
        w = uniform(2, 42)*(1-.65*abs(x-1083)/467)
        y = 644+gauss(0, 2.5)
        if 909 < x < 1120:
            w *= .52
        stone(c, x, y, w, w*uniform(.09, .6), uniform(18, 94))
    for x, w, h in [(953, 41, 15), (968, 24, 10), (992, 19, 8),
                    (1039, 31, 12), (1051, 17, 6), (1073, 38, 21)]:
        stone(c, x, 646+gauss(0, 1.5), w, h, uniform(21, 64))
    for _ in range(1250):
        x = uniform(669, 1542)
        y = 645+gauss(0, 4.1)
        v = choice([15, 21, 46, 112, 196, RICE, RICE])
        dab(c, x, y, uniform(1, 22), uniform(.12, 1.25), v, uniform(.17, .81), gauss(0, .014))


def gorge():
    start(4826)
    c = brush((W, H), S)
    headwaters(c)
    scene = atmosphere(image(c), 474, 55, .62)
    spray(scene, [(1036, 464, 44, 47, .54), (1064, 472, 184, 19, .48)])
    start(727)
    c = brush((W, H), S)
    terraces(c)
    scene.alpha_composite(image(c))
    spray(scene, [(1031, 485, 78, 13, .82), (1151, 541, 57, 26, .76),
                  (1009, 566, 87, 20, .62), (977, 603, 63, 32, .51)])
    start(989)
    c = brush((W, H), S)
    banks(c)
    scene.alpha_composite(atmosphere(image(c), 531, 56, .72))
    scene = atmosphere(scene, 562, 53, .33)
    spray(scene, [(984, 626, 133, 19, .86), (1036, 632, 175, 8, .7),
                  (889, 516, 88, 31, .34), (1251, 502, 139, 19, .32)])
    start(243)
    c = brush((W, H), S)
    foot(c)
    scene.alpha_composite(atmosphere(image(c), 587, 22, .34))
    spray(scene, [(1017, 638, 102, 7, .56), (957, 626, 44, 19, .54)])
    scene = give_grain(scene, 1.23, 1.52)
    x = np.arange(W*S, dtype='f')/S
    fade = clamp(np.minimum((x-636)/229, (1560-x)/246))
    scene.putalpha(pixels(np.asarray(scene.getchannel("A"))*fade*fade*(3-2*fade)))
    save_plate("gorge", reflect(scene, 646))


def cane(c, joints, shade, alpha):
    """Separate pulls between nodes. Shape each cane right up to the brush lifts."""
    for (x, y, foot), (u, v, neck) in zip(joints, joints[1:]):
        c.save()
        c.translate(x, y)
        c.rotate(atan2(u-x, y-v))
        rise = hypot(u-x, v-y)
        bow = uniform(-.12, .13)*foot
        bristle(c, [(0, -1, foot*1.02), (bow, -.29*rise, foot*.85),
                    (bow, -.69*rise, neck*.89), (0, 1-rise, neck*1.06)],
                shade, alpha, .037)
        for _ in range(int(8*foot)):
            d = uniform(-.92, .93)
            begin = random()**3*.76
            end = uniform(begin+.04, 1)
            length = end-begin
            hairs = []
            for t in np.linspace(begin, end, 9):
                r = (foot+t*(neck-foot))*(1-.17*sin(pi*t))
                hairs.append((d*r+bow*sin(pi*t)+gauss(0, .14), -1-t*(rise-3)))
            value = choice([98, 144, 61, 210]) if d < -.21 else choice([11, 6, 13, 55])
            line(c, hairs, value, uniform(.14, 1.35), alpha*uniform(.06, .34)*(.95-.4*length))
        # White gap and a crescent of dark pigment left by the next stroke.
        c.translate(0, -rise)
        r = max(neck, 1)
        bristle(c, [(-r*1.26, -.18*r, .1), (-r, .04*r, .14*r),
                    (.26*r, .19*r, .2*r), (1.19*r, .03*r, .08*r)], 9, alpha)
        for side in (-1, 1):
            bristle(c, [(side*r*.72, .13*r, .12*r), (side*r, -.1*r, .16*r),
                        (side*r*uniform(1.19, 1.67), -r*uniform(.49, .97), .01)], 10, alpha)
        c.restore()


def fans(c, ink, alpha, branches):
    """Sketch the twigs first, then the pairs and fans of tapering leaves."""
    for weight, points, tips in branches:
        end = len(points)-1
        bristle(c, [(x, y, weight*(1-.81*i/end)) for i, (x, y) in enumerate(points)],
                ink, alpha, .136)
        # Leaf stems start on the bowed twig, not on the chord between joints.
        d = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
        twig = CubicSpline(d, points)
        for j, (u, v) in enumerate(tips):
            root = twig(d[-1]-j*uniform(.09, .25)*(d[-1]-d[-2]))
            stem = mixpoint(root, (u, v), uniform(.018, .12))
            line(c, [root, stem], ink, uniform(.63, 1.38), alpha)
            x, y = stem
            length = hypot(u-x, v-y)
            angle = atan2(v-y, u-x)
            bend = -length*(uniform(.06, .27)*cos(angle)+gauss(0, .07))
            value = max(4, gauss(ink, 8))
            blade(c, x, y, angle, length, length*uniform(.099, .19), bend,
                  value, alpha*uniform(.68, 1), True)


def bamboo():
    start(3184)
    c = brush((W, H), S)
    # A washed-out third culm, caught between the two nearer, darker ones.
    cane(c, [(1543, 1045, 9), (1474, 869, 8), (1425, 716, 6.3), (1389, 586, 5),
             (1354, 484, 3), (1320, 399, 1.5), (1291, 346, .28)], 32, .5)
    fans(c, 35, .62, [
        (1, [(1320, 399), (1306, 372), (1291, 346)], [(1237, 281), (1262, 265), (1230, 329)]),
        (1.1, [(1354, 484), (1349, 420), (1364, 370)], [(1363, 305), (1396, 318), (1419, 351)]),
        (.9, [(1389, 586), (1360, 547), (1304, 534)], [(1221, 563), (1268, 571), (1243, 521)]),
        (1, [(1320, 399), (1328, 346), (1318, 311)], [(1278, 262), (1324, 274), (1286, 309)]),
        (.8, [(1349, 420), (1364, 398), (1393, 388)], [(1448, 384), (1432, 422)]),
        (1.4, [(1425, 716), (1451, 654), (1476, 636)], [(1540, 606), (1503, 565), (1553, 647)]),
        (1.2, [(1474, 869), (1419, 806), (1368, 785)], [(1281, 783), (1300, 821), (1348, 834)]),
    ])
    cane(c, [(1288, 1035, 10), (1328, 857, 9), (1360, 704, 7.8), (1396, 571, 6),
             (1423, 468, 4.2), (1434, 404, 2.2), (1429, 360, .74)], 18, .89)
    fans(c, 16, .93, [
        (1.6, [(1423, 468), (1434, 404), (1429, 360), (1417, 323)],
         [(1362, 276), (1374, 310), (1398, 262)]),
        (1.2, [(1429, 360), (1431, 325), (1442, 302)], [(1458, 247)]),
        (1.3, [(1434, 404), (1456, 369), (1482, 358)], [(1553, 329), (1540, 377), (1520, 401)]),
        (.8, [(1456, 369), (1458, 347), (1468, 328)], [(1494, 276), (1529, 303)]),
        (.9, [(1429, 360), (1403, 340), (1376, 343)], [(1308, 379), (1331, 393), (1307, 344)]),
        (1.8, [(1423, 468), (1447, 447), (1477, 439), (1506, 448)],
         [(1534, 523), (1554, 497), (1556, 454), (1547, 435)]),
        (1.3, [(1477, 439), (1494, 423), (1514, 425)], [(1546, 435), (1558, 407)]),
        (1.1, [(1447, 447), (1470, 454), (1483, 473)], [(1491, 549), (1515, 527), (1476, 516)]),
        (1.8, [(1396, 571), (1376, 524), (1369, 492)], [(1320, 419), (1316, 445)]),
        (2, [(1360, 704), (1332, 658), (1295, 625), (1259, 607)],
         [(1183, 566), (1192, 625), (1219, 677)]),
        (1.3, [(1295, 625), (1279, 600), (1269, 575)], [(1215, 505), (1274, 493)]),
        (1.9, [(1328, 857), (1353, 808), (1390, 782), (1440, 777)],
         [(1530, 810), (1511, 839), (1525, 762)]),
        (1.2, [(1390, 782), (1416, 752), (1463, 738)], [(1547, 739)]),
        (1.2, [(1353, 808), (1374, 805), (1399, 819)], [(1478, 896), (1454, 907), (1482, 851)]),
    ])
    # The longest stroke bows further into the picture at each node.
    cane(c, [(1488, 1043, 14), (1407, 868, 12.5), (1334, 707, 11), (1270, 573, 9),
             (1209, 463, 6.4), (1155, 390, 4), (1100, 345, 1.9), (1042, 322, .3)], 9, .98)
    fans(c, 10, 1, [
        (1.9, [(1100, 345), (1066, 329), (1042, 322), (981, 309)],
         [(861, 345), (897, 303), (916, 375)]),
        (1.2, [(1042, 322), (1012, 301), (969, 292)], [(941, 259), (862, 289)]),
        (1, [(1066, 329), (1024, 339), (989, 369)], [(947, 433), (913, 401)]),
        (.9, [(1012, 301), (999, 285), (975, 266)], [(918, 250)]),
        (2.2, [(1155, 390), (1136, 363), (1122, 324), (1093, 290)],
         [(1034, 253), (1016, 285), (1074, 242)]),
        (1.4, [(1122, 324), (1120, 307), (1123, 292)], [(1110, 259)]),
        (1.3, [(1136, 363), (1121, 371), (1101, 392)], [(1063, 447), (1088, 452)]),
        (2.5, [(1209, 463), (1199, 407), (1209, 366), (1238, 330)],
         [(1295, 292), (1301, 347), (1278, 373)]),
        (1.5, [(1209, 366), (1204, 337), (1187, 312)], [(1119, 256), (1160, 266)]),
        (1.3, [(1199, 407), (1216, 384), (1251, 381)], [(1326, 390), (1300, 433), (1268, 441)]),
        (2.2, [(1209, 463), (1173, 438), (1138, 440)], [(1068, 468), (1078, 493), (1106, 514)]),
        (2.6, [(1270, 573), (1227, 542), (1174, 535), (1120, 552)],
         [(1053, 625), (1074, 655), (1039, 596), (1089, 609)]),
        (1.9, [(1174, 535), (1145, 517), (1109, 526)], [(1043, 532), (1052, 557)]),
        (1.2, [(1227, 542), (1194, 549), (1166, 571)], [(1118, 650), (1161, 643)]),
        (2.4, [(1270, 573), (1273, 524), (1303, 490)], [(1395, 492), (1359, 536)]),
        (2.1, [(1334, 707), (1343, 672), (1370, 643), (1416, 626)],
         [(1485, 553), (1517, 603), (1515, 649)]),
        (1.3, [(1370, 643), (1389, 644), (1421, 662)], [(1503, 725), (1432, 743)]),
        (1.2, [(1416, 626), (1435, 629), (1464, 644)], [(1525, 717), (1545, 668)]),
        (2.8, [(1407, 868), (1356, 803), (1275, 766), (1206, 761), (1143, 782)],
         [(1020, 844), (1036, 793), (1058, 891), (1109, 848)]),
        (1.8, [(1206, 761), (1182, 737), (1142, 718)], [(1042, 698), (1089, 673)]),
        (1.1, [(1142, 718), (1108, 716), (1077, 729)], [(978, 777), (970, 717), (1020, 797)]),
        (1.7, [(1206, 761), (1176, 789), (1153, 831)], [(1101, 933), (1147, 920)]),
        (.9, [(1153, 831), (1163, 851), (1162, 881)], [(1165, 962), (1190, 940)]),
        (1.9, [(1275, 766), (1255, 735), (1212, 715)], [(1151, 664), (1137, 704), (1126, 741)]),
        (2.1, [(1356, 803), (1319, 801), (1268, 829)], [(1184, 853), (1193, 890), (1240, 914)]),
        (1.4, [(1319, 801), (1314, 823), (1291, 864)], [(1218, 958), (1278, 966)]),
    ])
    save_plate("bamboo", give_grain(image(c), 1.04, 1.76))


if __name__ == "__main__":
    gorge()
    bamboo()
