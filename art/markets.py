"""The canal exchanges, the weighing house and the pagoda works.

Run with a plate name to reprint just that stretch of shore.  Coordinates are
those of ink.py's uncropped handscroll; all three landings meet the same tide.
"""
from math import atan2, cos, hypot, pi, sin
from random import choice, gauss, randint, random, uniform
from sys import argv

import numpy as np

import ink
from ink import (
    H, RED, RICE, S, W, atmosphere, bristle, bush, cedar, dab, drop, fortwall,
    line, mixpoint, poly, spur, sweep, village,
)
from paint import brush, clamp, image, pixels, start
from village import bands, black_pine, boathouse, jetty, lantern, nets, traveller

TIDE = 646


def print_shore(name, layers):
    """Let the ink recede in veils between distances, not over the whole print."""
    scene = None
    for draw, seed, level, reach, fog, depth in layers:
        start(seed)
        c = brush((W, H), S)
        draw(c)
        wash = atmosphere(image(c), level, reach, fog)
        if depth < 1:
            air = clamp((TIDE-8-np.arange(H*S)[:, None]/S)/121)
            wash.putalpha(pixels(np.asarray(wash.getchannel("A")) * depth*air*air*(3-2*air)))
        if scene is None:
            scene = wash
        else:
            scene.alpha_composite(wash)
    foam = clamp((TIDE+7-np.arange(H*S)[:, None]/S)/11)
    scene.putalpha(pixels(np.asarray(scene.getchannel("A")) * foam))
    plate = ink.reflect(ink.give_grain(scene, 1.05, 1.45), TIDE)
    x = np.arange(W*S)/S
    f = clamp(np.minimum((x-627)/167, (1583-x)/178))
    plate.putalpha(pixels(np.asarray(plate.getchannel("A")) * f*f*(3-2*f)))
    ink.save_plate(name, plate)


def timber(c, a, b, w, value=18, light=147):
    """A split brush, leaving the lit face on the upper/left edge of the beam."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    c.save()
    c.translate(*a)
    c.rotate(atan2(dy, dx))
    length = hypot(dx, dy)
    sign = 1 if dy > abs(dx) or dx < -abs(dy) else -1
    stroke = [(0, 0), (.38*length, gauss(0, .055*w)), (length, 0)]
    line(c, stroke, value, w)
    line(c, [drop(p, sign*w*.26) for p in stroke], light, .23*w, .84)
    for _ in range(int(w)):
        u = uniform(-.41, .41)*w
        s = uniform(0, length*.9)
        line(c, [(s, u), (s+uniform(.04, .7)*(length-s), u+.08*w)],
             choice([7, 12, light]), uniform(.18, .84), uniform(.22, .78))
    c.restore()


def cedars(c, x, y, spread, height, count, shade):
    for _ in range(count):
        t = uniform(-1, 1)
        cedar(c, x+t*spread, y+gauss(0, 5),
              height*(1-.39*t*t)*uniform(.31, 1.19), shade*uniform(.59, 1.42))


def wind_pine(c, x, y, w, h):
    """The wide foot of the trunk survives the wash. A negative width turns it."""
    c.save()
    c.translate(x, y)
    c.scale(w/100, h/100)
    black_pine(c, [
        ([(9,3,7), (-2,-18,6), (2,-41,5), (-12,-57,4.1), (-12,-73,3.2),
          (-27,-77,2.4), (-38,-87,1.1), (-53,-85,.2)], (28,11,-.06)),
        ([(-8,-53,3.5), (-36,-57,2.6), (-43,-68,.9), (-61,-67,.2)], (24,10,.04)),
        ([(-35,-57,2.6), (-46,-48,1.3), (-64,-53,.2)], (30,9,.04)),
        ([(-1,-24,3.2), (16,-32,1.8), (19,-43,.7), (35,-45,.2)], (26,9,-.08)),
        ([(1,-36,3.3), (-15,-30,2), (-28,-39,.8), (-34,-38,.1)], (16,7,.16)),
        ([(-10,-73,2), (7,-66,1.5), (15,-76,.3)], (17,9,.12)),
        ([(-26,-77,2.4), (-18,-91,1.6), (-21,-95,1), (-13,-102,.2)], (20,10,.08)),
        ([(-11,-56,1.4), (1,-53,1), (16,-59,.1)], (22,7,.12)),
    ])
    c.restore()


def verge(c, x, y, w, h, shade=44):
    """Knots of brush along ledges; leave an irregular seam at the stone."""
    for _ in range(int(w*.52)):
        u = uniform(-.5, .5)
        r = uniform(.08, .45)*h
        v = y-r*.45-h*uniform(-.11, .74)*(1-3.8*u*u)
        bush(c, x+w*u, v, r, shade*uniform(.4, 1.79), 17)


def tide(c, *banks):
    for a, b in banks:
        for _ in range(int((b-a)*1.6)):
            x, y = uniform(a, b), gauss(TIDE-2, 3.3)
            dab(c, x, y, uniform(.4, 20), uniform(.14, 1.15),
                choice([13, 26, 39, 103, 202, RICE]), uniform(.19, .9), gauss(0, .015))
        for _ in range(round((b-a)/30)):
            u = uniform(a, b)
            for _ in range(18):
                x, y = gauss(u, 5), gauss(TIDE-1, 1.5)
                line(c, [(x, y), (x+gauss(-2, 3), y-19*random()**3)],
                     uniform(13, 86), uniform(.26, 1.3), .75)


def cargo(c, x, y, scale, n):
    """Bound straw rice bales in a triangular stack."""
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    for i in range(n):
        for j in range(n-i):
            u, v = (j-.5*(n-i-1))*24, -i*13 - 6
            dab(c, u, v, 13, 8.6, 14)
            dab(c, u, v, 11.9, 7.6, uniform(88, 172))
            for k in range(17):
                dy = uniform(-6, 6)
                line(c, [(u-9, v+dy), (u+10, v+dy+gauss(0, 1))],
                     choice([8, 16, 225]), uniform(.22, 1.1), random()*.7)
            for dx in (-6, 0, 6):
                line(c, [(u+dx, v-7), (u+dx-1.6, v), (u+dx, v+7)], 18, 1.8)
    c.restore()


def bollards(c, *posts):
    last = None
    for x, h in posts:
        top = (x, TIDE-h)
        timber(c, top, (x+gauss(1, 1.4), TIDE-2), uniform(4, 7))
        dab(c, x, top[1], 3.2, 1.25, 24)
        bands(c, [(x-4, top[1]), (x+4, top[1])], [(5, 15, 3.4), (4.7, 158, .96)])
        if last:
            line(c, sweep(last, drop(top, 6), uniform(7, 17)), 17, 1.4)
        last = drop(top, 6)


# Terraces. Trace the separate decks before filling the channels in between.

def arch(c, a, b, rise, size, stone=False, people=(), lacquer=False):
    """Perspective of a steep bowed span. Each of the two edges follows its own arc."""
    def span(t, inner=False):
        bend = 1.41 if inner else .99
        theta = (2*t-1)*bend
        u = .5 + .5*sin(theta)/sin(bend)
        x, y = mixpoint(a, b, u)
        depth = (21 if stone else 14)*size if inner else 0
        return (x+depth*(1-2*u),
                y+depth*1.28-(rise+.29*depth)*(cos(theta)-cos(bend))/(1-cos(bend)))

    def trim(path, strokes):
        bands(c, path, [(d*size, tint, w*size) for d, tint, w in strokes])

    ts = [i/144 for i in range(145)]
    deck = [span(t) for t in ts]
    bow = [span(t, True) for t in ts]
    back = [(x+4*size, y+6*size) for x, y in bow]
    poly(c, deck+back[::-1], 13)
    for p, q in zip(bow[::3], back[::3]):
        line(c, [p, q], choice([37, 65, 127]), uniform(.56, 2.4)*size)
    trim(back, [(0, 11, 2.5)])
    poly(c, deck+bow[::-1], 64 if not stone else 135)
    if stone:
        # The keystones are wider at the crown; the joints fan towards the feet.
        for i in range(0, 144, 4):
            wedge = deck[i:i+5] + bow[i:i+5][::-1]
            poly(c, wedge, uniform(69, 199))
            line(c, [deck[i], bow[i]], 16, uniform(.8, 2)*size)
            line(c, [deck[i+1], bow[i+1]], 218, 1.1*size, .77)
        for _ in range(770):
            j = randint(0, 144)
            p = mixpoint(deck[j], bow[j], random())
            dab(c, *p, uniform(.4, 3)*size, uniform(.24, 1.36)*size,
                choice([8, 28, 195, 239]), uniform(.14, .69), uniform(-1.4, 1.4))
        trim(bow, [(-4, 219, 1.2), (-2, 63, 1.6), (0, 16, 2.7)])
    else:
        for i in range(0, 144, 4):
            line(c, [deck[i], bow[i+4]], 15, size*2.5)
            line(c, [deck[i+4], bow[i]], 192, size*1.45)
        for i in (0, 144):
            d = 1 if i == 0 else -1
            for k in (8, 14, 18):
                p = bow[i+d*k]
                foot = (p[0]-17*size*d, deck[i][1]+12*size)
                timber(c, foot, p, 4.6*size)
                timber(c, foot, bow[i+d*(k+12)], 3.6*size)
        trim(bow, [(-3, 14, 5), (-4, 165, 1), (0, 15, 2.9)])
    trim(deck, [(4, 15, 5), (5, 154, 1), (1, 21, 4.5), (-1, 224, 1.7)])

    far = [(x+4*size, y-2*size) for x, y in deck]
    trim(far, [(-12, 28, 2.1), (-5, 23, 1.4)])
    for p in far[::8]:
        line(c, [p, drop(p, -15*size)], 24, 1.85*size)
    for t, parasol in people:
        traveller(c, *drop(span(t), -1), size*uniform(.66, .77), parasol, False)
    for p in deck[::3]:
        line(c, [p, drop(p, -13*size)], 28, size*(1.4 if stone else 1))
    trim(deck, [(-5, 13, 2.2), (-12, 15, 4), (-13, RED if lacquer else 51, 2.9),
                (-14.5, (232, 122, 83) if lacquer else RICE, .9)])
    for p in deck[::12]:
        x, y = drop(p, -17*size)
        line(c, [p, (x, y)], 16, 3.7*size)
        line(c, [(x-size, y+size), (x-size, y+16*size)], 155, .97*size)
        dab(c, x, y, 2.6*size, 2.8*size, 14)
        dab(c, x-size, y-size, size*.8, size*.6, 206)


def gallery(c, a, b, height, thickness=1):
    """An open walk braced to the face of an embankment."""
    count = max(2, round(abs(b[0]-a[0])/(16*thickness)))
    for i in range(count+1):
        x, y = p = mixpoint(a, b, i/count)
        foot = x+gauss(0, 1.8), y+height
        timber(c, p, foot, 3.9*thickness)
        if i:
            timber(c, mixpoint(p, foot, .65), mixpoint(a, b, (i-1)/count), 3*thickness)
        for j in range(3 if i < count else 1):
            q = mixpoint(a, b, (i+j/3)/count)
            line(c, [drop(q, 2), drop(q, -(12 if j else 16)*thickness)],
                 15, (1.16 if j else 2.6)*thickness)
    bands(c, [a, b], [(d*thickness, v, w*thickness)
                      for d, v, w in [(2, 13, 6), (0, 181, 1.1), (-6, 18, 2), (-12, 21, 2.4)]])


def exchange(c, x, y):
    """The open bell of the upper exchange chimes across the passes."""
    c.save()
    c.translate(x, y)
    for a, b in [((-47, -6), (13, 0)), ((13, 0), (45, -10))]:
        ink.face(c, a, b, 28, a[0] < 0, 1, True)
    for u in (-36, -11, 15, 36):
        timber(c, (u, -24), (u, -84), 6)
        for d in (-1, 1):
            timber(c, (u, -56), (u+d*15, -71), 3.1)
    line(c, [(-20, -78), (-20, -57)], 13, 2)
    poly(c, [(-34, -36), (-29, -43), (-28, -54), (-25, -59),
             (-19, -62), (-12, -57), (-10, -44), (-6, -36)], 23)
    for v in (-53, -50, -39, -36):
        line(c, [(-30, v), (-9, v)], 156, 1.5)
    line(c, [(-26, -54), (-28, -42)], 208, 1.7)
    for a, b in [((-49, -30), (15, -25)), ((15, -25), (49, -34))]:
        gallery(c, a, b, 11, .84)
    ink.roof(c, (-68, -90), (18, -70), (71, -95), (-18, -118), (17, -115), 43)
    for d in (-1, 1):
        bristle(c, [(d*14, -117, 1.4), (d*21, -119, 3), (d*23, -129, .22)], 13)
    c.restore()


def waterwheel(c, x, y, r):
    c.save()
    c.translate(x, y)
    c.scale(r/50, r/50)
    for side in (8, 0):
        c.save()
        c.translate(side, -side*.33)
        for i in range(28):
            c.rotate(pi/14)
            if not i%2:
                timber(c, (0, 0), (0, -45), 3)
            if side:
                poly(c, [(-9, -49), (4, -53), (5, -43), (-6, -39)], uniform(27, 108))
            line(c, [(-2, -42), (1, -51)], 17, 2.3)
        for radius, value, weight in ((45, 14, 7), (46, 188, 1.2), (40, 19, 2),
                                      (32, 16, 3.2), (31, 173, 1)):
            ink.col(c, value)
            c.set_line_width(weight)
            c.arc(0, 0, radius, 0, pi*2)
            c.stroke()
        c.restore()
    dab(c, 0, 0, 9, 9, 15)
    dab(c, 0, 0, 4, 4, 168)
    for d in (-1, 1):
        timber(c, (0, 0), (d*21, 51), 5)
    c.restore()


def pass_towns(c):
    for points in (
        [(645,622), (723,522), (832,443), (931,396), (976,494), (1048,611)],
        [(1123,604), (1195,352), (1281,378), (1399,433), (1510,543), (1563,624)],
    ):
        spur(c, points, 624, 136, 9, 2)
        for a, b in zip(points, points[1:]):
            for _ in range(round((b[0]-a[0])/3)):
                x, y = mixpoint(a, b, random())
                h = uniform(.1, .87)*min(630-y, 127)
                cedar(c, x, y+21, h, uniform(42, 128))
            for i in range(round((b[0]-a[0])/12)):
                x, y = mixpoint(a, b, random())
                village(c, x, min(620, y+uniform(-5, 29)), uniform(15, 39))
    for p in ((748,523,84), (789,485,-68), (1360,427,86), (1424,461,-81), (1483,541,71)):
        boathouse(c, *p)
    for i in range(37):
        x = uniform(898, 1333)
        village(c, x, 612+gauss(-7, 5), uniform(13, 40))
    ink.bridge(c, 976, 616, 1232, 14, .67)


def high_exchange(c):
    spur(c, [(721,579), (833,431), (941,395), (969,415), (1029,583)], 605, 85, 11, 1.8)
    spur(c, [(1111,589), (1145,409), (1169,325), (1229,306),
             (1280,372), (1369,451), (1428,562)], 598, 98, 14, 1.6)
    for x, y, h in ((850,445,94), (916,412,122), (1254,367,130), (1317,403,96)):
        cedars(c, x, y, 33, h, 16, 51)
    for a, b, v in [((1148,327),(1214,332),131), ((1214,332),(1259,317),69),
                    ((865,398),(945,408),137)]:
        fortwall(c, a, b, 468, v, 7)
    wind_pine(c, 1251, 319, -69, 80)
    wind_pine(c, 880, 404, 74, 89)
    exchange(c, 1201, 328)
    for p in [(843,434,-68), (902,397,88,True), (952,419,55),
              (1260,359,-64), (1309,396,72,True), (1362,454,-88)]:
        boathouse(c, *p)
    gallery(c, (1181,347), (1355,449), 51, .8)
    gallery(c, (807,458), (932,406), 48, .71)
    arch(c, (919,405), (1184,334), 63, .78, people=[(.32, False), (.69, True)])
    for p in [(920,432,114,34), (1220,414,143,50), (1323,473,175,44)]:
        verge(c, *p)


def forks(c):
    # A second path winds behind the two lower branches and rejoins at the mill.
    spur(c, [(745,566), (818,496), (881,448), (945,445), (994,583)], 611, 88, 10)
    spur(c, [(1154,576), (1180,441), (1271,398), (1372,488), (1448,551)], 611, 84, 12)
    fortwall(c, (1191,431), (1305,419), 560, 119, 8)
    for p in [(812,492,-72), (869,454,67,True), (923,444,-79),
              (1235,426,87,True), (1298,452,-77), (1365,475,94)]:
        boathouse(c, *p)
    arch(c, (931,409), (1222,439), 48, .82, True, [(.46, False), (.53, False)])
    for x, y, h in [(845,522,80), (949,513,74), (1226,498,75), (1354,500,97)]:
        cedars(c, x, y, 27, h, 13, 39)
    gallery(c, (1207,435), (1350,519), 65)
    gallery(c, (775,546), (900,454), 50)
    for p in [(801,551,147,62), (929,520,101,47), (1248,505,117,57), (1368,548,138,65)]:
        verge(c, *p)


def middle_landing(c):
    # Split the road into a steep wooden arc and a longer, lower stone one.
    for x, y, w in [(930,523,35), (964,521,48), (1206,520,46), (1247,511,-54), (1294,526,62)]:
        boathouse(c, x, y, w)
    gallery(c, (886,503), (1002,543), 39, .88)
    gallery(c, (1179,528), (1321,506), 54, .92)
    spur(c, [(1033,584), (1063,513), (1088,469), (1142,484), (1183,586)], 595, 100, 8, 1.4)
    fortwall(c, (1078,480), (1141,485), 564, 88, 7.2)
    fortwall(c, (800,543), (867,539), 631, 133, 8)
    fortwall(c, (1341,549), (1431,530), 632, 118, 9)
    arch(c, (1084,479), (1415,548), 70, 1.04, True, [(.32, True), (.38, False), (.76, False)])
    arch(c, (783,559), (1116,482), 69, 1.06, people=[(.61, False), (.66, False)], lacquer=True)
    boathouse(c, 1110, 482, 77, lamps=(-32, 26))
    gallery(c, (1066,492), (1152,497), 46)
    arch(c, (1283,587), (1526,612), 61, .95, people=[(.38, False)])
    for p in [(749,574,76), (829,554,-87), (1360,552,111,True), (1442,605,-100)]:
        boathouse(c, *p)
    for p in [(821,607,171,54), (1098,560,105,47), (1401,594,153,51)]:
        verge(c, *p)


def mill(c):
    for shore in (
        [(651,641), (681,625), (721,642)],
        [(795,641), (829,600), (897,573), (957,628), (989,642)],
        [(1209,643), (1276,575), (1312,550), (1367,596), (1436,610), (1542,641)],
    ):
        spur(c, shore, 644, 58, 9)
    cedars(c, 859, 584, 29, 88, 13, 30)
    cedars(c, 1411, 585, 38, 110, 15, 29)
    wind_pine(c, 1303, 563, -51, 68)
    jetty(c, 808, 915, 602)
    jetty(c, 1278, 1338, 584)
    jetty(c, 1413, 1501, 612)
    boathouse(c, 838, 601, -109, True)
    boathouse(c, 903, 603, 78, lamps=(31,))
    boathouse(c, 1313, 583, 115, True, lamps=(-37, -22))
    boathouse(c, 1454, 613, -95)
    arch(c, (676,627), (909,609), 46, .94, people=[(.35, False)])
    arch(c, (893,607), (1281,594), 67, 1.31, True,
         [(.32, False), (.395, True), (.71, False), (.75, False)], True)
    waterwheel(c, 1364, 596, 48)
    for p in [(678,642,80,22), (912,642,126,31), (1270,642,106,25),
              (1511,644,98,32)]:
        verge(c, *p, 34)
    cargo(c, 1421, 610, .69, 2)
    bollards(c, (738,29), (813,40), (914,33))
    bollards(c, (1428,50), (1476,34), (1515,35))
    tide(c, (654,992), (1194,1544))


def terraces():
    print_shore("terraces", [
        (pass_towns, 532, 520, 113, .54, .57),
        (high_exchange, 4191, 417, 71, .61, .94),
        (forks, 497, 500, 68, .62, .84),
        (middle_landing, 138, 562, 44, .73, .94),
        (mill, 374, 617, 27, .32, 1),
    ])


# The port. The same curved rafters occur on the roofs of the weighing house
# and, still bare in places, on the next stretch of shore.

def bracket(c, x, y, k):
    """Fan of interlocking blocks at the head of a column."""
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    for n, dy in [(5, 0), (3, 6), (1, 12)]:
        for j in range(n):
            u = (j-(n-1)/2)*6.5
            poly(c, [(u-4,dy), (u+4,dy), (u+2,dy+6), (u-2,dy+6)], 15)
            line(c, [(u-1.8,dy+1), (u-1,dy+4)], 199, 1.4)
        line(c, [(-n*3.3, dy+5), (n*3.3, dy+5)], 11, 2.8)
    c.restore()


def eaves(c, x, y, w, h, ridge=.22, tiled=1):
    """A shallow hip with a deep overhang, tile courses and turned-up corners."""
    def toe(t):
        return x+t*w*.5, y-h*(.105*t*t + .34*t**6 + .021*t)

    def top(t):
        t = max(-1, min(1, t/.67))
        return x+t*w*ridge, y-h*(1+.053*t*t)

    def heel(t):
        return x+t*w*.38, y+h*(.17-.21*t*t)

    ts = [i/84 for i in range(-84, 85)]
    rim = [toe(t) for t in ts]
    fin = [top(t) for t in ts]
    under = [heel(t) for t in ts]
    stop = round(tiled*168)
    poly(c, rim[:stop+1]+under[stop::-1], 14)
    for p, q in zip(rim[::2], under[::2]):
        line(c, [p, q], 12, w*.0066)
        line(c, [p, q], choice([82, 186, 204]), w*.0026, .81)
        dab(c, *q, .004*w, .004*w, 16)
    poly(c, rim[:stop+1]+fin[stop::-1], 32)
    # Fluting and a separate pool of dark ink at the hem of each course.
    for i, (p, q) in enumerate(zip(fin, rim)):
        arc = sweep(p, q, h*(.102 if 28 < i < 140 else .137), 14)
        if i > stop:
            if i%12 == 0:
                bands(c, arc, [(0, 14, w*.012), (-w*.0027, 168, w*.0034)])
            continue
        line(c, arc, choice([7, 9, 16, 19, 38, 53, 86, 150]),
             w*uniform(.002, .011), uniform(.31, .85))
        if i%3 == 0:
            line(c, arc, 9, .011*w)
            line(c, arc, uniform(93, 192), .0035*w, uniform(.48, .94))
        for _ in range(5):
            k = randint(1, 11)
            stroke = [(u+gauss(0, .46), v) for u, v in arc[k:k+3]]
            line(c, stroke, choice([11, 15, 67, 223]), uniform(.24, 1.2), uniform(.14, .64))
        dab(c, *drop(q, .008*w), w*.0059, w*.0067, 15)
        dab(c, *drop(q, .01*w), w*.0026, w*.002, 173)
    k = w/300
    profiles = [rim, fin[28:141]]
    for d in (-1, 1):
        profiles.append(sweep(top(d), toe(d), h*.125))
        profiles.append(sweep(top(d), toe(.68*d), h*.118))
    for curve in profiles:
        bands(c, curve, [(0, 12, 6.8*k), (-1.9*k, 181, 1.15*k), (-3.5*k, 17, 1.47*k)])
    for d in (-1, 1):
        for p, l in ((toe(d), 1), (top(d), 1.4)):
            u, v = p
            r = k*l
            bristle(c, [(u-11*d*r,v,1.9*r), (u,v-3*r,3.2*r),
                        (u+4*d*r,v-8*r,2.6*r), (u+6*d*r,v-14*r,.11)], 15)
            dab(c, u, v-2*k, 3.8*k, 4*k, 14)
            dab(c, u-k, v-3*k, 1.4*k, 1.8*k, 154)


def doors(c, x, y, w, h, bays):
    """Timber frame, paper screens, and a pair of dark open doorways."""
    poly(c, [(x-w/2,y), (x-w/2,y-h), (x+w/2,y-h), (x+w/2,y)], 22)
    for j in range(bays):
        u = x-w/2 + j*w/bays
        v = u+w/bays
        shade = 31 if j in (bays//2-1, bays//2) else uniform(143, 230)
        poly(c, [(u,y-h), (v,y-h), (v,y-h*.12), (u,y-h*.12)], shade)
        for i in range(10):
            s = u+(v-u)*i/10
            line(c, [(s,y-h), (s,y)], choice([12, 33, 70]), uniform(.62, 1.5))
        for t in (.21, .37, .52, .68, .8):
            line(c, [(u,y-h*t), (v,y-h*t)], 16, 1.42)
        for s in (u, v, (u+v)*.5):
            timber(c, (s,y-h), (s,y), h*(.1 if s == u else .044))
        bracket(c, u, y-h, h/70)
    bracket(c, x+w/2, y-h, h/70)
    bands(c, [(x-w/2,y), (x+w/2,y)],
          [(-h*.74, 21, h*.14), (-h*.72, 138, 1.1), (-h*.8, 13, 3),
           (-h*.14, 16, 3.7), (-1, 12, 6.7), (-4, 177, 1.1)])


def steps(c, x, y, width, height, count):
    for i in range(count):
        t = i/count
        r = width*(.36+.14*t)
        v = y-height*(1-t)
        a, b = (x-r,v), (x+r,v)
        bands(c, [a, b], [(2, uniform(27, 89), height/count+2), (0, uniform(151, 228), 1.7)])
        for _ in range(round(r*.5)):
            p = mixpoint(a, b, random())
            dab(c, *drop(p, uniform(0, 4)), uniform(.3, 6), uniform(.24, 1.2),
                choice([19, 30, 217]), uniform(.22, .77))
    for d in (-1, 1):
        a, b = (x+d*width*.36, y-height), (x+d*width*.5, y)
        timber(c, a, b, 9)
        for t in (0, .5, 1):
            p = mixpoint(a, b, t)
            timber(c, p, drop(p, -22), 5)
            dab(c, *drop(p, -22), 3.9, 4.8, 13)
        timber(c, drop(a, -17), drop(b, -17), 4)


def lantern_trio(c, x, y, scale):
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    for u in (-13, 0, 13):
        v = 4 if u == 0 else 0
        line(c, [(u,-4), (u,v+9)], 13, 1.4)
        lantern(c, u, v)
        bristle(c, [(u,v+18,.44), (u-.3,v+21,1.14), (u-1,v+26,.17)], RED)
    c.restore()


def ring(c, x, y, radius, weight):
    for value, w in [(13, weight), (148, weight*.25)]:
        ink.col(c, value)
        c.arc(x, y, radius, 0, 2*pi)
        c.set_line_width(w)
        c.stroke()


def chain(c, p, q):
    c.save()
    c.translate(*p)
    u, v = q[0]-p[0], q[1]-p[1]
    c.rotate(atan2(-u, v))
    n = round(hypot(u, v)/6)
    pitch = hypot(u, v)/n
    line(c, [(0,0), (0,n*pitch)], 18, 1.44)
    for j in range(n):
        y = j*pitch
        dab(c, 0, y, 1.34 if j%2 else 2.25, 4.2, 13)
        if not j%2:
            dab(c, -.16, y, .89, 2.68, 196)
        line(c, [(-.9,y-3), (-1.2,y-1)], 206, .56)
    c.restore()


def pan(c, x, y, rice):
    """A shallow hammered pan on three suspensions: cash on one, rice on the other."""
    c.save()
    c.translate(x, y)
    # The far sling passes behind the contents.
    ring(c, 0, -104, 6, 3)
    chain(c, (0,-99), (4,-7))
    dab(c, 0, 5, 79, 11, 12)
    dab(c, 0, 4, 76, 9.2, 161)
    dab(c, 0, 6, 74, 8.3, 32)
    if rice:
        cargo(c, 0, 10, 1.22, 3)
    else:
        for u, n in ((-36,4), (-15,6), (6,7), (26,4), (39,3)):
            for i in range(n):
                v = 6-i*5
                dab(c, u, v, 12, 5, 13)
                dab(c, u, v-2.1, 11.6, 3.2, uniform(114, 203))
                dab(c, u, v-3, 4.7, 1.3, 11)
                line(c, [(u-8,v-3), (u-8,v+1)], 236, 1.4)
        for u, v, r in [(-42,1,9), (-22,-9,14)]:
            dab(c, u, v, r, r, 34)
            ring(c, u, v, r, 3.8)
            for d in (-1, 1):
                dab(c, u+d*r*.72, v, 1, 3, 182)
                dab(c, u, v+d*r*.7, 3, 1, 182)
            s = r*.31
            poly(c, [(u-s,v-s), (u+s,v-s), (u+s,v+s), (u-s,v+s)], 209)

    lip = sweep((-78,4), (78,4), 8, 92)
    belly = [(78*sin(t), 4+37*cos(t)**1.62) for t in np.linspace(-pi/2, pi/2, 93)]
    poly(c, lip+belly[::-1], 24)
    for _ in range(540):
        i = randint(0, 83)
        t = random()
        stroke = [mixpoint(lip[j], belly[j], t) for j in range(i, i+randint(2, 10))]
        line(c, stroke, choice([7, 14, 16, 54, 99, 184]), uniform(.3, 1.62), uniform(.12, .61))
    for i in range(4, 89, 6):
        x0, y0 = lip[i]
        u, v = belly[i]
        line(c, [(x0,y0), (x0+(u-x0)*.4,(v+y0)/2), (u,v)], 147, 1.42, .83)
        dab(c, x0, y0+6, 1.7, 1.36, 192)
    bands(c, lip, [(1, 13, 7), (0, 214, 1.5), (-2, 13, 2.3)])
    bands(c, belly, [(0, 13, 4.4), (-3, 176, 1.15)])
    for u in (-75, 75):
        chain(c, (0,-99), (u,3))
        ring(c, u, 3, 4.2, 3.4)
    dab(c, 0, 41, 15, 4, 15)
    dab(c, 0, 45, 5, 4.2, 12)
    line(c, [(-9,41), (4,41)], 174, 1)
    c.restore()


def balance(c):
    """A bentwood beam, flush at the knife edge. Both pans hang at equal height."""
    c.save()
    c.translate(1118, 241)
    # Post, lathed collars and the pierced eye of the suspension.
    timber(c, (0,150), (0,13), 20, 16, 144)
    for j in range(72):
        u, v = uniform(-10, 10), uniform(11, 141)
        line(c, [(u,v), (u+gauss(0,.58),v+uniform(2,26))],
             choice([7, 11, 94, 189]), uniform(.34, 1.13), uniform(.18, .65))
    for v, r in [(151,28), (140,22), (129,15), (122,13), (48,12), (42,15), (32,19)]:
        dab(c, 0, v, r, 6, 16)
        line(c, sweep((-r*.81,v-.6), (r*.81,v-.6), 1.8), 165, 1.23)
    ring(c, 0, -34, 14, 5.5)
    for d in (-1, 1):
        bristle(c, [(d*4,-49,2.6), (d*5,-56,3.7), (0,-71,.06)], 14)
        bristle(c, [(d*12,36,2.1), (d*24,26,4.2), (d*35,22,2.1), (d*41,26,.18)], 15)
        line(c, [(d*8,-21), (d*8,14), (d*15,32)], 19, 4.2)
    dab(c, 0, -48, 8, 2, 15)
    # Carved, upswept ends echo the hip rafters of the portico below.
    for d in (-1, 1):
        c.save()
        c.scale(d, 1)
        beam = [(0,0,12), (32,2,10), (79,14,7.5), (133,22,6.7),
                (176,21,6.4), (201,16,8), (217,4,5), (225,-13,.18)]
        bristle(c, beam, 14, dry=.07)
        for _ in range(47):
            u = uniform(-.89, .86)
            stroke = [(x+gauss(0,.39), y+u*r+gauss(0,.39), uniform(.21, .95))
                      for x, y, r in beam]
            bristle(c, stroke, choice([7, 15, 38, 91, 185]), uniform(.09, .54))
        bristle(c, [(x, y-r*.66, .73) for x, y, r in beam], 218, .84)
        bristle(c, [(178,19,1.9), (201,9,3.2), (206,1,2.2), (203,-5,.27)], 11)
        for u, v, angle in ((38,4,.21), (99,18,.17), (161,22,-.09), (199,16,-.27)):
            c.save()
            c.translate(u,v)
            c.rotate(angle)
            for t in (-3, 0, 3):
                line(c, [(t,-9), (t,9)], 11, 3.1)
                line(c, [(t-1,-7), (t-1,5)], 157, .8)
            dab(c, 0, 0, 2, 2, 189)
            c.restore()
        line(c, [(196,18), (196,26)], 17, 5)
        c.restore()
        pan(c, d*196, 130, d == 1)
    dab(c, 0, 0, 21, 21, 16)
    ring(c, 0, 0, 17, 5)
    for i in range(12):
        t = i*pi/6
        dab(c, 12*cos(t), 12*sin(t), 1.9, 2.8, 176, .87, t)
    dab(c, 0, 0, 7.6, 7.6, 145)
    dab(c, -2, -2, 3, 3, 221)
    c.restore()


def port_banks(c):
    for shore in (
        [(637,619), (714,537), (782,485), (857,530), (965,560), (1014,603)],
        [(1188,595), (1371,482), (1432,491), (1503,553), (1578,621)],
    ):
        spur(c, shore, 625, 93, 10, 2)
        for a, b in zip(shore, shore[1:]):
            for i in range(int((b[0]-a[0])/5)):
                x, y = mixpoint(a, b, random())
                if i%4:
                    cedar(c, x, y, uniform(21, 84), uniform(19, 96))
                else:
                    village(c, x, y+uniform(-8,12), uniform(24,53))
    cedars(c, 1435, 508, 52, 157, 23, 34)
    for p in [(694,579,74), (751,522,-83), (818,540,91,True), (868,533,-66),
              (1379,518,92), (1452,543,-90,True), (1515,584,89)]:
        boathouse(c, *p)


def warehouses(c):
    for p in [(724,568,148,41), (853,570,197,89), (1390,563,217,91), (1497,604,182,66)]:
        verge(c, *p)
    for x, y, w, h in [(753,542,-90,164), (1456,547,93,136)]:
        wind_pine(c, x, y, w, h)
    for p in [(751,596,115,True), (842,577,-118,True), (1408,563,149,True), (1498,606,-94)]:
        boathouse(c, *p)
    fortwall(c, (756,575), (898,566), 638, 82, 9)
    fortwall(c, (1355,553), (1476,566), 630, 79, 9)
    cedars(c, 1428, 580, 28, 78, 9, 23)
    verge(c, 820, 598, 209, 48)
    verge(c, 1407, 596, 176, 45)


def portico(c):
    """The swelling central bargeboard (karahafu) over the entrance."""
    x, y = 1118, 509
    for d in (-1, 1):
        u = x+d*46
        timber(c, (u,585), (u,493), 13)
        timber(c, (u+d*13,585), (u+d*13,503), 6.3)
        bracket(c, u, y-4, 1.24)
    curve = [(x+94*t, y-58/(1+10*t*t)-11*t**8) for t in np.linspace(-1,1,89)]
    poly(c, curve+[(x+52,511), (x-52,511)], 188)
    for u, v in curve[::3]:
        line(c, [(u,v), (x+(u-x)*.73,511)], 18, 2.6)
    bands(c, curve, [(7, 14, 8.5), (5, 176, 1.8), (-1, 11, 9.5), (-3, 219, 1.9),
                     (-6, 16, 3)])
    for t in np.linspace(0, 2*pi, 15, endpoint=False):
        dab(c, x+10*cos(t), y-20+10*sin(t), 7, 3.2, 14, 1, t)
        dab(c, x+10*cos(t), y-20+10*sin(t), 4, 1.34, 168, 1, t)
    dab(c, x, y-20, 7, 7, 24)
    ring(c, x, y-20, 4.2, 2.5)
    bands(c, [(x-63,y), (x+63,y)], [(5, 17, 9), (2, 174, 2), (0, 14, 3)])
    for i in range(5):
        u = x+i*16-40
        poly(c, [(u,518), (u+15,518), (u+15,541+gauss(0,1)),
                 (u+5,543), (u,541)], uniform(54, 89))
        line(c, [(u+2,523), (u+2,541)], 135, 1.1)


def weighing_house(c):
    balance(c)
    fortwall(c, (874,581), (1358,581), 645, 101, 9)
    doors(c, 1118, 583, 410, 81, 10)
    eaves(c, 1118, 506, 501, 88, .143)
    eaves(c, 1118, 436, 192, 54, .116)
    portico(c)
    for x in (985, 1251):
        lantern_trio(c, x, 516, 1.92)
    gallery(c, (893,586), (1061,586), 41, 1.3)
    gallery(c, (1175,586), (1343,586), 41, 1.3)
    steps(c, 1118, 642, 161, 57, 12)
    for x in (1027, 1211):
        traveller(c, x, 582, .79, staff=False)


def port(c):
    jetty(c, 675, 1021, 615)
    jetty(c, 1218, 1520, 612)
    for p in [(747,615,114), (856,614,-111,True), (1377,613,126), (1470,613,-97)]:
        boathouse(c, *p)
    lantern_trio(c, 840, 565, 1.13)
    lantern_trio(c, 1400, 576, 1.18)
    cargo(c, 936, 613, .91, 3)
    cargo(c, 1286, 611, 1, 3)
    cargo(c, 1321, 610, .67, 2)
    for x, y in [(976,612), (999,612), (1241,610)]:
        traveller(c, x, y, uniform(.78,.99), staff=False)
    for x, w in [(674,94), (831,95), (1398,68), (1517,119)]:
        verge(c, x, 645, w, uniform(22, 39), 26)
    nets(c, (664,569), (744,584))
    verge(c, 1454, 644, 101, 36, 28)
    bollards(c, (687,39), (738,45), (808,33))
    bollards(c, (867,46), (945,34), (1010,45))
    bollards(c, (1233,42), (1287,30), (1342,47))
    bollards(c, (1443,34), (1487,41), (1525,27))
    tide(c, (645,1038), (1051,1190), (1195,1554))


def scales():
    print_shore("scales", [
        (port_banks, 761, 491, 77, .48, .68),
        (warehouses, 2111, 546, 51, .46, .88),
        (weighing_house, 751, 593, 34, .29, 1),
        (port, 144, 611, 21, .29, 1),
    ])


# The carpenters' shore. The heavy timbers stay in the building; all the
# slimmer, jointed bamboo in front of them will come down when it is finished.

def lashing(c, x, y, r):
    c.save()
    c.translate(x,y)
    c.rotate(uniform(-.08,.08))
    c.scale(r,r)
    for d in (-1, 1):
        line(c, [(-1.3,d*1.6), (1.3,-d*1.3)], 13, 1.7)
        line(c, [(-1.2,d*1.6), (1.3,-d*1.3)], 174, .33)
    for v in (-.71, 0, .71):
        line(c, [(-1.3,v), (1.5,v+.3)], 18, .79)
        line(c, [(-1,v), (1.5,v+.3)], 150, .26)
    line(c, [(1,1), (1.3,2.2), (.9,uniform(2.2,3.3))], 18, .46)
    c.restore()


def pole(c, a, b, width=3.8):
    """One split length of bamboo. The raised nodes catch a little white."""
    c.save()
    c.translate(*a)
    dx, dy = b[0]-a[0], b[1]-a[1]
    c.rotate(atan2(-dx,dy))
    h = hypot(dx,dy)
    timber(c, (0,0), (0,h), width, 14, 171)
    v = uniform(1,17)
    while v < h:
        line(c, [(-width*.61,v), (width*.59,v-.3)], 12, width*.52)
        line(c, [(-width*.54,v-.78), (width*.24,v-1)], 189, width*.18)
        v += uniform(15, 27)
    c.restore()


def pennant(c, x, y, w):
    """Two fraying tails pull away from the fold."""
    def edge(i, t):
        f = i/40
        h = w*(.38-.12*f)*t
        return x-w*f, y + h + w*(.064*sin(f*7.6)-.096*f) - .03*w*sin(h)

    for i in range(40):
        gap = max(0, (i-28)/26)
        for u, v in ((0, .53-gap), (.47+gap, 1)):
            color = RED if i not in range(16, 23) else (154, 32, 21)
            poly(c, [edge(i,u), edge(i,v), edge(i+2,v), edge(i+2,u)], color)
    line(c, [edge(i,.04) for i in range(38)], (213,58,32), 1)
    line(c, [edge(i,.99) for i in range(36)], (117,18,15), .92)
    for i in (1, 3):
        line(c, [edge(i,0), edge(i,1)], 19, .91)


def joiner(c, x, y, scale, task, facing=1):
    """A small cast in different stages of a lift, climb, or mallet stroke."""
    c.save()
    c.translate(x,y)
    c.scale(scale*facing, scale)
    # Hip, neck, two knees, feet, elbows and hands.
    poses = {
        "raise": ((0,-16), (0,-27), (-5,-9), (4,-8), (-8,0), (7,0),
                  (8,-27), (8,-36), (-5,-32), (0,-39)),
        "haul": ((1,-14), (-6,-26), (6,-8), (-4,-6), (11,0), (-9,0),
                 (4,-21), (13,-31), (3,-29), (17,-34)),
        "carry": ((0,-15), (3,-26), (7,-9), (-4,-9), (10,0), (-10,0),
                  (11,-21), (14,-30), (-5,-20), (-8,-28)),
        "kneel": ((-2,-7), (5,-17), (6,-3), (7,-9), (-10,0), (12,0),
                  (12,-16), (14,-7), (11,-24), (16,-19)),
        "climb": ((0,-15), (6,-26), (7,-17), (0,-10), (11,-9), (5,0),
                  (13,-25), (16,-35), (6,-20), (13,-21)),
    }
    hip, neck, *limbs = poses[task]
    for i in range(2):
        knee, foot = limbs[i], limbs[i+2]
        line(c, [hip,knee], 13, 5.4)
        line(c, [knee,foot,(foot[0]+3,foot[1])], 13, 3.1)
        line(c, [drop(knee,-1), mixpoint(knee,foot,.63)], 156, .87)
    u, v = hip
    a, b = neck
    poly(c, [(u-8,v+5), (u-4,v-3), (a-4,b), (a+1,b-2), (a+5,b+1),
             (u+5,v-2), (u+8,v+3), (u+1,v+2)], 13)
    for i in (0, 1):
        elbow, hand = limbs[4+i*2:6+i*2]
        line(c, [drop(neck,2),elbow], 15, 5)
        line(c, [elbow,hand], 21, 2.7)
        line(c, [drop(neck,.6),drop(elbow,-1)], 177, .96)
    line(c, [(a-2,b), (u+3,v-4)], 202, 1.18)
    line(c, [(u-5,v-3), (u+4,v-2)], 171, 1.4)
    dab(c, a+1, b-4, 3.8, 4.5, 14)
    if task in ("kneel", "raise", "climb"):
        dab(c, a-2, b-7, 2, 2.3, 16)
        line(c, [(a-9,b-3), (a-4,b-6), (a+4,b-5)], 155, 1.26)
    else:
        poly(c, [(a-8,b-5), (a,b-12), (a+10,b-4)], 12)
        line(c, [(a-7,b-5), (a+8,b-4)], 183, .85)
    if task == "kneel":
        line(c, [(15,-21), (22,-11)], 16, 1.87)
        line(c, [(18,-9), (26,-14)], 13, 4.3)
    c.restore()


def ladder(c, a, b, width):
    for u in (-width/2, width/2):
        pole(c, (a[0]+u,a[1]), (b[0]+u,b[1]), 3.8)
    n = round(hypot(a[0]-b[0],a[1]-b[1])/10)
    for i in range(n):
        x, y = mixpoint(a,b,(i+.5)/n)
        line(c, [(x-width*.54,y), (x+width*.54,y)], 15, 2.7)
        line(c, [(x-width*.54,y-.71), (x+width*.54,y-.71)], 177, .66)


def staging(c, xs, levels, pitch, k):
    """A return of scaffolding. The paired planks are wider than the poles."""
    def point(i, j):
        return xs[i], levels[j]+pitch*(xs[i]-xs[0])

    for i in range(len(xs)):
        u, v = point(i, -1)
        pole(c, point(i, 0), (u+gauss(0,1.9),v-uniform(6,38)), k*uniform(3.2,5))
    for j in range(len(levels)):
        a, b = point(0, j), point(-1, j)
        lo, hi = mixpoint(a,b,-.091), mixpoint(a,b,1.12)
        pole(c, drop(lo,3), drop(hi,3), 3.6*k)
        if j%2 == 0 or j == len(levels)-1:
            timber(c, drop(lo,-2), drop(hi,-2), 5.7*k)
            for p in sweep(lo,hi,0,19):
                line(c, [p,drop(p,-4)], 14, uniform(.36,1.26))
        else:
            pole(c, drop(lo,-15), drop(hi,-15), k*2.7)
        if not j:
            continue
        for i in range(len(xs)-1):
            for d in (0, 1):
                if d == (i+j)%2 or random() < .23:
                    p, q = point(i,j-d), point(i+1,j+d-1)
                    pole(c, mixpoint(p,q,-.084), mixpoint(p,q,1.084), uniform(2,3.6)*k)
    for i in range(len(xs)):
        for j in range(len(levels)):
            lashing(c, *point(i,j), 2.94*k)


def logs(c, x, y, span, n, r, tilt=0):
    """In the yard, on a carrying team, or slung from the high sheave."""
    c.save()
    c.translate(x,y)
    c.rotate(tilt)
    for i in range(n):
        a, b = -.5*span+uniform(-5, 6), .5*span+uniform(-8, 2)
        v = -r*(1+1.81*i)
        timber(c, (a,v), (b,v), 2.1*r, 30, uniform(119,203))
        for _ in range(23):
            u, t = uniform(a, b-21), v+uniform(-.87,.95)*r
            line(c, [(u,t), (u+uniform(7,23), t+gauss(0,.58))],
                 choice([14, 14, 37, 192, 205]), uniform(.28,1.7), uniform(.32,.79))
        dab(c, b, v, .81*r, r, 12)
        dab(c, b, v, .57*r, .77*r, uniform(119,189))
        line(c, [(b,v), (b+.4*r,v+.51*r)], 19, .85)
    for u in (-span*.25, span*.25):
        for dx in (-2, 1):
            timber(c, (u+dx,1), (u+dx-2,-r*n*1.9), 2.8, 11, 148)
    c.restore()


def pulley(c, x, y, r):
    dab(c, x, y, .97*r, r, 17)
    ring(c, x, y, .84*r, r*.42)
    dab(c, x, y, .33*r, .34*r, 184)
    line(c, [(x-r,y-.36*r), (x-r,y+.67*r), (x,y+1.36*r), (x+r,y+.67*r),
             (x+r,y-.36*r)], 16, .2*r)


def derrick(c, foot, mast, tip, sling, heavy):
    """Guy ropes carry the pull of the jib back to the winding drum."""
    u, v = foot
    k = 1 if heavy else .79
    d = 1 if tip[0] < u else -1
    timber(c, foot, mast, 10*k)
    for dx in (-1, 1):
        timber(c, (u+dx*38*k,v+6), mixpoint(foot,mast,.37), 6*k)
    for t in (.015, .066):
        line(c, sweep(drop(mast,t*171),tip,6), 16, 2*k)
    a = mixpoint(foot,mast,.19)
    tip2 = mixpoint(a,tip,1.08)
    timber(c, a, tip2, 9*k)
    pole(c, drop(a,-18*k), drop(tip2,-5*k), 3.5*k)
    for j in range(10):
        p = mixpoint(a,tip2,j/10)
        q = drop(mixpoint(a,tip2,(j+.91)/10), -k*(18-1.3*j))
        line(c, [p,q], 18, 2.38*k)
        lashing(c, *p, 2.8*k)
    lashing(c, *a, 6*k)
    lashing(c, *mast, 5*k)
    # Two sheaves, a small ratchet wheel and a taut return line.
    hub = (u+d*4,v-22*k)
    line(c, sweep(hub,drop(tip,-4),16), 15, 1.87*k)
    for dx in (-6, 5):
        line(c, [(tip[0]+dx,tip[1]), (sling[0]+dx*.74,sling[1])], 14, 1.84*k)
    pulley(c, *tip, 9.5*k)
    pulley(c, *sling, 7.3*k)
    for i in range(8):
        q = (hub[0]+18*k*cos(i*pi/4), hub[1]+18*k*sin(i*pi/4))
        line(c, [hub,q], 13, 2.4*k)
    ring(c, *hub, 12*k, 3.8*k)
    dab(c, *hub, 3.5, 3.5, 14)
    x, y = sling
    if heavy:
        for s in (-1, 1):
            line(c, [sling, (x+s*38, y+44-s*4)], 14, 2.73)
        logs(c, x, y+52, 153, 2, 5.3, -.116)
    else:
        line(c, [(x-22,y+31), sling, (x+22,y+31)], 16, 2)
        poly(c, [(x-24,y+26), (x+24,y+26), (x+18,y+55), (x-19,y+55)], 27)
        for i in range(-5,6):
            line(c, [(x+4.2*i,y+26), (x+3.1*i,y+54)], uniform(116,208), 1.7)
        bands(c, [(x-25,y+27), (x+25,y+27)], [(0, 14, 4), (9, 18, 3), (21, 15, 3)])


def woodlot(c):
    spur(c, [(630,626), (727,548), (784,535), (910,589), (1077,561),
             (1308,568), (1439,508), (1518,557), (1575,627)], 632, 106, 9, 2)
    for p in [(717,584,49,110), (776,566,59,105), (903,560,77,73),
              (1352,556,51,93), (1469,552,94,140)]:
        cedars(c, *p, 23, 52)
    for x, y, w in [(694,587,68), (772,540,-80), (826,561,85),
                    (1374,543,80), (1451,547,-111), (1522,582,76)]:
        boathouse(c, x, y, w)
    wind_pine(c, 788, 560, 108, 106)
    wind_pine(c, 1451, 560, -88, 101)


def back_poles(c):
    staging(c, [969,1013,1059], [564,506,449,390,332,283], .083, .72)
    staging(c, [1236,1271,1312], [562,490,417,350,292], -.09, .69)
    for x in (900, 1372):
        cedars(c, x, 586, 51, 112, 16, 51)
    verge(c, 814, 602, 248, 56)
    verge(c, 1384, 598, 256, 47)


def timber_storey(c, x, y, w, h, count):
    """Open mortises, braces, and corbels awaiting the roof above."""
    for j in range(count+1):
        u = x-w/2 + j*w/count
        timber(c, (u,y), (u,y-h), 7.5)
        for d in (-1, 1):
            timber(c, (u,y-h*.65), (u+d*18,y-h), 4)
        bracket(c, u, y-h, .83)
        if j in (0, count-1):
            timber(c, (u,y), (u+w/count,y-h), 3.5)
    for v in (y, y-h, y-h+11):
        timber(c, (x-w*.56,v), (x+w*.56,v), 7)


def ramp(c):
    # A slatted hauling way laid over the unfinished stair.
    left, right, lo, hi = (1108,581), (1188,581), (1057,638), (1199,638)
    poly(c, [left,right,hi,lo], 43)
    for j in range(13):
        a = mixpoint(left,right,j/12)
        b = mixpoint(lo,hi,j/12)
        timber(c, a, b, 6, uniform(21,123), 147)
    for i in range(8):
        t = i/7
        timber(c, mixpoint(left,lo,t), mixpoint(right,hi,t), 3.5)
    for a, b in [(left,lo),(right,hi)]:
        timber(c, a, b, 6.2)
        for t in (0, .34, .7, 1):
            p = mixpoint(a,b,t)
            pole(c, p, drop(p,-26))
        line(c, sweep(drop(a,-22), drop(b,-22), 3), 14, 2.4)


def pagoda(c):
    fortwall(c, (990,576), (1316,580), 641, 107, 11)
    doors(c, 1152, 581, 230, 80, 6)
    gallery(c, (1013,585), (1101,586), 37)
    gallery(c, (1203,586), (1293,583), 37)
    ramp(c)
    # Two complete tile courses. Each gallery overlaps the hip below.
    eaves(c, 1152, 506, 379, 74, .158)
    doors(c, 1152, 447, 177, 49, 6)
    gallery(c, (1049,451), (1255,451), 8, .93)
    eaves(c, 1152, 397, 323, 61, .137)
    timber_storey(c, 1152, 351, 147, 53, 4)
    gallery(c, (1064,352), (1240,352), 9, .86)
    eaves(c, 1152, 300, 271, 52, .116, tiled=.38)
    # The shinbashira projects through the unfinished crown. No spire yet.
    timber(c, (1152,251), (1152,174), 10)
    for d in (-1, 1):
        timber(c, (1152+d*56,252), (1152+d*55,216+6*d), 6.5)
        timber(c, (1152+d*72,244), (1152,197), 6)
        pole(c, (1152+d*39,245), (1152+d*27,199), 3.3)
        line(c, sweep((1152,184), (1152+d*117,280),8), 19, 1.52)
        lashing(c, 1152+d*55,233,3.8)
    lashing(c, 1152,198,4.3)
    lashing(c, 1152,177,3)
    pennant(c, 1149, 179, 55)
    joiner(c, 1124, 244, .87, "raise", -1)
    joiner(c, 1180, 244, .85, "kneel")


def hoists(c):
    # The large lift swings clear of the left-hand stage. A lighter lift on the
    # short return supplies roof tiles in a wicker basket.
    staging(c, [892,937,980], [597,544,486,420], -.044, .99)
    staging(c, [977,1027], [581,521,465,407,348], .135, .87)
    staging(c, [1267,1319,1361], [593,533,474,409,346,288], -.069, .92)
    staging(c, [1365,1411,1461], [590,536,483], -.041, 1.03)
    gallery(c, (1021,472), (1084,451), 12, .8)
    gallery(c, (1229,450), (1272,474), 17, .8)
    ladder(c, (904,590), (977,412), 17)
    ladder(c, (1268,473), (1332,290), 14)
    ladder(c, (1432,592), (1378,478), 17)
    joiner(c, 932,487,.78,"climb")
    joiner(c, 1411,526,.84,"climb",-1)
    line(c, sweep((979,237), (1121,305), 14), 15, 1.74)
    line(c, sweep((1317,261), (1198,322), 12), 15, 1.58)
    derrick(c, (980,416), (979,237), (807,284), (807,353), True)
    derrick(c, (1318,406), (1317,261), (1435,324), (1435,381), False)
    pole(c, (979,253), (979,214), 2.7)
    pennant(c, 979, 217, 41)
    pole(c, (1361,309), (1361,218), 2.9)
    pennant(c, 1360, 221, 37)
    # Men at the winding drum, at the ridge and at the receiving platform.
    line(c, [(894,406), (928,390), (973,374)], 18, 1.8)
    joiner(c, 909,416,.93,"haul")
    joiner(c, 941,415,1,"haul")
    joiner(c, 1000,347,.82,"kneel")
    joiner(c, 1285,280,.83,"kneel",-1)
    joiner(c, 1340,278,.9,"haul",-1)
    joiner(c, 1390,479,1,"raise")
    joiner(c, 1453,477,.92,"raise",-1)


def sawyard(c):
    jetty(c, 713, 1104, 613)
    jetty(c, 1208, 1504, 616)
    # Low, open cutting shed on the left; the trestles double as the landing.
    for x in (736, 772, 844, 879):
        timber(c, (x,608), (x,534), 6)
        for d in (-1,1):
            timber(c, (x,563), (x+19*d,541), 3.7)
    ink.roof(c, (706,524), (827,545), (902,529), (778,502), (841,505), 36)
    logs(c, 797,610,114,4,5,-.038)
    # Dressed logs staged for the next lift.
    logs(c, 1428,610,154,4,6,.022)
    logs(c, 1434,567,85,2,5,-.042)
    for x in (1238, 1303):
        for d in (-1,1):
            timber(c, (x,579), (x+15*d,615), 5.3)
        timber(c, (x-8,588), (x+7,588), 3.6)
    logs(c, 1271,584,123,1,5)
    # Plane the plank, pass it along and carry the next one onto the jetty.
    joiner(c, 1255,575,1.15,"kneel")
    joiner(c, 1308,575,1.03,"kneel",-1)
    joiner(c, 1343,613,1.1,"haul",-1)
    logs(c, 1004,582,166,1,4.3,-.023)
    joiner(c, 958,612,1.35,"carry")
    joiner(c, 1057,610,1.35,"carry")
    logs(c, 879,610,104,2,4.5)
    for x, w, h in [(702,157,51), (812,88,34), (1113,76,18),
                    (1249,69,21), (1428,141,31), (1532,133,55)]:
        verge(c, x, 645, w, h, 35)
    bollards(c, (692,29), (756,36), (867,30))
    bollards(c, (974,35), (1052,29))
    bollards(c, (1285,30), (1376,40), (1470,33))
    tide(c, (648,1105), (1167,1557))


def scaffold():
    print_shore("scaffold", [
        (woodlot, 948, 507, 62, .39, .67),
        (back_poles, 821, 401, 148, .46, .61),
        (pagoda, 994, 572, 38, .71, 1),
        (hoists, 576, 561, 46, .8, 1),
        (sawyard, 2588, 625, 17, .31, 1),
    ])


if __name__ == "__main__":
    plates = {"terraces": terraces, "scales": scales, "scaffold": scaffold}
    for name in argv[1:] or plates:
        plates[name]()
