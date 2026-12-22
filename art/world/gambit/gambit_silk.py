# The five seals: barley, the compass, sun over three ridges, crescent and pine.
SEALS = ("#33221b", "#333656", "#ffe7a2", "#ffdc87", "#ffdf95")
LAC = "#361913"

def brocade(i):
    def make(t):
        u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split()
        x, y = (u - .5) * 3, (v - .672) * 8.25
        r = (x * x + y * y) ** .5
        angle = y._m("ARCTAN2", x)
        d = lambda a, b: 1. - smooth(t, b, b + .018, a)
        line = lambda a, b, k: d((a - b).abs(), k)
        if i == 0:
            sign = d(x.abs(), .042) * d(y.abs(), .74)
            for h in (-.49, -.16, .17):
                sign = sign.max(d((y - h - x.abs() * .8).abs() + x.abs() * .26, .15))
            sign = sign.max(d(x.abs() + (y - .56).abs() * .57, .142))
        elif i == 1:
            sign = d(r * (.83 + (angle * 4).sin().abs() * 2.4), .72) * (1 - d(r, .18))
            sign = sign.max(d(r, .103))
        elif i == 2:
            sign = d((x * x + (y - .33) ** 2) ** .5, .315)
            for h in (-.08, -.35, -.62):
                sign = sign.max(line(y + x.abs() * .48, h, .085))
            sign = sign.max(d((angle * 12).sin().abs(), .20) * smooth(t, .53, .56, r) * smooth(t, .1, .3, y))
        elif i == 3:
            sign = d(r, .756) * (1 - d(((x - .28) ** 2 + (y - .16) ** 2) ** .5, .65))
            th = (y - .25)._m("ARCTAN2", x - .26)
            sign = sign.max(d(((x - .26) ** 2 + (y - .25) ** 2) ** .5 + (th * 3).sin().abs() * .21, .372))
        else:
            sign = d(x.abs(), .045) * d(y.abs(), .73)
            for j in range(3):
                sign = sign.max(d(y + x.abs() * 1.14, .74 - j * .33) * (1 - d(y, .29 - j * .4)))
        ink = line(r, .986, .054).max(line(r, .87, .011)).max(sign * d(r, .77))
        side = u.min(1 - u)
        hem = line(side, .041, .008).max(line(side, .074, .003)).max(line(v, .954, .013))
        hem = hem.max(line(v, .112, .006)).max(line(v, .146, .003))
        # Gold-thread broken waves at the foot, two offset rows of scallops.
        for j in (0, 1):
            a, b = (u * 4. + .5 * j).fract() - .5, (v - .134) * 11. - j * .28
            rad = (a * a + b * b) ** .5
            hem = hem.max(line((rad * 8).fract(), .5, .165) * d(rad, .492) * d(b * -1., 0.) * smooth(t, .08, .09, side))
        slub = noise(t, vec(t, u * 145., v * 66., 0.), 1., 3)
        yarn = (u * 680.).sin() * (v * 1680.).sin()
        shade = noise(t, vec(t, u * 6., v * 2., 1.), 1., 4)
        dye = vec(t, *C_(DYES[i])) * (.68 + .7 * shade)
        c = mix(t, ink.max(hem), dye, C_(SEALS[i])) * (.87 + .27 * slub + yarn * .07)
        return surface(t, c, .74, slub + yarn * .2 + ink * .4, .27, .007, .26, .28, c * .31)
    return material("Woven seal | " + REALMS[i], make)

SEAL_SILK = [brocade(i) for i in range(5)]
FLAG_SILK = [material("War pennant " + name, crest_(DYES[i], SEALS[i], 4 + i, SEALS[i], .18))
             for i, name in enumerate(REALMS)]

# A standard is sewn to its crossbar at seven points. The free end bellies
# downwind, with two cuts in the tail; folds come out from the bindings.
def standard(i, head, yaw, w, length, seed, grand=True, gust=.47):
    u, v = np.meshgrid(np.linspace(-.5, .5, 33), np.linspace(0., 1., 44))
    x0 = .96 * u + .026 * np.sin(u * 11)
    b = (.042 * np.sin(u * 15 + v * 3 + seed) + .017 * np.sin(u * 35 - v * 4)) * ss(0, .12, v)
    b += .071 * np.sin(v * 8 + u * 2.1) * v
    cut = np.maximum(0., 1 - np.abs(u * 4)) * .19 + np.abs(u) * .08
    z = -length * v + w * (cut + .13 * np.sin(u * 6 + seed)) * v ** 6
    P = turn(np.stack([w * x0, w * b, z], -1), yaw) + head
    P += WIND * w * gust * (v ** 1.84)[..., None]
    cloth(REALMS[i] + " | silk", P, v ** .91, SEAL_SILK[i] if grand else FLAG_SILK[i],
          w * .104, w * .38, 2.75, seed=seed)
    k = Works(seed)
    k.pole((-.645 * w, 0, .054 * w), (.645 * w, 0, .054 * w), .028 * w, LAC, m=12)
    for e in (-1, 1):
        k.pole((.56 * w * e, 0, .054 * w), (.65 * w * e, 0, .054 * w), .034 * w, GOLD, m=10, kind="metal")
        k.blob((.675 * w * e, 0, .054 * w), (.075 * w, .082 * w, .082 * w), GOLD, kind="metal")
    p = np.column_stack([np.linspace(-.46, .46, 7) * w, np.zeros((7, 2))])
    k.box(p + UP * .038 * w, (.059 * w, .037 * w, .098 * w), DYES[i], kind="cloth")
    k.blob(p + (0, -.021 * w, .018 * w), .022 * w, GOLD, kind="metal")
    k.done("Silk loops and gilt pins", at=head, yaw=yaw)

# Long forked command tails, always starting at a binding, never loose in the air.
def pennon(i, at, length, w, seed):
    v, u = np.meshgrid(np.linspace(-.5, .5, 6), np.linspace(0, 1, 48))
    a = np.array((-WIND[1], WIND[0], 0.))
    l = u * (1. - .16 * u ** 6 * (1. - abs(2. * v)))
    p = np.asarray(at) + WIND * (l * length)[..., None] + UP * ((v - .64 * u) * w)[..., None]
    p += a * ((.57 * np.sin(l * 11 + seed) + .48 * np.sin(l * 5)) * w * u ** .67)[..., None]
    p += UP * (w * (.9 * np.sin(l * 8.6 + seed) - 1) * l)[..., None]
    cloth("Swallowtail", p, u ** .65, FLAG_SILK[i], w * .52, length * .126, -3.2, seed=seed)

# A scarlet tassel and its chased cap; the pivot is the loop, at the very top.
def tassel_bank():
    col = collection("Knotwork")
    for i in range(3):
        k = Works(319 + i)
        k.pole((0, 0, 0), (0, 0, -.16), .015, ROPE, m=6)
        k.turned([(.012, -.12), (.06, -.17), (.046, -.218), (.069, -.25), (.064, -.27)], (0, 0, 0),
                 GOLD, 12, kind="metal")
        p = strew(k.r, 30, .05)
        k.pole(np.column_stack([p, p[:, 0] * 0 - .235]),
               np.column_stack([p * 1.9, k.r.uniform(-.61, -.55, len(p))]), .012, VERM, .006, 4, kind="cloth")
        k.done("Silk fringe", col)
    return col

TASSELS = tassel_bank()

def pendants(points, size=1.):
    plant("Fringes", points, TASSELS, np.zeros((len(points), 3)), np.full(len(points), size), -.27, .126)
