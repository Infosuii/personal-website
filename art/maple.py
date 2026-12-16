"""A swept Japanese maple. Each crown of leaves grows out of a hand-placed fork."""
from math import cos, sin, pi, hypot
from random import gauss, random, uniform

import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline

from paint import brush, image, noise, pixels, start, write


# x, y and radius along each main limb, starting with the root flare.
LIMBS = [
    [(873,917,36),(821,945,22),(770,961,12),(673,980,0)],
    [(859,900,31),(925,936,25),(1015,957,9),(1062,982,0)],
    [(929,997,91),(881,943,60),(855,886,48),(796,808,44),(804,757,45),
     (849,690,41),(919,630,34),(950,559,29),(934,487,26),(889,396,17),
     (907,332,14),(965,268,9),(937,187,5),(857,130,1)],
    [(819,785,31),(751,691,28),(676,658,23),(556,641,19),(457,581,16),
     (369,543,14),(286,539,9),(204,516,6),(98,529,1)],
    [(655,658,19),(562,660,13),(471,635,10),(417,639,6),(356,658,4),(268,655,1)],
    [(577,645,14),(504,555,11),(433,522,8),(407,469,6),(326,431,3),(173,443,1)],
    [(843,701,26),(843,624,18),(795,556,16),(768,464,11),(685,394,7),(625,313,4),(523,282,1)],
    [(797,561,11),(697,522,9),(628,461,7),(554,448,5),(501,405,4),(376,389,1)],
    [(938,581,18),(924,518,15),(843,431,10),(831,335,8),(746,288,6),(654,212,1)],
    [(819,750,30),(918,675,25),(1049,627,21),(1148,616,17),(1229,565,14),
     (1325,529,9),(1389,455,6),(1490,436,1)],
    [(1050,624,11),(1100,652,8),(1174,661,6),(1208,688,4),(1289,682,1)],
    [(1163,606,12),(1270,577,9),(1345,579,6),(1430,552,3),(1476,587,1)],
    [(948,569,21),(1033,503,17),(1112,436,13),(1155,339,10),(1195,291,5),(1217,257,1)],
    [(1092,456,10),(1177,433,8),(1286,375,5),(1384,378,2)],
    [(953,568,11),(1017,587,8),(1073,556,5),(1092,493,1)],
    [(944,271,11),(885,237,9),(838,177,8),(764,155,4),(635,156,1)],
    [(776,712,10),(732,702,8),(689,716,5),(633,704,2),(555,720,.4)],
    [(1273,563,7),(1348,565,6),(1379,596,3),(1367,626,2),(1418,669,.3)],
]

# x, y, radii, tilt, attachment x/y. Distant pads show through the crown.
FAR = [
    (698,364,172,83,-.18,765,463),(948,320,115,65,-.08,923,493),
    (1150,506,88,39,.15,1040,621),(1282,407,132,64,.02,1235,550),
    (387,493,61,36,-.22,506,572),(619,519,103,50,-.14,669,655),
    (948,445,63,51,.09,944,565),(802,448,98,56,.19,850,624),
    (1200,569,124,33,.15,1049,627),(266,546,132,39,.17,421,553),
]
NEAR = [
    (713,135,140,52,-.07,847,208),(864,149,146,73,.16,932,254),
    (535,170,92,27,-.12,704,153),(777,246,171,77,.13,834,330),
    (557,262,154,52,-.14,672,387),(407,248,89,42,-.3,617,304),
    (308,298,75,27,-.15,425,260),(1180,214,110,65,.25,1136,362),
    (1055,228,115,53,-.08,1112,317),(1222,293,159,52,.24,1136,369),
    (947,317,133,58,-.28,921,440),(1348,333,85,38,.29,1293,377),
    (1388,415,104,35,.2,1350,500),(1082,376,130,55,.20,1073,519),
    (340,392,169,49,-.17,475,443),(574,342,138,47,-.26,614,443),
    (205,410,83,27,-.18,317,522),(151,528,87,36,-.32,329,544),
    (289,489,110,44,-.18,359,545),(483,457,101,38,-.18,508,557),
    (645,417,132,54,.13,731,539),(850,395,93,34,.21,838,465),
    (1011,458,89,31,.18,980,532),(1280,468,139,52,.03,1283,546),
    (1470,469,74,31,.2,1388,527),(1228,550,57,22,-.1,1232,564),
    (1407,581,100,36,.19,1330,577),(1470,631,59,26,.36,1393,577),
    (342,592,118,38,-.21,469,626),(209,663,137,38,-.23,407,647),
    (571,533,100,34,.03,658,487),(698,591,57,27,.18,770,549),
    (1175,631,59,24,.34,1080,634),(1278,669,96,27,-.05,1184,663),
    (509,710,71,19,-.18,616,710),(621,683,69,26,.11,644,703),
]


def limb(ctx, knots):
    pts = np.array(knots)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts[:, :2], axis=0), axis=1))]
    n = round(d[-1])
    x, y, r = CubicSpline(d, pts)(np.linspace(0, d[-1], n)).T
    r = np.maximum(0, r)
    angle = np.arctan2(np.gradient(y), np.gradient(x))
    norm = np.array([-np.sin(angle), np.cos(angle)])
    center = np.stack((x, y))
    drift = noise((n, 1), 47, 5)[0] * (r * .17 + 1.34)
    center += norm * drift
    radius = r * (1 + noise((n, 1), 38, 6)[0] * .112)
    ctx.set_source_rgb(.089, .078, .068)
    for side in [1, -1]:
        outline = center + norm * (radius * side + noise((n, 1), 6, 3)[0] * .7)
        for p in outline.T[::side]:
            ctx.line_to(*p)
    ctx.fill()

    # Streaks follow the grain, including around the twists at the root.
    for _ in range(260):
        edge = uniform(-.96, .96)
        start = int(random() * n)
        length = min(int(uniform(14, 230)), n - start)
        seg = slice(start, start + length)
        path = center[:, seg] + norm[:, seg] * radius[seg] * (edge + .042 * noise((length, 1), 27, 4)[0])
        glow = max(0, -.91 * edge * norm[0, start] - .48 * norm[1, start] * edge)
        v = uniform(.02, .2) + glow**2 * random() * .38
        ctx.set_source_rgba(v, v * .94, v * .84, .59)
        ctx.set_line_width(uniform(.28, 1.2) + .035 * r[start])
        for p in path.T:
            ctx.line_to(*p)
        ctx.stroke()


def twig(ctx, x, y, a, b, r):
    length = hypot(a - x, b - y)
    bend = uniform(-.16, .16) * length
    old_x, old_y = x, y
    for j in range(1, 9):
        t = j / 8
        nx = x + (a - x) * t + gauss(0, .026 * length)
        ny = y + (b - y) * t + gauss(0, .02 * length) + sin(pi*t) * bend
        ctx.set_line_width(max(.4, r * (1.18 - t)))
        ctx.move_to(old_x, old_y)
        ctx.line_to(nx, ny)
        ctx.stroke()
        if j == 5 and r > 1.6:
            twig(ctx, nx, ny, a + gauss(0, 30), b + gauss(0, 22), .94)
        old_x, old_y = nx, ny


def sprigs(ctx, pads, distant):
    ctx.set_source_rgb(.128, .088, .071)
    for x, y, w, h, tilt, ax, ay in pads:
        elbow = (ax + (x - ax) * .44 + uniform(-12, 12), ay + (y - ay) * .53)
        twig(ctx, ax, ay, *elbow, max(4.5, w * .062))
        for i in range(12):
            dx = uniform(-w, w)
            dy = (h * uniform(-.5, .97) + tilt * dx)
            twig(ctx, *elbow, x + dx, y + dy, uniform(1, 3.7))

    # Paint the pads as many overlapping sprays on exposed and shaded faces.
    for x, y, w, h, tilt, ax, ay in pads:
        patches = []
        for _ in range(int(w * h * .009) + 4):
            a = uniform(-pi, pi)
            d = random()**.54
            u, v = d * cos(a), d * sin(a)
            patches.append((random() - .55 * d, u, v))
        for z, u, v in sorted(patches):
            px, py = x + w * u, y + h * v + tilt * u * w
            size = uniform(10, 31)
            shade = .52 - .4*v - .11*u + .16*z + gauss(0, .122) - .46*distant
            ctx.set_source_rgba(.13, .08, .055, .9)
            ctx.set_line_width(.9)
            ctx.move_to(px + (ax - px)*.12, py + (ay - py)*.12)
            ctx.line_to(px - size * .7, py + size * .23)
            ctx.stroke()
            for i in range(55):
                a = uniform(-pi, pi)
                d = random()**.55 * size
                lx, ly = cos(a) * d, sin(a) * d * .7
                k = max(.03, min(1.1, shade - .20 * ly / size + gauss(0, .087)))
                ctx.set_source_rgb(.151 + .698*k, .039 + .146*k**2, .047 + .06*k)
                q = uniform(1, 4.6)
                stem = (px + lx, py + ly + tilt * lx)
                ctx.move_to(*stem)
                for r in (1, .4, 1.3, .64, 1.15, .7, 1.4):
                    ctx.line_to(stem[0] + q*r*cos(a), stem[1] + q*r*sin(a))
                    a += .75
                ctx.close_path()
                ctx.fill()


def maple():
    start(819)
    ctx = brush((1600, 1000), 2)
    sprigs(ctx, FAR, True)
    for pts in LIMBS:
        limb(ctx, pts)
        for x, y, r in pts[2:]:
            if r < 22 and random() < .52:
                a = x + uniform(-98, 64)
                b = y + uniform(-72, 46)
                ctx.set_source_rgb(.098, .083, .078)
                twig(ctx, x, y, a, b, min(3.6, r * .37))
    sprigs(ctx, NEAR, False)
    tree = image(ctx)
    color = np.asarray(tree.convert("RGB")).astype("f")
    speckle = noise(tree.size, 24, 6, .72) * .076 + noise(tree.size, 2) * .076
    color *= 1 + speckle[..., None]
    result = pixels(color)
    result.putalpha(tree.getchannel("A"))
    return result.resize((1800, 1125), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    write(maple(), "maple", 83)
