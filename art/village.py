"""Evening crossing — the fishing village register of the handscroll."""
from math import cos, sin
from random import choice, gauss, random, uniform

import numpy as np

import ink
from ink import (
    W, H, S, RED, RICE, atmosphere, bristle, brush, bush, cedar, dab, drop,
    give_grain, image, line, mixpoint, pinepad, poly, spur, start, sweep, village,
)

TIDE = 646


def bands(c, path, marks):
    """Split a long brushstroke into the face, lip and glint of a timber."""
    for dy, tint, width in marks:
        line(c, [drop(p, dy) for p in path], tint, width)


def traveller(c, x, y, scale, parasol=False, staff=True):
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    for dx in (-5, 4):
        line(c, [(dx, 0), (.6*dx, -9)], 16, 2)
    poly(c, [(-8,-4),(-4,-19),(-5,-28),(-2,-33),(3,-33),(6,-22),(3,-15),(7,-4)], 14)
    line(c, [(-3,-31),(1,-23),(4,-30)], 184, 1)
    dab(c, 0, -35, 3.4, 4, 18)
    if parasol:
        dab(c, -3, -38, 2.4, 2.7, 13)
        line(c, [(4,-19),(-7,-58)], 14, 1.5)
        line(c, [(1,-25),(7,-24),(4,-27)], 25, 3.6)
        fan = sweep((-26,-42), (16,-49), -1)
        poly(c, [(-26,-42),(-19,-50),(-7,-55),(4,-54),(16,-49)], RED)
        for p in fan[::2]:
            line(c, [(-7,-55),p], (72,19,15), .56, .77)
        line(c, fan, 18, 1.45)
    else:
        poly(c, [(-10,-36),(-1,-43),(10,-37)], 15)
        line(c, [(-8,-36),(9,-37)], 27, 1.8)
        line(c, [(-2,-25),(7,-22),(10,-26)], 21, 3)
        if staff:
            line(c, [(10,-33),(6,1)], 15, 1.6)
    c.restore()


def crossing(c):
    # The arc is sampled by angle, so the posts crowd together on the steep banks.
    def deck(t):
        return 1080 + 288*sin(.94*t), 446 + 320*(1-cos(.94*t)) - 10*t

    for side in (-1, 1):
        def foot(dx, y):
            return 1080 + side*dx, y - side*6

        for a,b,w in [((196,637),(189,529),8), ((164,639),(161,512),7),
                      ((152,642),(135,497),6), ((210,625),(115,486),8),
                      ((153,638),(189,550),4), ((166,632),(104,477),6),
                      ((136,537),(204,574),4), ((143,590),(195,611),4)]:
            path = [foot(*a), foot(*b)]
            line(c, path, 16, w)
            line(c, [(x-w*.26,y) for x,y in path], 150, w*.17, .82)
        for dx in (152,164,187):
            for y in (594,598,636):
                line(c, [foot(dx-6,y),foot(dx+5,y)], 12, 3)

    ts = [i/120 for i in range(-120,121)]
    rim = [deck(t) for t in ts]
    rib = [drop(deck(t), 23+21*t**4) for t in ts]
    far = [(x+6,y+10) for x,y in rib]
    poly(c, rim + far[::-1], 18)
    for a,b in zip(rib[::3], far[::3]):
        line(c, [a,b], choice([36,68,150]), uniform(.4,1.8), .55)
    line(c, far, 9, 3)
    poly(c, rim + rib[::-1], 87)
    for _ in range(860):
        i = int(random()*226)
        k, f = i + int(uniform(1,14)), random()
        line(c, [mixpoint(rim[j],rib[j],f) for j in (i,k)],
             choice([11,17,42,205]), uniform(.32,1.3), uniform(.14,.74))
    for a,b in zip(rim[::5], rib[::5]):
        line(c, [a,b], 18, uniform(1.5,3))
    bands(c, rib, [(-5,18,8),(-7,92,1),(-2,145,1.3),(0,17,2.7)])
    bands(c, rim, [(6,17,7),(9.6,139,1.1),(3,121,1.5),(0,16,5),(-2,RICE,1.4)])
    for a,b in zip(rim[::10], rib[::10]):
        line(c, [a,b], 12, 4)
        dab(c, *drop(a,5), 1.15, 1, 199)
        dab(c, *b, 3, 2, 13)

    # Far railing, then the people on the crown, then wet vermilion lacquer.
    back = [(x+6,y+5) for x,y in rim]
    bands(c, back, [(-24,(93,32,19),2.6),(-12,27,1.5)])
    for p in back[::12]:
        line(c, [p,drop(p,-27)], 26, 2.2)
    traveller(c, *deck(-.086), 1.09, True)
    traveller(c, *deck(.089), 1)
    for i,p in enumerate(rim[::4]):
        w = 2.4 if i%3 == 0 else 1.1
        line(c, [p,drop(p,-24)], RED, w)
    dark = (91,21,14)
    bands(c, rim, [(-5,dark,3.5),(-6,RED,2.3),(-13,RED,2.5),
                   (-23,20,6.3),(-23.5,RED,4.8),(-25.5,(231,120,73),.85)])
    for p in rim[::24]:
        x,y = drop(p,gauss(0,.8))
        line(c, [p,(x,y-30)], dark, 5.9)
        line(c, [(x-.6,y-2),(x-.6,y-30)], RED, 4)
        line(c, [(x-2,y-4),(x-2,y-28)], (232,125,74), .9)
        for z in (0,-28):
            line(c, [(x-3,y+z),(x+3,y+z)], 15, 2.4)
        dab(c, x, y-33, 3.4, 3.6, 15)
        poly(c, [(x-3,y-34),(x,y-40),(x+3,y-34)], 16)
        dab(c, x-1.1, y-34, .84, 1, RICE)


def lantern(c, x, y):
    line(c, [(x,y),(x,y+23)], 12, .9)
    dab(c, x, y+11, 5.6, 7.4, (110,22,15))
    dab(c, x-.8, y+11, 4.9, 7, (207,44,22))
    for v in (7,10,13,16):
        line(c, sweep((x-4,y+v),(x+4,y+v),.4), (106,27,19), .5)
    for v in (4,18):
        line(c, [(x-2.8,y+v),(x+2.8,y+v)], 14, 2)
    dab(c, x-1.8, y+10, .9, 2.3, (253,201,132), .78)


def boathouse(c, x, y, width, loft=False, lamps=(), thatch=False):
    """The open bays face the landing. A negative width turns the gable."""
    c.save()
    c.translate(x, y)
    c.scale(width/124, abs(width)/124)
    h = 55 if loft else 38
    joint = uniform(-13,14)
    front, corner, side = (-53,-5), (joint,0), (54,-11)
    for a,b,v in [(front,corner,222), (corner,side,146)]:
        poly(c, [a,b,drop(b,-h),drop(a,-h)], v)
        for i in range(48):
            p = mixpoint(a,b,random())
            line(c, [p,drop(p,-h)], choice([18,34,245]), uniform(.4,2.8), uniform(.06,.5))
        n = round((b[0]-a[0])/19)
        for j in range(n):
            p,q = [mixpoint(a,b,(j+t)/n) for t in (.08,.91)]
            poly(c, [p,q,drop(q,-24),drop(p,-24)], choice([15,22,41,59]))
            if j%2 or thatch:
                if thatch and j:
                    poly(c, [drop(p,-8),drop(q,-8),drop(q,-23),drop(p,-23)], 215)
                for i in range(1,8):
                    r = mixpoint(p,q,i/8)
                    line(c, [r,drop(r,-23)], 36 if thatch else 171, uniform(.56,1.7))
                bands(c,[p,q],[(-7,14,2),(-17,28,1)])
            if loft:
                poly(c, [drop(p,-31),drop(q,-31),drop(q,-47),drop(p,-47)], v+12)
                for i in range(5):
                    r = mixpoint(p,q,i/4)
                    line(c, [drop(r,-30),drop(r,-48)], 23, 1.3)
                bands(c, [p,q], [(-37,30,1.4),(-46,18,3)])
            line(c, [p,drop(p,-h)], 19, 2)
        bands(c, [a,b], [(0,15,4),(-3,143,1),(-24,13,4),(-h+2,13,7)])
        if loft:
            bands(c, sweep(a,b,1), [(-26,12,5),(-29,205,1.3),(-31,26,2)])
    for p in (front,corner,side):
        line(c, [p,drop(p,-h)], 15, 4.5)

    a,b,d = (-63,-h-10),(joint+5,-h-1),(65,-h-15)
    peak = ((joint-53)*.5, -h-uniform(33,45))
    ridge = (39,peak[1]-8)
    poly(c, [a,peak,b], 66 if thatch else 202)
    if thatch:
        for i in range(71):
            p = drop(mixpoint(a,b,i/70),uniform(-1,6))
            line(c,[peak,p],choice([13,18,91,154]),uniform(.4,2.8),.79)
        bands(c, [a,b], [(0,15,2)])
    else:
        for i in range(9):
            p = mixpoint(a,b,(i+1)/10)
            line(c, [p,drop(p,(peak[1]-p[1])*(1-abs(i-4)/5))], 24, 4 if i==4 else 2)
        bands(c, [a,b], [(0,16,5),(-4,68,2)])
    eave = sweep(b,d,4,36)
    poly(c, [peak,ridge] + eave[::-1], 31)
    for i,p in enumerate(eave):
        q = mixpoint(peak,ridge,i/36)
        line(c, sweep(q,p,uniform(1,5),9), choice([9,17,23,86,156,207]),
             uniform(.5,2), uniform(.3,.91))
        line(c, [p,drop(p,3)], 19, 1.4)
    for p,q in ((a,peak),(peak,b),(b,d),(ridge,d),(peak,ridge)):
        bands(c, sweep(p,q,3), [(0,13,5.4),(-1.7,179,1.1),(-3.2,19,1.4)])
    if thatch:
        line(c, sweep(peak,ridge,1), 21, 9)
        for i in range(8):
            x,y = mixpoint(peak,ridge,i/7)
            line(c, [(x-3,y-7),(x+4,y+7)], 12, 2.6)
    for p in (peak,ridge):
        dab(c, *p, 4.5, 4, 18)
    for px in lamps:
        lantern(c, px, -h-3)
    c.restore()


def jetty(c, lo, hi, y):
    n = round((hi-lo)/17)
    for i in range(n+1):
        x = lo+i*(hi-lo)/n
        base = (x+gauss(0,1.8), TIDE+gauss(-2,1))
        line(c, [(x-4,y),drop(base,-6)], 64, 4, .8)
        line(c, [(x,y),base], 15, uniform(3.1,6))
        line(c, [(x-2,y+4),(base[0]-2,base[1])], 145, 1, .84)
        if i and i%3:
            line(c, [(x-15,y+3),(x,TIDE-9)], 19, uniform(1.4,3.2))
        line(c, [(x-3,y+9),(x+3,y+9)], 17, 3)
    bands(c, [(lo-6,y),(hi+7,y)], [(1,11,7),(0,130,1),(-3,205,1.4)])


def nets(c, a, b):
    # Hanging seine with a sagging line of floats.
    for p in (a,b):
        line(c, [drop(p,-5),(p[0]+uniform(-4,4),TIDE-2)], 15, 2.9)
    upper = sweep(a,b,12)
    lower = sweep(drop(a,13),drop(b,17),27)
    poly(c, upper+lower[::-1], 26, .22)
    line(c, upper, 24, 1.3)
    for i,p in enumerate(upper):
        for j in (i-4,i+4):
            if 0 <= j <= 20:
                line(c, [p,lower[j]], 16, .68, .78)
        if not i%3:
            dab(c, *p, 1.9, 1.3, 21)


def punt(c, x, y, scale, fisher=False):
    c.save()
    c.translate(x,y)
    c.scale(scale,scale)
    poly(c, [(-59,-17),(-39,-10),(8,-9),(36,-11),(59,-20),(47,-7),
             (19,0),(-24,0),(-44,-5)], 14)
    line(c, sweep((-53,-13),(50,-15),6), 203, 1.2)
    if fisher:
        traveller(c, -26, -8, .76, staff=False)
        line(c, [(-32,-41),(12,5)], 16, 1.7)
        for u in (14,28):
            dab(c, u,-10, 7,5, 29)
            line(c, [(u-4,-13),(u+4,-13)], 128, 1)
    else:
        poly(c, [(-31,-8),(-22,-18),(-3,-17),(6,-7)], 29)
        for i in range(6):
            line(c, [(-22+i*4,-16),(-28+i*4,-8)], 160, 1)
    c.restore()


def black_pine(c, limbs):
    for branch, _ in limbs:
        bristle(c, branch, uniform(12,28), dry=.23)
        for a,b in zip(branch,branch[1:]):
            for _ in range(int(2*a[2])):
                x,y = mixpoint(a,b,random())
                x += uniform(-.84,.4)*a[2]
                end = x+(b[0]-a[0])*.22, y+(b[1]-a[1])*.26
                line(c, [(x,y),end], uniform(73,203),uniform(.45,2.2),uniform(.15,.78))
    for branch, (r,h,tilt) in limbs:
        x,y,_ = branch[-1]
        pinepad(c, x,y,r,h,tilt,uniform(10,43))
        u = x+uniform(-.76,.52)*r
        v = y+tilt*(u-x)-uniform(-.17,.85)*h
        pinepad(c, u,v,r*uniform(.32,.66),h*.79,tilt-.19,uniform(8,26))


def banks(c):
    # Fringes of the two islands, seen through the arch and between the piles.
    for shore in (
        [(636,626),(724,572),(792,509),(839,501),(932,587),(1024,626)],
        [(1163,626),(1230,552),(1334,463),(1413,496),(1514,589),(1567,626)],
    ):
        spur(c, shore,626,104,7,1.9)
        for (x,y),(u,v) in zip(shore,shore[1:]):
            for _ in range(round((u-x)/3)):
                px,py = mixpoint((x,y),(u,v),random())
                cedar(c, px,py+14,uniform(.09,.74)*(632-py),uniform(30,132))
            for px in range(x+8,u,14):
                _,py = mixpoint((x,y),(u,v),(px-x)/(u-x))
                py = min(py+uniform(4,23),622)
                village(c, px,py,uniform(13,28))
                bush(c, px+7,py,uniform(4,10),uniform(24,77))
    for x,y,w in [(717,571,61),(760,540,-64),(828,520,85),(888,560,-65),
                  (1287,506,77),(1349,481,-103),(1424,521,86),(1484,573,-68)]:
        boathouse(c,x,y,w)


def headlands(c):
    for x,y,h in [(769,536,69),(849,542,83),(1292,517,74),(1380,494,72),(1442,553,115)]:
        for _ in range(10):
            cedar(c,gauss(x,19),y+gauss(0,5),uniform(.16,1.23)*h,uniform(23,83))
    black_pine(c, [
        ([(839,557,9),(832,511,7),(810,481,5),(814,452,4),(792,429,2),(766,426,.2)], (36,16,.05)),
        ([(811,481,4),(795,474,3),(772,481,1.7),(752,475,.2)], (34,14,-.06)),
        ([(812,461,4),(836,443,2.6),(852,445,1),(866,438,.1)], (27,13,-.11)),
        ([(799,433,2),(809,420,1.7),(798,411,.2)], (33,16,.07)),
        ([(808,422,2),(821,401,1.9),(832,396,1.1)], (25,14,.18)),
        ([(810,461,2),(799,451,1),(786,453,.1)], (21,8,.04)),
        ([(835,513,4),(846,489,3),(854,476,1),(873,468,.2)], (30,14,-.21)),
    ])
    black_pine(c, [
        ([(1330,549,17),(1316,493,13),(1274,452,10),(1280,415,8),
          (1250,400,6),(1242,373,4),(1206,351,3),(1179,356,1.7),(1146,346,.3)], (47,18,.05)),
        ([(1277,438,6),(1314,419,4),(1322,393,2),(1305,373,.2)], (43,19,.14)),
        ([(1251,398,5),(1221,405,3),(1185,390,2),(1165,390,.2)], (42,13,-.06)),
        ([(1247,382,4),(1254,353,3),(1234,331,.2)], (48,22,.08)),
        ([(1207,351,2),(1200,338,1),(1191,330,.1)], (26,14,-.19)),
        ([(1220,405,2.5),(1225,388,1),(1211,379,.1)], (31,12,.09)),
        ([(1276,452,5),(1256,450,3),(1245,437,2),(1226,437,.2)], (32,14,.08)),
        ([(1274,431,3),(1261,412,2),(1282,395,1.3)], (21,9,.16)),
        ([(1335,405,2),(1352,383,1),(1342,378,.3)], (17,10,.04)),
        ([(1316,408,3),(1347,407,2),(1370,399,.3)], (36,15,.01)),
    ])
    for shore in (
        [(664,639),(744,569),(829,515),(882,544),(929,639)],
        [(1229,639),(1274,529),(1332,482),(1444,552),(1540,639)],
    ):
        spur(c,shore,639,61,10,.96)
    boathouse(c,746,583,-71)
    boathouse(c,848,559,-88,lamps=[-45])
    boathouse(c,1276,546,87,lamps=[-36,-20])
    boathouse(c,1405,551,114,True)


def waterfront(c):
    jetty(c,694,834,607)
    jetty(c,1302,1418,600)
    jetty(c,1422,1478,612)
    boathouse(c,790,607,128,lamps=[-39,40],thatch=True)
    boathouse(c,1457,612,-88,thatch=True)
    boathouse(c,1365,600,-133,True,[-46,-26,45])
    for a,b in [(823,936),(1227,1315)]:
        for _ in range(140):
            u = uniform(a,b)
            r = uniform(2,11)
            y = 643-r-68*(1-((u-a)/(b-a)*2-1)**2)*random()
            bush(c, u,y,r,uniform(17,96))
    nets(c, (668,558),(732,545))
    nets(c, (1476,566),(1533,586))
    lantern(c,710,554)
    # A ladder down to the skiffs, slack mooring lines and two wicker creels.
    for x in (1314,1323):
        line(c, [(x,591),(x+10,644)], 16, 3.8)
        line(c, [(x-1,591),(x+9,644)], 173, .9)
    for i in range(7):
        line(c, [(1314+i,597+i*7),(1324+i,597+i*7)], 15, 2.4)
    for x in (694,707):
        poly(c, [(x-7,595),(x-5,605),(x+6,605),(x+7,595)], 30)
        for y in (597,600,603):
            line(c, [(x-5,y),(x+5,y)], 156, 1)
    for x,h,tie in [(682,31,715),(787,46,816),(1386,35,1418),(1510,23,1478)]:
        line(c, [(x,TIDE),(x+1,TIDE-h)], 19, 3)
        line(c, sweep((x,TIDE-h+4),(tie,608),11), 18, 1.2)
    for x in (674,892,1251,1527):
        for _ in range(65):
            u = gauss(x,13)
            y = gauss(642,2)
            line(c, [(u,y),(u+gauss(-4,4),y-23*random()**2)], uniform(19,91), uniform(.44,1.62),.81)
    for left,right in [(642,951),(1039,1137),(1209,1554)]:
        for _ in range(round((right-left)*1.2)):
            x = uniform(left,right)
            y = gauss(TIDE-2,2.3)
            dab(c,x,y,uniform(1,17),uniform(.13,.96),choice([14,22,53,183,229]),uniform(.17,.84))
    punt(c,735,TIDE,.83)
    punt(c,1089,TIDE-1,.88,True)
    punt(c,1455,TIDE-1,.84)


def paint():
    start(470)
    c = brush((W,H),S)
    banks(c)
    scene = atmosphere(image(c),586,72,.68)
    scene.putalpha(scene.getchannel("A").point(lambda p: p*.83))
    c = brush((W,H),S)
    headlands(c)
    scene.alpha_composite(atmosphere(image(c),539,32,.43))
    c = brush((W,H),S)
    crossing(c)
    waterfront(c)
    scene.alpha_composite(atmosphere(image(c),609,36,.35))
    plate = ink.reflect(give_grain(scene,1.04,1.37), TIDE)
    # Let the outermost nets and reflected ripples dissolve before the joins.
    fade = ink.clamp((478 - abs(np.arange(W*S)/S - 1100))/80)
    plate.putalpha(ink.pixels(np.asarray(plate.getchannel("A")) * fade))
    return plate


if __name__ == "__main__":
    ink.save_plate("village", paint())
