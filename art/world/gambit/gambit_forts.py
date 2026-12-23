# One high castle on each fragment of the mountain. The three distant
# silhouettes are a stockade, a white needle and a pair of green towers.
EAVES = ("#37292a", "#263249", "#16263a", "#11243c", "#103633")
PLASTER = ("#e1bb79", "#f9f1dc", "#f4dfc6", "#bacce2", "#d2d8b9")
WIDTHS = ((59, 44), (52, 41), (35, 24), (32, 22), (75, 56))

def deploy(o, i, local=(0., 0., 0.), scale=1., yaw=0.):
    o.location = court(i, local)
    o.rotation_euler.z = YAW[i] + yaw
    o.scale = (scale,) * 3
    return o

# A watchtower or outlying keep with black boarding, peaked dormers,
# plaster between the bays, a timber gallery and curved gold roof ends.
def turret(i, site, wide, deep, floors, rise, shrink, seed, close=False):
    b, k = Build(), Works(seed)
    tile, wall = C_(EAVES[i]), C_(PLASTER[i])
    wood = DYES[i] if i != 1 else "#414358"
    z, w, d = 0., wide, deep
    for j in range(floors):
        h = rise * (1. - .067 * j)
        last = j == floors - 1
        b.box((0, 0, z + h * .57), (w, d, h * 1.12), wall)
        b.box((0, 0, z + h * .29), (w + .23, d + .23, h * .58), C_(wood), 3)
        b.box((0, 0, z + h * .55), (w + .47, d + .47, h * .084), tile, 3)
        b.box((0, 0, z + h * .97), (w + .69, d + .69, h * .14), tile, 3)
        for e in range(4 if close else 2):
            o, d_ = OUT4[-e], RUN4[-e]
            l, r = (w, d) if e % 2 == 0 else (d, w)
            n = max(2, round(l / (h * .52)))
            A = d_ * np.linspace(-.44 * l, .44 * l, n)[:, None] + o * (r / 2 + .12)
            C = A + UP * (z + h * .742)
            if last:
                k.beam(A[0] - .11 * l * d_ + UP * (z + .26 * h), A[-1] + .11 * l * d_ + UP * (z + .26 * h),
                       .34 * h, .086 * h, wood, kind="lacquer")
                k.beam(A + UP * (z + .26 * h) + o * h * .16, A + UP * (z + .5 * h) + o * h * .16,
                       h * .035, h * .035, wood)
                for dz in (.37, .48):
                    k.beam(A[0] - .11 * l * d_ + UP * (z + dz * h) + o * h * .16,
                           A[-1] + .11 * l * d_ + UP * (z + dz * h) + o * h * .16, .03 * h, .027 * h, wood)
            on = k.r.random(n) < (.63 if last else .36)
            k.box(C, (l * .47 / n, .29, h * .245), np.where(on[:, None], C_("#ffaf51"), C_(INK)),
                  -e * math.pi / 2, on * k.r.uniform(1.1, 4.3, n), "paper")
            if close:
                for u in (-.12, 0., .12):
                    L = C + o * .17 + d_ * (l * u / n)
                    k.beam(L - UP * h * .13, L + UP * h * .13, .1, .13, wood)
                k.beam(C - UP * .23 * h, C + o * 1.26 + UP * .21 * h, .29, .27, wood)
                k.box(C + o * 1.1 + UP * .21 * h, (.59, .54, .4), wood)
        z += h
        eave = w * .171 + h * .16
        hill = (.42 * d if last else .58 * h)
        b.roof_((0, 0, z), w, d, hill, eave, .32 * w, tile, .5 if last else .96,
                eave * .43, h * .075, trim=C_("#91705a"))
        if not last and j % 2 == 0:
            gable(b, k, (0, -d / 2 - .76 * eave, z + .025 * h), 0, w * .53, h * .82, eave * 1.48, tile, GOLD)
        if close:
            x = np.linspace(-w / 2 - eave, w / 2 + eave, 43)
            q = z + eave * .43 * np.abs(x / x[-1]) ** 3.2
            p = np.column_stack([x, np.full_like(x, -d / 2 - eave), q])
            k.beam(p[:-1], p[1:], .17, .124, GOLD, kind="metal")
            k.beam(p + (0, eave, .36), p - .16 * UP, .136, .23, LAC)
            k.box(p + (0, -.04, -.16), (.134, .12, .19), "#ebbf74")
        z += hill * (.93 if last else .57)
        w *= shrink; d *= shrink
    for e in (-1, 1):
        if close:
            shachi(k, (e * .32 * w / shrink, 0, z + .28), math.pi if e > 0 else 0, .71)
        else:
            k.path([(e * .31 * w / shrink, 0, z), (e * .28 * w / shrink, 0, z + rise * .23),
                    (e * .36 * w / shrink, 0, z + rise * .54)], rise * .065, GOLD, r1=.13, kind="metal")
    deploy(b.done(REALMS[i] + " | tiled watch"), i, site)
    deploy(k.done("Gold guardian and grilles"), i, site)
    return site[2] + z

# Stone curtain flaring into the cliff. Timber and white loopholes above.
def ramparts(i, close):
    a, b = WIDTHS[i]
    k = Works(i + 41)
    high = 20 if close else 33
    for e in range(4):
        x, y = (a, b) if e % 2 == 0 else (b, a)
        r, o = RUN4[e], OUT4[e]
        v = np.linspace(0, 1, 10)[:, None, None]
        flare = high * .26 * (1 - v) ** 2
        q = np.array([[[-1.], [1.]]])
        face = (x + flare) * q * r + (y + flare) * o + (v - 1.) * UP * high
        if close and not QUICK and e in (0, 3):
            masonry(k, face, 1.58, .29, "#69646a", i * 109 + e, fine=6.75)
        else:
            k.sheet(face, "#6b6770", kind="stone")
        if close:
            z = np.arange(-high + .62, 0., 1.24)
            T = ((z / high) ** 2 * high * .26)[:, None]
            for s in (-1, 1):
                m = np.where((np.arange(len(T)) + e) % 2 == 0, 1.8, 3.44)[:, None]
                C = (x - m / 2 + T) * r * s + (y - .6 + T) * o + UP * z[:, None]
                k.box(C, np.column_stack([m, 5 - m, np.full(len(T), 1.18)]), "#8e8074", e * math.pi / 2)
        seg = [(-x, -12.5), (1., x)] if e == 0 and close else [(-x, x)]
        for lo, hi in seg:
            A, B = lo * r + o * y, hi * r + o * y
            for z, w, h, c, mat in ((.13, 1.6, .52, "#8d7e70", "stone"), (1.35, .63, 2.33, PLASTER[i], "plaster"),
                                   (2.65, .91, .4, LAC, "wood"), (2.89, 1.6, .32, EAVES[i], "tile"),
                                   (3.2, 1.13, .32, EAVES[i], "tile"), (3.41, .49, .25, INK, "tile")):
                k.beam(A + z * UP, B + z * UP, w, h, c, kind=mat)
            C = np.linspace(A, B, max(2, int((hi - lo) / 2.23)))[1:-1] + o * .326
            if len(C):
                k.box(C + UP * 1.68, (.41, .08, .57), INK, e * math.pi / 2)
                k.box(C[::3] - UP * .53, (1.35, 1.23, 1.27), "#514959", e * math.pi / 2, kind="stone")
                if close:
                    P = np.linspace(A, B, max(3, int((hi - lo) / .39)))
                    k.pole(P + UP * 3.39, P + UP * 3.02 + o * .87, .129, EAVES[i], .146, 6, kind="tile")
    k.box((0, 0, -.52), (2 * a + .32, 2 * b + .32, 1.03), "#847969", kind="stone")
    deploy(k.done("Stone skirt and arrow slits"), i)

# A two-storey gatehouse with an open passage, riveted doors pulled back
# under the gallery, brackets, projecting bays, lit paper and eave bells.
def gatehouse(i):
    b, k = Build(), Works(i + 315)
    tile = C_(EAVES[i])
    x, y = -5.75, -WIDTHS[i][1]
    for s in (-1, 1):
        k.box((s * 5.6, .78, 3.), (4.8, 6.7, 6.), "#575053", kind="stone")
        for z in np.arange(.49, 6., .96):
            k.box((s * 5.6, -2.57, z), (4.64, .56, .89), "#817a6e", kind="stone")
        k.box((s * 3.03, 1.2, 2.78), (.37, 3.23, 5.54), "#612319", kind="planks")
        z, u = np.mgrid[.45:5.46:.79, -.18:2.63:.4]
        k.box([(s * 2.78, 1.23, g) for g in z[:, 0]], (.2, 3.34, .16), IRON)
        k.blob(np.column_stack([np.full(z.size, s * 2.69), u.ravel(), z.ravel()]), .106, GOLD, kind="metal")
        for j in (-2.42, 3.64):
            k.pole((s * 3.12, j, 0), (s * 3.12, j, 6.5), .389, LAC, m=16)
            k.turned([(.44, 0), (.44, .45), (.42, .49), (.41, .63)], (s * 3.12, j, 0), IRON, 16)
        for j in (-1.64, -.93, -.23):
            add(k, "lamp_plain", (s * 2.2, j, 5.5), size=1.7)
        k.box((s * 5.5, -3.14, 4.59), (1.17, 1.3, .18), LAC)
        add(k, "lamp_plain", (s * 5.5, -3.57, 4.53), size=3.15)
        glowball("Gate vigil", court(i, (x + s * 5.5, y - 3.32, 3.4)), 267, "#ff7929", .66)
    for z, size, c in ((5.69, (17, 7.66, .66), LAC), (6.2, (18.3, 8.4, .53), LAC),
                       (6.6, (18.64, 8.9, .28), DYES[i]), (8.75, (16., 7.6, 4.33), PLASTER[i])):
        k.box((0, .35, z), size, c)
    P = np.column_stack([np.linspace(-7.55, 7.55, 13), np.full(13, -3.52), np.full(13, 8.79)])
    k.box(P, (.84, .18, 2.38), "#ff9f46", glow=k.r.uniform(.4, 3., len(P)))
    for t in (-.25, 0, .25):
        k.box(P + (t, -.12, 0), (.059, .12, 2.52), INK)
    k.box(P[::2] + (0, -.29, 0), (.2, .36, 4.41), LAC)
    k.box([(0, -4., h) for h in (7.12, 9.92, 10.56)], (17.18, .43, .29), LAC)
    k.beam(P + (0, .03, 1.2), P + (0, -2.5, 1.72), .27, .38, LAC)
    k.box(P + (0, -2.47, 1.72), (.22, .14, .32), GOLD, kind="metal")
    if QUICK:
        b.roof_((0, .35, 10.91), 17, 8., 3.15, 2.53, tone=tile, lift=1.26, thick=.38)
    else:
        b.pitch = .48; b.bells = 1.43; b.fish = .83
        b.roof((0, .35, 10.91), 17, 8., 3.15, 2.53, tone=tile, lift=1.26, thick=.38)
    gable(b, k, (0, -5.9, 11.), 0, 7.86, 3.42, 5.21, tile, GOLD)
    k.box((0, -3.91, 6.18), (3.15, .24, 1.14), GOLD, kind="metal")
    k.box((0, -4.05, 6.18), (2.93, .11, .98), INK)
    if not QUICK:
        write(k, "\u5929\u7a7a\u9580", (0, -4.12, 6.18), .73, GOLD, kind="metal", down=False)
    deploy(k.done("The sky gate"), i, (x, y, 0))
    deploy(b.done("Gate eaves"), i, (x, y, 0))

# Switchbacks keyed into the cliff. Each turn is a timber landing. The last
# flight ends under the roof of a cable station hung over the void.
def ascent(i):
    k, b = Works(672 + i), Build()
    y = -WIDTHS[i][1]
    route = [(-5.75, y - 2.95, 0), (-5.75, y - 8.9, -3.), (15.5, y - 10., -15.35),
             (15.5, y - 15.1, -15.35), (-18.75, y - 16.5, -34.13), (-18.75, y - 21.5, -34.13),
             (5.4, y - 22.2, -46.8)]
    lamps_ = []
    for j in (0, 1, 3, 5):
        a, c = np.array(route[j]), np.array(route[j + 1])
        if j:
            d = c - a; a += d * .07; c -= d * .07
        stairs(k, [a, c], 3.58, "#847b72", .18)
        side = np.cross((c - a) / np.linalg.norm(c[:2] - a[:2]), UP)
        for s in (-1, 1):
            A, B = a + side * 1.64 * s, c + side * 1.64 * s
            k.beam(A - .68 * UP, B - .68 * UP, .63, 1.19, "#383334", kind="wood")
            for h in (.52, 1.18):
                k.beam(A + UP * h, B + UP * h, .135, .16, DYES[i])
            p = np.linspace(A, B, max(4, int(np.linalg.norm(B - A) / 1.6)))
            k.pole(p - .32 * UP, p + 1.32 * UP, .102, DYES[i], m=8)
            k.box(p + UP * 1.37, (.23, .23, .123), GOLD, kind="metal")
            if (s == 1) == (B[0] > A[0]):
                lamps_.extend(p[2:-1:4] + UP * 1.4)
        if j:
            p = np.linspace(a, c, int(np.linalg.norm(c - a) / 3.8))
            k.beam(p - UP * 1.31 + (0, -2.26, 0), p + (0, 27, -1.31), .64, .65, LAC)
            k.beam(p + (0, -1.38, -1.6), p + (0, 22, -18.), .53, .72, OLD)
    for j in (1, 2, 4, 6):
        p = np.array(route[j]); end = j == 6
        w, d = (13., 8.) if end else (6.12, 9.4)
        c = p if j in (1, 6) else (p + np.array(route[j + 1])) / 2
        k.box(c + (0, 0, -.45), (w, d, .83), "#695443", kind="planks")
        for s in (-1, 1):
            A = c + (s * (w / 2 - .48), -d / 2 + .36, 0)
            k.beam(A - UP, A + (0, 0, -9.), .62, .65, LAC)
            for h in (-1.25, -8.12):
                k.beam(A + UP * h, A + (0, 32, h), .76, .86, LAC)
            k.beam(A - UP * 8.16, A + (0, 28, -27.), .58, .66, LAC)
            k.beam(A, A + UP * 5.38, .42, .42, DYES[i])
            k.beam(A + (0, d - .8, 0), A + (0, d - .8, 5.38), .42, .42, DYES[i])
            add(k, "lamp_plain", A + (0, -.48, 4.89), size=2.4)
        k.box(c + UP * 5.22, (w + .36, d + .42, .64), LAC)
        b.roof_(c + UP * 5.6, w, d, 2.8, 1.77, lift=.88, tone=C_(EAVES[i]))
        if end:
            k.box(c + (0, 2.42, 2.41), (11., .51, 4.75), LAC)
            k.box(c + (0, 2.09, 2.21), (8.77, .32, 2.58), "#ffaf4c", glow=2.3)
            k.box([c + (q, 1.87, 2.34) for q in np.arange(-4.48, 4.6, .49)], (.15, .26, 3.), LAC)
    deploy(k.done("Path from the cable dock"), i)
    deploy(b.done("Gates of the ascent"), i)
    stand("Night watch", court(i, lamps_), kitcol("andon", 1), size=1.32, yaw=YAW[i])

# Standards taller than a house fly from the outer parapet.
def war_flags(i):
    w, d = WIDTHS[i]; k = Works(93 + i)
    close = i in (2, 3)
    banners = [((-w * .73, -d - 5., 15.), 0., 8.4, 26.), ((w * .64, -d - 5.5, 18.), 0., 9.5, 31.),
               ((-w - 5, -1, 15), -math.pi / 2, 8., 25.), ((w + 4., 7, 11), math.pi / 2, 7., 23.)]
    if not close:
        banners = [((x * .59 * w, -d - 4., 24), 0., 17., 41.) for x in (-1, 1)]
    for j, (p, a, width, l) in enumerate(banners):
        p = np.array(p); inward = turn((0, 1, 0), a)
        mast = p + inward * (.26 * width)
        k.pole(mast - UP * (p[2] + 4.), mast + UP * 4.5, .32, LAC, .215, 12)
        k.pole(mast + UP * 4.1, mast + UP * 5.92, .39, GOLD, .018, 10, kind="metal")
        k.beam(mast + UP * .5, p + UP * .48, .33, .49, LAC)
        for h in (-3., .66):
            A = mast + UP * (h - p[2])
            k.beam(A, A + inward * 9., .68, .8, LAC)
        k.beam(mast - UP * (p[2] - .55), mast + inward * 10. - UP * (p[2] + 9.), .46, .55, LAC)
        standard(i, court(i, p), YAW[i] + a, width, l, i * 13 + j, close, .34)
        pennon(i, court(i, mast + 3.4 * UP), width * 1.68, width * .2, j + i)
    deploy(k.done("Bastion outriggers"), i)

# Different silhouettes: paired halls, a pencil of white, the great red
# castle, a black gate between towers, and a green triple keep.
def citadels():
    far = {0: [((-12, 3, 0), 63, 39, 4, 14, .83), ((37, -20, 0), 26, 25, 3, 8, .87)],
           1: [((6, 4, 0), 47, 34, 7, 11.8, .88), ((-30, -10, 0), 19, 22, 3, 7.9, .83)],
           4: [((-21, 5, 0), 58, 51, 6, 14, .84), ((44, -11, 0), 37, 38, 5, 10, .88),
               ((-47, -34, 0), 32, 30, 3, 10, .76)]}
    for i, name in enumerate(REALMS):
        close = i in (2, 3)
        ramparts(i, close)
        if close:
            red = i == 2
            w, d, n, scale = (29, 21, 5, 1.43) if red else (24., 18, 4, 1.21)
            site = (-.7, 6.3, .25) if red else (5.4, 5., .26)
            if QUICK:
                high = turret(i, site, w * scale, d * scale, n, 11.4 if red else 9.86, .88, i + 6)
            else:
                ob, ridge = stronghold("great", CKRED, 40., 30., 5, 1.75, 7., 5.8, 12., 4., .6, 3.1, 6, gables=CKGABLES) if red else stronghold("great", CKBLUE, 29., 22., 4, 1.5, 6.2, 5.4, 10.5, 3.6, .55, 3.1, 7, .8, CKGABLES2)
                deploy(ob, i, site); high = site[2] + ridge
            turrets_ = [((-28, -11, 0), 13.5, 14.6, 3, 6.5), ((27.86, -7.8, 0), 15., 15., 3, 7.85)] if red else [
                       ((-21, -5, 0), 18.2, 16, 5, 7.97), ((25, -14, 0), 11.7, 13, 2, 5.9)]
            gatehouse(i)
            ascent(i)
            for j, params in enumerate(turrets_):
                if QUICK: turret(i, *params, .84, 8 * i + j, True); continue
                at, w_, d_, n_, rise_ = params; tall = rise_ * .68 if red else rise_ * .74; ob, _ = stronghold("watch " + str(j), CKRED if red else CKBLUE, w_, d_, min(n_, 4), 1.1, tall, tall * .86, 1.2, 2.7, .42, 2.5, 8 * i + j, .5 if red else .8, CKSMALL, 2.6, .7, False)
                deploy(ob, i, at)
        else:
            for j, params in enumerate(far[i]):
                ridge = turret(i, *params, i * 100 + j)
                if j == 0:
                    high, site = ridge, params[0]
        A = np.array([site[0], site[1], high]) - UP * .85
        k = Works(i)
        k.pole(A, A + UP * 9.24, .207, LAC, .13, 10)
        k.turned([(.15, 0), (.43, .53), (.27, 1.2), (.04, 2.)], A + UP * 8.96, GOLD, 12, kind="metal")
        deploy(k.done("The signal"), i)
        pennon(i, court(i, A + UP * 7.52), 17. if close else 27., 2.56, i + 13)
        war_flags(i)

citadels()
said("The citadels")
