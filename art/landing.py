"""Last bend of the river: a tidal gate and the same maple seen at the outset."""
from math import cos, pi, sin
from random import choice, gauss, uniform

from PIL import Image, ImageEnhance

from ink import (
    H, OUT, S, W, RED, bristle, brush, bush, cedar, dab, give_grain, image, junk,
    line, poly, reflect, save_plate, shore, spur, start, sweep,
)


def ripples(ctx, x, y, spread):
    for _ in range(210):
        px = gauss(x, spread*.42)
        py = gauss(y, 4)
        dab(ctx, px, py, uniform(1.4, 23), uniform(.1, .75), choice([30, 81, 220]), uniform(.18, .7))


def gate():
    start(145)
    c = brush((W,H), S)
    shore(c, 1410, 626, 208, 13, 44)
    for i in range(22):
        x = gauss(1402, 35)
        cedar(c, x, 623, uniform(22, 99), uniform(20, 74))
    shore(c, 784, 613, 127, 7, 75)
    for i in range(8):
        cedar(c, gauss(789, 17), 609, uniform(10, 41), uniform(50, 102))
    junk(c, 859, 643, .30, False)
    junk(c, 783, 643, .15, False)
    # The far end of each beam kicks upwards, with a strip of dry ink at the lip.
    for sign in (-1, 1):
        x = 1173 + sign*84
        xt = x-sign*10
        poly(c, [(x-12,645),(x+12,645),(xt+8,426),(xt-8,426)], (62, 38, 28))
        for _ in range(58):
            q = uniform(-8,8)
            line(c, [(x+q*1.4,641),(xt+q,438)],choice([26, 18, RED, 117]),uniform(.35,1.4),.63)
        for dy,width in [(0,15), (36,16), (40,14), (191,11), (199,14)]:
            xx = x - sign*dy*.046
            poly(c, [(xx-width,645-dy),(xx+width,645-dy),(xx+width,641-dy),(xx-width,641-dy)], 17)
        for dir in (-1,1):
            p = x+dir*24
            line(c, [(p,642),(p,586)],26,6)
            line(c, [(p+dir*4,598),(x,598)],22,5)
            line(c, [(p,637),(x,585)],24,4)
        ripples(c, x, 644, 64)
    for a,b,y,weight in [(1060,1286,475,11), (1058,1288,469,3),(1071,1275,435,13),
                         (1046,1300,427,10),(1032,1314,420,7)]:
        line(c, [(a,y),(b,y)], 23 if y!=427 else (112,48,28), weight)
    path = sweep((1016,385),(1330,385),26,70)
    poly(c, path+[(1301,421),(1045,421)], 18)
    line(c,path,13,7)
    line(c,[(x,y+5) for x,y in path],157,1)
    poly(c,[(1160,430),(1186,430),(1184,471),(1162,471)],22)
    line(c, [(1172,445),(1172,459)],178,1.8)
    rope = sweep((1098,486),(1248,486),19)
    line(c,rope,21,2.7)
    for x,y in rope[2:-1:2]:
        line(c,[(x,y),(x-1,y+9),(x+1,y+12),(x-3,y+18)],26,2.1)
    save_plate("gate", reflect(give_grain(image(c),1.2,1.55)))


def homecoming():
    start(752)
    c = brush((W,H), S)
    shore(c,1131,641,487,22,29)
    spur(c, [(942,622),(995,602),(1068,592),(1129,572),(1208,587),
        (1245,598),(1312,606),(1397,629)],634,41,10,1.25)
    for i in range(88):
        bush(c,gauss(1145,75),uniform(614,634),uniform(3,14),uniform(21,68))
    for x,y in [(948,641),(1108,643),(1190,644),(1298,642)]:
        ripples(c, x, y, 115)
    # Small landing stage. A few fine piles break the reflection at the waterline.
    for i in range(11):
        x = 829+i*16
        line(c,[(x,644),(x+gauss(0, .6),uniform(613,621))],22,uniform(2.6,4))
    line(c,[(818,624),(1001,619)],16,7)
    line(c,[(816,621),(998,616)],126,1.6)
    ripples(c, 851, 643, 72)
    tree = Image.open(OUT.parent/"scene"/"maple.webp").convert("RGBA")
    tree = ImageEnhance.Color(tree).enhance(.84)
    tree = tree.resize((736*S,460*S),Image.Resampling.LANCZOS)
    island = image(c)
    island.alpha_composite(tree, (722*S,137*S))
    save_plate("maple", reflect(give_grain(island,1.47,1.37)))


def reeds():
    start(695)
    c=brush((W,H),S)
    for i in range(460):
        x=gauss(1240,83)
        height=uniform(15,151)+max(0,80-abs(1240-x)*.58)
        gust=height*uniform(.27,1.25)
        bristle(c,[(x,1009,uniform(1,3.5)),(x-gust*.31,1000-height*.72,uniform(1,3)),
                   (x-gust,1000-height,.05)],uniform(16,82),uniform(.55,1))
    for j in range(55):
        x=gauss(1240,69)
        h=uniform(72,295)
        lean=uniform(.21,.67)*h
        bristle(c, [(x,1008,1.75),(x-lean*.31,1000-.64*h,.95),
                    (x-lean,1000-h,.38)],23,.9)
        a=uniform(3.21,3.78)
        size=uniform(24,77)
        line(c,[(x-lean,1000-h),(x-lean+size*cos(a),1000-h+size*sin(a))],18,.85)
        for k in range(90):
            u=uniform(0,1)
            sx=x-lean+u*size*cos(a)
            sy=1000-h+u*size*sin(a)
            line(c,[(sx,sy),(sx-uniform(3,19),sy+gauss(0,6)*sin(u*pi))],
                 uniform(15,71),uniform(.27,1.13),uniform(.37,.85))
    save_plate("reeds",give_grain(image(c),.53,1.57))


if __name__ == "__main__":
    gate()
    homecoming()
    reeds()
