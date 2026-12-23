# Cloisonne. Boundaries are gilded raised wires, rivers are set down into
# the carved surface. A little glow in the wire keeps the relief legible.
MAP_Z = BASE + 1.095
def enamel(t):
    p, z = where_(t); grain = noise(t, p, 73, 3, .65)
    c = attr(t, "jade", out="Vector") * (.71 + .57 * grain)
    lip = smooth(t, .18, .93, attr(t, "wire", out="Fac"))
    river = smooth(t, .16, .92, attr(t, "waterway", out="Fac"))
    c = mix(t, river, c, (.024, .53, .75))
    c = mix(t, lip, c, C_("#ffce61"))
    return pbr(t, c, .64 - .26 * lip - .35 * river, grain * .007, metal=.19 + lip * .53,
               coat=.21, emit=c * (.094 + lip * .93 + .46 * river))

# A footed war table with brass shoes, a black lacquer drum and a brass
# compass rose set in the rim. The rim has forty major divisions.
def drum():
    k = Works(223)
    k.turned([(0, 0), (2.56, 0), (2.62, .06), (2.61, .13), (2.48, .16), (2.37, .24),
              (2.29, .29), (2.15, .68), (2.65, .84), (2.71, .85), (0, .85)], (0, 0, 0), LAC, 96, kind="lacquer")
    k.turned([(0, .755), (3.19, .755), (3.26, .788), (3.31, .86), (3.48, .885),
              (3.55, .935), (3.55, 1.071), (3.49, 1.136), (3.14, 1.136), (3.093, 1.026), (0., 1.026)],
             (0, 0, 0), "#271418", 144, kind="lacquer")
    for z, rad, w, color in ((.093, 2.61, .029, BRASS), (.175, 2.49, .021, GOLD),
                              (.869, 3.385, .044, BRASS), (.94, 3.54, .023, HONEY),
                              (1.052, 3.54, .022, GOLD), (1.133, 3.46, .021, HONEY),
                              (1.14, 3.174, .026, GOLD), (1.13, 3.123, .021, BRASS)):
        ring(k, (0, 0, z), rad, w, color, 144, "gilt")
    a = np.arange(160) * math.tau / 160
    d = np.column_stack([np.cos(a), np.sin(a), a * 0])
    A = d * 3.218 + UP * 1.146
    k.beam(A, A + d * np.where(np.arange(len(d)) % 4 == 0, .197, .085)[:, None], .021, .011, GOLD, kind="gilt")
    k.blob(A[2::4] + d[2::4] * .165, .058, "#faf1cf", kind="glaze")
    k.blob(d[::2] * 3.56 + UP * .996, (.061, .067, .067), GOLD, kind="gilt")
    for j in range(10):
        u = a[j * 16]; v = d[j * 16]
        for width, high, z, rad, color in ((.33, .12, .06, 3.01, BRASS), (.249, .16, .192, 3., INK),
                                           (.3, .064, .277, 3., GOLD), (.28, .095, .74, 3.072, BRASS)):
            k.box(v * rad + UP * z, (width, width, high), color, u, kind="gilt" if color != INK else "lacquer")
        k.beam(v * 3. + UP * .29, v * 3.068 + UP * .75, .224, .224, VERM)
        for s in (-1, 1):
            q = v * 3. + UP * .48
            k.beam(q, q + .29 * UP + np.cross(v, UP) * .35 * s, .18, .118, VERM)
        k.box(v * 3.54 + UP * .994, (.09, .244, .195), GOLD, u, kind="gilt")
        k.blob(v * 3.593 + UP * .994, (.08, .129, .126), DYES[j % 5], u)
    k.done("Compass and cinnabar", at=UP * BASE)

# The five capitals have little versions of the actual forts, right down
# to their gold ridge tails. A loose banner marks a contested province.
def counters():
    col = collection("Shogi of the pass")
    for i in range(5):
        k = Works(88 + i)
        k.turned([(0, 0), (.113, 0), (.128, .014), (.128, .048), (.09, .067), (.072, .111),
                  (.07, .146), (.094, .162), (.09, .184), (0, .184)], (0, 0, 0), DYES[i], 8, kind="lacquer")
        ring(k, (0, 0, .038), .127, .007, HONEY, 8, "gilt")
        k.turned([(0., .184), (.055, .188), (.062, .211), (0, .246)], (0, 0, 0), GOLD, 6, kind="gilt")
        k.done(f"{i} | seal of {REALMS[i]}", col)
    for i in range(5):
        k = Works(83 + i)
        k.box((0, 0, .037), (.397, .343, .073), GOLD, kind="gilt")
        k.box((0, 0, .079), (.363, .321, .04), INK, kind="lacquer")
        z = .084
        for j in range((2, 4, 3, 3, 2)[i]):
            w = .295 * .82 ** j
            k.box((0, 0, z + .056), (w, w * .86, .115), DYES[i], kind="lacquer")
            k.box([(q * w, -.43 * w, z + .072) for q in (-.23, 0., .23)], (.029, .016, .036),
                  "#ffb64c", glow=1.82)
            u, v = np.meshgrid(np.linspace(-1, 1, 8), np.linspace(0., 1., 5))
            for s in (-1, 1):
                P = np.stack([w * (.74 - .29 * v) * u, s * w * .64 * (1 - v),
                              z + .103 + .074 * v ** 1.6 + np.abs(u) ** 3 * .032 * (1 - v)], -1)
                k.sheet(P, HONEY, kind="gilt")
                k.path(P[0], .012, BRASS, 6, kind="gilt")
            z += .138
        k.pole((0, 0, z), (0, 0, z + .29), .014, BRASS, .008, 6, kind="gilt")
        k.box((.118, 0, z + .2), (.24, .021, .128), DYES[i], kind="cloth")
        k.blob((.119, -.014, z + .2), (.073, .016, .078), SEALS[i], kind="gilt")
        k.done(f"{5 + i} | citadel of {REALMS[i]}", col)
    return col

# Three irregular chains of towns around the imperial crossroads. The two
# nearest towns determine the seam; the distortion dies away at a plinth.
TOWN_TURN, CAPITALS = math.radians(21.5), [27, 23, 34, 31, 38]          # with the tray in the middle, the capitals stand around it
def tray(x, y):
    """How far out a place on the map lies from the tray with the wooden town: 1 at its rim (gambit_town.py)."""
    c, s = math.cos(TOWN_TURN), math.sin(TOWN_TURN); return np.hypot((x * c + y * s) / 1.4545, (y * c - x * s) / 1.9394)
def relief_map():
    r = np.random.default_rng(346)
    sites = [np.zeros((1, 2))]
    for n, rad, phase in ((7, .945, .38), (13, 1.843, .66), (19, 2.677, .1)):
        a = (np.arange(n) + phase + r.uniform(-.11, .11, n)) * math.tau / n
        sites.append(np.column_stack([np.cos(a), np.sin(a)]) * (rad + r.uniform(-.092, .096, (n, 1))))
    sites = np.vstack(sites)
    capitals = [11, 9, 0, 14, 19] if "--bare" in args else CAPITALS
    hue = np.argmin(np.linalg.norm(sites[:, None] - sites[capitals][None], axis=-1), axis=1)
    hue[capitals] = np.arange(5)
    # Pale mountain spines and descending channels cut into a dark green ground.
    def terrain(x, y):
        high = ridge3(x * 1.55, y * 1.87, 1.2, 4, 713)
        mountains = ss(-.26, .32, fbm2(x * .67, y * .59, 4, 23))
        a = np.abs(x - .48 * np.sin(2.23 * y + .45) - .087 * np.sin(7 * y) + .38)
        b = np.abs(y + .76 + .35 * np.cos(1.97 * x) + .049 * np.sin(9 * x))
        c = np.abs(y - 1.785 - .31 * x - .28 * np.sin(4 * x + .5))
        dist = np.minimum(np.minimum(a, b * 1.19), c * 1.4)
        h = (.09 + high ** 3 * .66 * mountains + .09 * fbm2(x * 2.8, y * 2.8, 3, 61))
        h = -.035 + h * ss(.037, .177, dist) * ss(3.16, 2.93, np.hypot(x, y)) * (1. if "--bare" in args else ss(1.03, 1.15, tray(x, y)))
        return h, 1 - ss(.055, .096, dist)
    u = np.linspace(.001, 3.155, 108 if QUICK else 213)
    a = np.linspace(0., math.tau, 286 if QUICK else 545)
    x, y = np.outer(u, np.cos(a)), np.outer(u, np.sin(a))
    h, waterway = terrain(x, y)
    levels = np.maximum(.066, terrain(*sites.T)[0] * .48 + .077)
    p, q = x + .136 * fbm2(x * 2.11, y * 2.2, 3, 4), y + .16 * fbm2(x * 2., y * 1.6, 3, 73)
    first, second = np.full_like(x, 10.), np.full_like(x, 10.)
    region = np.zeros_like(x, dtype=int)
    for j, (sx, sy) in enumerate(sites):
        d = (p - sx) ** 2 + (q - sy) ** 2
        second = np.minimum(second, np.maximum(d, first))
        region = np.where(d < first, j, region); first = np.minimum(first, d)
        edge = .274 if j in capitals else .137
        pad = ss(edge, edge + .116, np.hypot(x - sx, y - sy))
        h = h * pad + levels[j] * (1 - pad)
        waterway *= pad
    wire = (1 - ss(.016, .045, .5 * (np.sqrt(second) - np.sqrt(first)))) * (1. - .85 * waterway)
    h += .041 * wire
    base = np.array([C_(c) for c in ("#a6662d", "#819998", "#903b2f", "#1b4561", "#306343")])
    color = base[hue[region]] * r.uniform(.65, 1.2, (40, 1))[region]
    snow = ss(.196, .417, h - .041 * wire)[..., None]
    tint = color * (1 - snow) + C_("#ede3c8") * snow
    P = np.stack([x, y, MAP_Z + h], -1)
    skin("Forty provinces", P, material("Silver river", enamel), {"jade": tint, "wire": wire, "waterway": waterway})
    tokens = hue.copy(); tokens[capitals] += 5; free = np.full(40, True) if "--bare" in args else tray(*sites.T) > 1.16; turns = r.uniform(-.33, .24, 40)
    stand("Five capitals, thirty-five seals", np.column_stack([sites, MAP_Z + levels])[free], counters(),
          yaw=turns[free], kind=tokens[free])
    said("Provinces", len(np.unique(region)), "relief faces", (len(u) - 1) * (len(a) - 1))

drum()
relief_map()
